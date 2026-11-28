#!/usr/bin/env python3
"""Read-only CURRENT-POSE vehicle observations; see references/blender-audit.md.

Run inside Blender with --python-exit-code 1 and CLI arguments after --.
The helper neither changes the timeline nor certifies a whole vehicle.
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
import re
import struct
import sys
import tempfile

VERSION = "1.0"
COORDINATES = "right_handed_x_forward_y_left_z_up_m"
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,95}\Z")
MAX_BYTES = 4 * 1024 * 1024
MAX_VERTICES = 1000000
MAX_TOTAL_VERTICES = 4000000
RIGID_TOLERANCE = 1e-6


class AuditError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise AuditError(message)


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def digest(data):
    return hashlib.sha256(canonical(data).encode()).hexdigest()


def finite(value):
    value = float(value)
    require(math.isfinite(value), "nonfinite coordinate or transform")
    return 0.0 if value == 0 else value


def text_value(value, where, limit=512):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip()
            and not any(ord(x) < 32 or ord(x) == 127 for x in value), where + " must be bounded nonempty text")


def identifier(value, where):
    require(isinstance(value, str) and ID.fullmatch(value), where + " is not a supported stable ID")


def selector(value, where):
    require(isinstance(value, dict) and len(value) == 1 and set(value) <= {"object_name", "persistent_id"},
            where + " must specify exactly one object_name or persistent_id")
    text_value(next(iter(value.values())), where, 256)


def validate_contract(doc):
    required = {"schema_version", "operation_id", "pose_id", "frame_id", "coordinate_system",
                "meters_per_blender_unit", "scale_basis", "frame", "anchors", "components", "area_epsilon_m2"}
    require(isinstance(doc, dict) and required <= set(doc) and set(doc) <= required | {"id_property"},
            "missing or unsupported contract fields")
    require(doc["schema_version"] == VERSION and doc["coordinate_system"] == COORDINATES,
            "unsupported schema or coordinate system")
    for key in ("operation_id", "pose_id", "frame_id"):
        identifier(doc[key], key)
    for key, minimum, maximum in (("meters_per_blender_unit", 1e-9, 1e6), ("area_epsilon_m2", 0, 1)):
        value = doc[key]
        require(type(value) in (int, float) and math.isfinite(value) and minimum <= value <= maximum,
                key + " must be a finite number in the supported range")
    text_value(doc["scale_basis"], "scale_basis", 2048)
    text_value(doc.get("id_property", "vehicle_id"), "id_property", 128)
    selector(doc["frame"], "frame")
    seen = set()
    for key, limit in (("anchors", 512), ("components", 256)):
        rows = doc[key]
        require(isinstance(rows, list) and len(rows) <= limit, key + " exceeds supported size")
        for row in rows:
            expected = {"id", "selector"} | ({"topology_intent"} if key == "components" else set())
            require(isinstance(row, dict) and set(row) == expected, key + " entry has missing or unsupported fields")
            identifier(row["id"], key + ".id")
            require(row["id"].casefold() not in seen, "duplicate case-insensitive observation ID")
            seen.add(row["id"].casefold())
            selector(row["selector"], key + ".selector")
            if key == "components":
                require(row["topology_intent"] in {"closed_shell", "open_surface", "diagnostic"},
                        "unsupported topology_intent")
    require(doc["anchors"] or doc["components"], "at least one anchor or component is required")


def load_contract(path):
    def pairs(values):
        result = {}
        for key, value in values:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def bad(value):
        raise AuditError("nonfinite JSON constant: " + value)
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "input exceeds 4 MiB")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad)
    validate_contract(doc)
    return doc, hashlib.sha256(raw).hexdigest()


def rows(matrix):
    return [[finite(value) for value in row] for row in matrix]


def rigid_frame(matrix):
    data = rows(matrix)
    require(all(abs(data[3][i] - (1 if i == 3 else 0)) <= RIGID_TOLERANCE for i in range(4)),
            "vehicle frame is not affine")
    basis = matrix.to_3x3()
    for i in range(3):
        require(abs(basis.col[i].length - 1) <= RIGID_TOLERANCE, "vehicle frame must have unit scale")
        for j in range(i):
            require(abs(basis.col[i].dot(basis.col[j])) <= RIGID_TOLERANCE, "vehicle frame must not be sheared")
    require(abs(basis.determinant() - 1) <= RIGID_TOLERANCE, "vehicle frame must be right-handed, without reflection")
    return matrix.inverted()


def resolve(selection, objects, id_property):
    key, value = next(iter(selection.items()))
    if key == "object_name":
        matches = [obj for obj in objects if obj.name_full == value]
    else:
        matches = [obj for obj in objects if isinstance(obj.get(id_property), str) and obj.get(id_property) == value]
    require(len(matches) == 1, "selector must resolve to one active-view-layer object; found " + str(len(matches)))
    obj = matches[0]
    require(not obj.hide_viewport, "object is disabled in the viewport dependency graph")
    return obj


def identity(obj, id_property):
    value = obj.get(id_property)
    return {"name": obj.name_full, "type": obj.type, "persistent_id": value if isinstance(value, str) else None,
            "id_property": id_property, "library": obj.library.filepath if obj.library else None,
            "hide_render": bool(obj.hide_render), "hidden_in_view_layer": bool(obj.hide_get())}


def instance_related(depsgraph):
    pointers = set()
    for instance in depsgraph.object_instances:
        if instance.is_instance:
            pointers.add(instance.object.original.as_pointer())
            if instance.parent is not None:
                pointers.add(instance.parent.original.as_pointer())
    return pointers


def check_ordinary(obj, instanced):
    require(obj.instance_type == "NONE" and obj.as_pointer() not in instanced,
            "instance-related objects are outside this helper's occurrence coverage")


def bounds(points):
    require(points, "mesh has no vertices")
    lower = [min(p[i] for p in points) for i in range(3)]
    upper = [max(p[i] for p in points) for i in range(3)]
    return {"min": lower, "max": upper, "size": [upper[i] - lower[i] for i in range(3)]}


def transform_record(obj, evaluated):
    matrix = evaluated.matrix_world
    basis = matrix.to_3x3()
    lengths = [finite(basis.col[i].length) for i in range(3)]
    require(min(lengths) > 0 and finite(basis.determinant()) != 0, "component transform is singular")
    shear = any(abs(basis.col[i].dot(basis.col[j]) / (lengths[i] * lengths[j])) > RIGID_TOLERANCE
                for i in range(3) for j in range(i))
    return {"matrix_world_blender_units": rows(matrix), "local_scale_signed": [finite(v) for v in obj.scale],
            "evaluated_world_axis_lengths": lengths, "evaluated_world_determinant": finite(basis.determinant()),
            "evaluated_world_has_shear": shear,
            "scale_scope": "Local scale signs are authored object properties; world determinant detects reflection. No unique signed world-axis decomposition is claimed."}


def mesh_observation(mesh, world_matrix, frame_inverse, scale, intent, epsilon):
    world = [world_matrix @ vertex.co for vertex in mesh.vertices]
    world_m = [[finite(v * scale) for v in p] for p in world]
    frame_m = [[finite(v * scale) for v in frame_inverse @ p] for p in world]
    geometry = hashlib.sha256(b"vehicle_audit.evaluated_frame_geometry.v1\0")
    geometry.update(struct.pack("<3Q", len(mesh.vertices), len(mesh.edges), len(mesh.polygons)))
    for point in frame_m:
        geometry.update(struct.pack("<3d", *point))
    incidence, orientation = Counter(), Counter()
    referenced = set()
    repeated_faces = 0
    for edge in mesh.edges:
        key = tuple(sorted(edge.vertices))
        incidence[key] += 0
        geometry.update(struct.pack("<2Q", *edge.vertices))
    for polygon in mesh.polygons:
        vertices = tuple(polygon.vertices)
        geometry.update(struct.pack("<Q", len(vertices)))
        geometry.update(struct.pack("<" + str(len(vertices)) + "Q", *vertices))
        referenced.update(vertices)
        repeated_faces += int(len(set(vertices)) != len(vertices))
        for a, b in zip(vertices, vertices[1:] + vertices[:1]):
            key = (min(a, b), max(a, b))
            incidence[key] += 1
            orientation[key] += 1 if a < b else -1
    mesh.calc_loop_triangles()
    degenerate = 0
    for tri in mesh.loop_triangles:
        a, b, c = [world[index] for index in tri.vertices]
        area = finite((b-a).cross(c-a).length * .5 * scale * scale)
        degenerate += int(area <= epsilon)
    diagnostics = {"vertices": len(mesh.vertices), "edges": len(mesh.edges), "polygons": len(mesh.polygons),
                   "triangles": len(mesh.loop_triangles), "boundary_edges": sum(n == 1 for n in incidence.values()),
                   "wire_edges": sum(n == 0 for n in incidence.values()),
                   "edges_with_more_than_two_faces": sum(n > 2 for n in incidence.values()),
                   "two_face_edges_with_equal_winding": sum(n == 2 and abs(orientation[k]) == 2 for k, n in incidence.items()),
                   "vertices_without_faces": len(mesh.vertices) - len(referenced),
                   "faces_with_repeated_vertices": repeated_faces, "triangles_at_or_below_area_epsilon": degenerate}
    checks = ["wire_edges", "edges_with_more_than_two_faces", "two_face_edges_with_equal_winding",
              "vertices_without_faces", "faces_with_repeated_vertices", "triangles_at_or_below_area_epsilon"]
    if intent == "closed_shell":
        checks.append("boundary_edges")
    failures = [key for key in checks if diagnostics[key]]
    if not mesh.polygons:
        failures.append("no_polygons")
    status = "unverified" if intent == "diagnostic" else ("fail" if failures else "pass")
    return {"status": "observed", "bounds_world_m": bounds(world_m), "bounds_frame_m": bounds(frame_m),
            "evaluated_geometry_sha256": geometry.hexdigest(), "topology": diagnostics,
            "topology_intent": intent, "check": {"status": status, "findings": failures,
                "scope": "Declared edge incidence, adjacent face winding, referenced vertices and triangulated area only; not vertex-manifoldness, self-intersection, containment, collision, thickness, normals, curvature or engineering."}}


def audit(contract, input_sha256=None):
    validate_contract(contract)
    import bpy
    scale = contract["meters_per_blender_unit"]
    id_property = contract.get("id_property", "vehicle_id")
    scene, layer = bpy.context.scene, bpy.context.view_layer
    require(bpy.context.mode == "OBJECT", "audit requires Object Mode; it does not change modes")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = list(layer.objects)
    instanced = instance_related(depsgraph)
    frame = resolve(contract["frame"], objects, id_property)
    require(frame.type == "EMPTY", "vehicle frame must be an explicit Empty")
    check_ordinary(frame, instanced)
    frame_world = frame.evaluated_get(depsgraph).matrix_world.copy()
    inverse = rigid_frame(frame_world)
    report = {"schema_version": VERSION, "tool": "blender_vehicle_audit", "tool_version": VERSION,
              "operation_id": contract["operation_id"], "pose_id": contract["pose_id"], "frame_id": contract["frame_id"],
              "coordinate_system": COORDINATES, "input_sha256": input_sha256 or digest(contract),
              "input_digest_mode": "source_bytes" if input_sha256 else "canonical_json",
              "observed_utc": datetime.now(timezone.utc).isoformat(),
              "run": {"status": "completed"}, "check": {"status": "unverified", "scope": "Current-pose observations only; no complete vehicle readiness."},
              "scene": {"file_path": bpy.data.filepath, "is_dirty": bool(bpy.data.is_dirty), "scene": scene.name,
                        "view_layer": layer.name, "frame_current": scene.frame_current, "frame_subframe": scene.frame_subframe,
                        "blender_version": bpy.app.version_string, "scene_unit_scale_length": finite(scene.unit_settings.scale_length)},
              "frame": {"identity": identity(frame, id_property), "matrix_world_blender_units": rows(frame_world)},
              "metric": {"meters_per_blender_unit": scale, "basis": contract["scale_basis"],
                         "physical_scale_verified": False, "area_epsilon_m2": contract["area_epsilon_m2"]},
              "anchors": {}, "components": {},
              "limitations": ["Pose ID and frame convention are authored declarations; axes must be physically aligned by the author.",
                  "Observes current Object Mode active-view-layer dependency graph; does not change timeline, evaluate other poses or certify render-only geometry.",
                  "Mesh geometry digest covers ordered evaluated frame-space positions/topology only; not UVs, shading normals, materials, textures, rig state or the full scene.",
                  "Instance occurrences, continuous motion, self-intersections, collisions, material quality, soft-body behavior and engine import are outside coverage."]}
    for item in contract["anchors"]:
        try:
            obj = resolve(item["selector"], objects, id_property)
            require(obj.type == "EMPTY", "anchor must be an explicit Empty; mesh origins and bone names are not inferred hardpoints")
            check_ordinary(obj, instanced)
            matrix = obj.evaluated_get(depsgraph).matrix_world
            rows(matrix)
            point = inverse @ matrix.translation
            record = {"status": "observed", "position_m": [finite(v * scale) for v in point],
                      "world_position_m": [finite(v * scale) for v in matrix.translation], "identity": identity(obj, id_property)}
        except (AuditError, RuntimeError, ValueError) as exc:
            record = {"status": "unverified", "reason": str(exc)}
        report["anchors"][item["id"]] = record
    total_vertices = 0
    for item in contract["components"]:
        mesh, evaluated = None, None
        try:
            obj = resolve(item["selector"], objects, id_property)
            require(obj.type == "MESH", "component must be an ordinary mesh object")
            check_ordinary(obj, instanced)
            evaluated = obj.evaluated_get(depsgraph)
            transform = transform_record(obj, evaluated)
            mesh = evaluated.to_mesh(preserve_all_data_layers=False, depsgraph=depsgraph)
            require(mesh is not None, "no evaluated mesh returned")
            count = len(mesh.vertices)
            require(count <= MAX_VERTICES and total_vertices + count <= MAX_TOTAL_VERTICES, "evaluated mesh vertex budget exceeded")
            total_vertices += count
            record = mesh_observation(mesh, evaluated.matrix_world, inverse, scale,
                                      item["topology_intent"], contract["area_epsilon_m2"])
            record.update({"identity": identity(obj, id_property), "transform": transform})
        except (AuditError, RuntimeError, ValueError) as exc:
            record = {"status": "unverified", "reason": str(exc), "topology_intent": item["topology_intent"]}
        finally:
            if mesh is not None and evaluated is not None:
                evaluated.to_mesh_clear()
        report["components"][item["id"]] = record
    unresolved = ["anchors." + k for k, v in report["anchors"].items() if v["status"] != "observed"]
    unresolved += ["components." + k for k, v in report["components"].items() if v["status"] != "observed"]
    failures = [k for k, v in report["components"].items() if v.get("check", {}).get("status") == "fail"]
    report["coverage"] = {"status": "partial" if unresolved else "complete_for_declared_objects", "unverified": unresolved}
    report["topology_failures"] = failures
    report["observation_sha256"] = digest({key: report[key] for key in ("pose_id", "frame_id", "coordinate_system", "frame", "metric", "anchors", "components")})
    return report


def write_new_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.exists() and not path.is_symlink(), "output already exists")
    descriptor, temporary = tempfile.mkstemp(prefix=".vehicle-audit-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    require(Path(args.input).resolve() != Path(args.output).resolve(), "input and output paths must differ")
    doc, source_hash = load_contract(args.input)
    result = audit(doc, source_hash)
    write_new_json(args.output, result)
    print(json.dumps({"run": result["run"], "coverage": result["coverage"], "check": result["check"],
                      "topology_failures": result["topology_failures"], "output": str(Path(args.output).resolve())}))


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(arguments)
