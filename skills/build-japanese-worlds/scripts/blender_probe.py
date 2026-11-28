#!/usr/bin/env python3
"""Read a Blender scene and atomically write a bounded observation, never a QA pass.

Example (argument order matters):
  blender --background scene.blend --python-exit-code 1 \
    --python blender_probe.py -- --output /absolute/path/probe.json

Use --object NAME or --id VALUE repeatedly to select their union, then optionally
intersect it with --collection NAME (recursive, active scene collections only).
The default scope is the current view layer. Collection/Geometry Nodes instances
are included when their source or instancer is in scope. No IDs are assigned.

Only status="ok" means the requested observation completed. It does NOT mean
the scene passed clearance, materials, render, export, or preservation checks.
Limits produce status="partial" and a Python exception after writing the report;
run with --python-exit-code 1. Digests cover ordered positions/topology and current
transforms, not the entire scene or a persistent/cross-version identity contract.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
import uuid


SCHEMA_VERSION = "1.0.0"
MESH_CONVERTIBLE = {"MESH", "CURVE", "SURFACE", "FONT", "META"}


class ProbeError(RuntimeError):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ProbeError(message)


def arguments(argv):
    parser = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", required=True, help="JSON result; replaced atomically")
    parser.add_argument("--operation-id", help="Caller operation identifier; defaults to a new UUID")
    parser.add_argument("--scene-revision", help="Caller label only; not independently verified")
    parser.add_argument("--scope", choices=("view-layer", "scene"), default="view-layer")
    parser.add_argument("--object", action="append", default=[], help="Exact object name")
    parser.add_argument("--id", action="append", default=[], help="Exact persistent ID string")
    parser.add_argument("--id-property", default="persistent_id")
    parser.add_argument("--collection", action="append", default=[], help="Exact recursive collection name")
    parser.add_argument("--max-objects", type=int, help="Optional output limit; truncation is partial")
    parser.add_argument("--max-instances", type=int, help="Optional output limit; truncation is partial")
    args = parser.parse_args(argv)
    for key in ("max_objects", "max_instances"):
        if getattr(args, key) is not None and getattr(args, key) < 1:
            raise ProbeError(f"--{key.replace('_', '-')} must be positive")
    return args


def finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ProbeError("Nonfinite coordinate or transform encountered")
    return 0.0 if value == 0 else value


def matrix_rows(matrix):
    return [[finite(value) for value in row] for row in matrix]


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def identity(block, id_property):
    if block is None:
        return None
    block = getattr(block, "original", block)
    value = block.get(id_property)
    identifier = value if isinstance(value, (str, int)) and not isinstance(value, bool) else None
    return {
        "name": block.name_full,
        "library": block.library.filepath if block.library else None,
        "persistent_id": str(identifier) if identifier is not None else None,
        "id_property": id_property,
        "identity_kind": "persistent_property" if identifier is not None else "name_library_fallback",
    }


def material_slots(obj, id_property):
    return [{"slot": index, "link": slot.link, "material": identity(slot.material, id_property)}
            for index, slot in enumerate(obj.material_slots)]


def mesh_observation(mesh, matrix, scale, slots):
    """Hash ordered world vertices, edges and polygon boundaries without editing mesh data."""
    rows = matrix_rows(matrix)
    counts = {"vertices": len(mesh.vertices), "edges": len(mesh.edges),
              "polygons": len(mesh.polygons), "loops": len(mesh.loops)}
    digest = hashlib.sha256(b"blender_probe.mesh_world.v1\0")
    digest.update(struct.pack("<4Q", *counts.values()))
    lower, upper = [math.inf] * 3, [-math.inf] * 3
    for vertex in mesh.vertices:
        local = [finite(value) for value in vertex.co]
        world = [finite(sum(rows[i][j] * local[j] for j in range(3)) + rows[i][3]) for i in range(3)]
        digest.update(struct.pack("<3d", *world))
        for axis in range(3):
            lower[axis] = min(lower[axis], world[axis])
            upper[axis] = max(upper[axis], world[axis])
    for edge in mesh.edges:
        digest.update(struct.pack("<2Q", *edge.vertices))
    indices_digest = hashlib.sha256(b"blender_probe.face_material_indices.v1\0")
    material_counts = Counter()
    for polygon in mesh.polygons:
        vertices = tuple(polygon.vertices)
        digest.update(struct.pack("<Q", len(vertices)))
        digest.update(struct.pack(f"<{len(vertices)}Q", *vertices))
        index = int(polygon.material_index)
        indices_digest.update(struct.pack("<Q", index))
        material_counts[index] += 1
    bounds = None if not counts["vertices"] else {
        "min": lower, "max": upper, "size": [upper[i] - lower[i] for i in range(3)]}
    assignments = {"slots": slots, "polygon_counts_by_slot": dict(sorted(material_counts.items())),
                   "ordered_polygon_indices_sha256": indices_digest.hexdigest()}
    return {
        "status": "observed", "counts": counts,
        "bounds_world_blender_units": bounds,
        "bounds_nominal_meters": {key: [value * scale for value in values] for key, values in bounds.items()} if bounds else None,
        "geometry_sha256": digest.hexdigest(),
        "material_assignments": assignments,
        "material_assignments_sha256": canonical_digest(assignments),
    }


def evaluated_observation(obj, depsgraph, matrix, scale, id_property):
    if obj.type not in MESH_CONVERTIBLE:
        return {"status": "outside_geometry_coverage", "object_type": obj.type}
    mesh = None
    try:
        mesh = obj.to_mesh(preserve_all_data_layers=False, depsgraph=depsgraph)
        if mesh is None:
            raise ProbeError(f"No evaluated mesh returned for {obj.name_full}")
        return mesh_observation(mesh, matrix, scale, material_slots(obj, id_property))
    finally:
        if mesh is not None:
            obj.to_mesh_clear()


def source_observation(obj, matrix, scale, id_property):
    if obj.type != "MESH":
        return {"status": "outside_source_mesh_coverage", "object_type": obj.type}
    return mesh_observation(obj.data, matrix, scale, material_slots(obj, id_property))


def select_objects(bpy, args):
    scene = bpy.context.scene
    available = list(bpy.context.view_layer.objects if args.scope == "view-layer" else scene.objects)
    missing = sorted(set(args.object) - {obj.name_full for obj in available})
    if missing:
        raise ProbeError(f"Objects absent from requested scope: {missing}")
    id_matches = {value: [obj for obj in available if identity(obj, args.id_property)["persistent_id"] == value]
                  for value in args.id}
    if any(len(matches) != 1 for matches in id_matches.values()):
        raise ProbeError("Every requested ID must resolve to exactly one object: " +
                         str({key: len(value) for key, value in id_matches.items()}))
    selected = available
    if args.object or args.id:
        requested = set(args.object)
        requested_ids = set(args.id)
        selected = [obj for obj in selected if obj.name_full in requested or
                    identity(obj, args.id_property)["persistent_id"] in requested_ids]
    if args.collection:
        collections = [scene.collection, *scene.collection.children_recursive]
        missing = set(args.collection) - {collection.name_full for collection in collections}
        if missing:
            raise ProbeError(f"Collections absent from active scene: {sorted(missing)}")
        members = {obj.as_pointer() for collection in collections if collection.name_full in args.collection
                   for obj in collection.all_objects}
        selected = [obj for obj in selected if obj.as_pointer() in members]
    if (args.object or args.id or args.collection) and not selected:
        raise ProbeError("The requested filters have an empty intersection")
    return sorted(selected, key=lambda obj: (obj.name_full, obj.library.filepath if obj.library else ""))


def instance_records(depsgraph, selected, id_property):
    selected_pointers = {obj.as_pointer() for obj in selected}
    records = []
    for item in depsgraph.object_instances:
        if not item.is_instance:
            continue
        evaluated = item.object
        original = evaluated.original
        parent = item.parent.original if item.parent else None
        if original.as_pointer() not in selected_pointers and (parent is None or parent.as_pointer() not in selected_pointers):
            continue
        # Copy iterator fields immediately; the iterator's temporary RNA record is not retained.
        info = {"source": identity(original, id_property), "instancer": identity(parent, id_property),
                "instance_object": identity(item.instance_object, id_property),
                "depsgraph_persistent_id": list(item.persistent_id),
                "matrix_world": matrix_rows(item.matrix_world)}
        records.append((canonical_digest(info), info, original, evaluated, item.matrix_world.copy()))
    return sorted(records, key=lambda item: item[0])


def observe(bpy, args, report):
    scene, view_layer = bpy.context.scene, bpy.context.view_layer
    dirty_before = bool(bpy.data.is_dirty)
    scale = finite(scene.unit_settings.scale_length)
    if scale <= 0:
        raise ProbeError("Scene unit scale must be positive")
    report["runtime"] = {
        "blender_version": bpy.app.version_string, "blender_version_tuple": list(bpy.app.version),
        "python_version": sys.version, "background": bool(bpy.app.background),
        "render_engine_setting": scene.render.engine,
        "cycles_compiled": bool(getattr(bpy.app.build_options, "cycles", False)),
        "render_device_tested": False,
    }
    report["scene"] = {
        "file": bpy.data.filepath or None, "is_saved": bool(bpy.data.is_saved),
        "name": scene.name, "view_layer": view_layer.name, "dirty_before": dirty_before,
        "declared_revision": args.scene_revision, "declared_revision_verified": False,
        "frame": scene.frame_current, "subframe": finite(scene.frame_subframe),
        "frame_range": [scene.frame_start, scene.frame_end],
        "fps": scene.render.fps, "fps_base": finite(scene.render.fps_base),
        "unit_system": scene.unit_settings.system,
        "length_unit": scene.unit_settings.length_unit,
        "nominal_meters_per_blender_unit": scale, "physical_scale_verified": False,
    }
    selected = select_objects(bpy, args)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    report["scene"]["depsgraph_mode"] = depsgraph.mode
    report["scope"] = {
        "kind": args.scope, "objects": args.object, "ids": args.id,
        "id_property": args.id_property, "collections": args.collection,
        "filter_semantics": "(names OR IDs, or all objects) INTERSECT recursive collections, when supplied",
        "instance_semantics": "generated occurrences whose source or immediate instancer is selected",
        "requested_object_count": len(selected),
    }
    report["objects"], report["instances"] = [], []
    objects = selected if args.max_objects is None else selected[:args.max_objects]
    report["truncation"] = {"objects": len(objects) != len(selected), "instances": False,
                            "max_objects": args.max_objects, "max_instances": args.max_instances}
    view_layer_pointers = {obj.as_pointer() for obj in view_layer.objects}
    for obj in objects:
        record = {"identity": identity(obj, args.id_property), "type": obj.type,
                  "source_data_block": identity(obj.data, args.id_property),
                  "source_data_users": obj.data.users if obj.data else None}
        report["objects"].append(record)
        try:
            record["source_matrix_world"] = matrix_rows(obj.matrix_world)
            record["visibility_flags"] = {"hide_render": obj.hide_render, "hide_viewport": obj.hide_viewport}
            record["modifiers"] = [{"name": mod.name, "type": mod.type, "show_viewport": mod.show_viewport,
                                    "show_render": mod.show_render} for mod in obj.modifiers]
            record["source"] = source_observation(obj, obj.matrix_world, scale, args.id_property)
            if obj.as_pointer() not in view_layer_pointers:
                record["evaluated"] = {"status": "unavailable_in_active_view_layer"}
                report["issues"].append({"code": "evaluation_unavailable", "object": obj.name_full})
                continue
            evaluated = obj.evaluated_get(depsgraph)
            if not evaluated.is_evaluated:
                raise ProbeError("Dependency graph returned original rather than evaluated object")
            record["evaluated_matrix_world"] = matrix_rows(evaluated.matrix_world)
            record["evaluated"] = evaluated_observation(evaluated, depsgraph, evaluated.matrix_world, scale, args.id_property)
            record["observation_sha256"] = canonical_digest(record)
        except Exception as exc:
            record["error"] = {"type": type(exc).__name__, "message": str(exc)}
            report["issues"].append({"code": "object_observation_failed", "object": obj.name_full, **record["error"]})
    occurrences = instance_records(depsgraph, selected, args.id_property)
    report["scope"]["requested_instance_count"] = len(occurrences)
    kept = occurrences if args.max_instances is None else occurrences[:args.max_instances]
    report["truncation"]["instances"] = len(kept) != len(occurrences)
    for occurrence_key, record, original, evaluated, matrix in kept:
        record["occurrence_key"] = occurrence_key
        report["instances"].append(record)
        try:
            record["source_at_evaluated_placement"] = source_observation(original, matrix, scale, args.id_property)
            record["evaluated"] = evaluated_observation(evaluated, depsgraph, matrix, scale, args.id_property)
            record["observation_sha256"] = canonical_digest(record)
        except Exception as exc:
            record["error"] = {"type": type(exc).__name__, "message": str(exc)}
            report["issues"].append({"code": "instance_observation_failed", "occurrence_key": occurrence_key, **record["error"]})
    report["scene"]["dirty_after"] = bool(bpy.data.is_dirty)
    report["scene"]["dirty_flag_changed"] = dirty_before != bool(bpy.data.is_dirty)
    if report["scene"]["dirty_flag_changed"]:
        report["issues"].append({"code": "dirty_flag_changed", "detail": "Original state integrity is not established"})
    report["scope"]["reported_object_count"] = len(report["objects"])
    report["scope"]["reported_instance_count"] = len(report["instances"])
    if report["issues"]:
        report["status"] = "error" if any("failed" in issue["code"] for issue in report["issues"]) else "partial"
    elif any(report["truncation"][key] for key in ("objects", "instances")):
        report["status"] = "partial"
    else:
        report["status"] = "ok"
    digest_context = {key: report["scene"][key] for key in ("name", "view_layer", "frame", "subframe",
                      "unit_system", "nominal_meters_per_blender_unit", "depsgraph_mode")}
    digest_context["blender_version"] = bpy.app.version_string
    report["covered_observation_sha256"] = canonical_digest({"context": digest_context,
        **{key: report[key] for key in ("scope", "objects", "instances")}})


def atomic_json(output, report):
    path = Path(output).expanduser().absolute()
    if path.suffix.lower() != ".json" or path.is_symlink():
        raise ProbeError("Output must be a .json path and must not be a symbolic link")
    payload = json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=f".{path.name}.", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def option_hint(argv, option):
    for index, value in enumerate(argv):
        if value.startswith(option + "="):
            return value.split("=", 1)[1]
        if value == option and index + 1 < len(argv):
            return argv[index + 1]
    return None


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    output = option_hint(argv, "--output")
    report = {
        "schema_version": SCHEMA_VERSION, "tool": "blender_probe", "status": "error",
        "operation_id": option_hint(argv, "--operation-id") or str(uuid.uuid4()),
        "run_id": str(uuid.uuid4()), "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "issues": [],
        "coverage": {
            "source_geometry": "MESH original vertices/edges/polygons at current original matrix",
            "evaluated_geometry": "temporary mesh conversion for MESH/CURVE/SURFACE/FONT/META at current frame and active depsgraph mode",
            "bounds": "world AABB of all mesh vertices, including loose vertices; not an oriented box",
            "geometry_digest": "SHA-256 of ordered world vertex float64 values, edge indices and polygon vertex indices; no quantization; order and Blender-version sensitive",
            "materials": "slot identities, links, face counts and ordered face-assignment digest only",
            "instances": "depsgraph generated occurrences; persistent_id is an evaluation path hint, not a durable project UUID",
            "excluded": ["UVs", "custom normals", "arbitrary attributes", "shader graphs and values", "image contents",
                         "external dependency hashes", "modifier/driver/constraint definitions", "non-mesh source geometry",
                         "volumes and point-cloud geometry", "other frames", "other view layers", "render visibility",
                         "unexpanded nested instance provenance", "protected-state verification"],
            "not_evaluated": ["clearance", "collision", "material parity", "render quality", "runtime performance", "export correctness"],
        },
    }
    try:
        args = arguments(argv)
        output = args.output
        report["operation_id"] = args.operation_id or report["operation_id"]
        import bpy
        protected_paths = {Path(__file__).resolve()}
        if bpy.data.filepath:
            protected_paths.add(Path(bpy.data.filepath).resolve())
        if Path(output).expanduser().resolve() in protected_paths:
            output = None
            raise ProbeError("Output must not overwrite the loaded scene or observer script")
        observe(bpy, args, report)
    except Exception as exc:
        report["status"] = "error"
        report["issues"].append({"code": "probe_failed", "type": type(exc).__name__, "message": str(exc)})
    report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    report["run"] = {"status": "completed" if report["status"] == "ok" else "failed",
                     "reason": "observation_complete_within_declared_coverage" if report["status"] == "ok"
                     else "observation_incomplete_or_failed"}
    result_written = False
    if output:
        try:
            atomic_json(output, report)
            result_written = True
        except Exception as exc:
            report["status"] = "error"
            report["run"] = {"status": "failed", "reason": "result_write_failed"}
            report["issues"].append({"code": "result_write_failed", "type": type(exc).__name__, "message": str(exc)})
    print("BLENDER_PROBE_RESULT " + json.dumps({"status": report["status"], "run_id": report["run_id"],
                                               "operation_id": report["operation_id"], "output": output,
                                               "result_written": result_written,
                                               "issues": report["issues"] if not result_written else []}))
    if report["status"] != "ok":
        raise ProbeError(f"Probe {report['status']}; inspect JSON issues/truncation (run {report['run_id']})")


if __name__ == "__main__":
    main()
