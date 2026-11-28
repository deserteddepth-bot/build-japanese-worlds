#!/usr/bin/env python3
"""Read-only clearance of a supplied union of convex cells in a saved Blender scene.

blender --background scene.blend --python-exit-code 1 \
  --python blender_clearance.py -- --spec clearance.json \
  --operation-id NEW_OPERATION_ID --output NEW_REPORT.json

See references/clearance.md for the strict input and coverage contract. This is
not a route sweep, arbitrary-mesh solver, minimum-distance query, or render check.
Only a fresh report with run.status=completed and check.status=pass is a pass.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import uuid


VERSION = "1.0.0"
MESH_TYPES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}
HELPER_TYPES = {"EMPTY", "CAMERA", "LIGHT", "ARMATURE", "LATTICE", "SPEAKER"}
MAX_VERTICES = 512
MAX_FACES = 1024
MAX_PAIR_AXES = 200000
MAX_OCCURRENCES = 10000
MAX_MESH_VERTICES = 1000000


class ClearanceError(RuntimeError):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ClearanceError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def artifact(path, role):
    path = Path(path).resolve()
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return {"path": str(path), "sha256": result.hexdigest(), "role": role}


def finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ClearanceError("Nonfinite geometry, transform, or setting")
    return 0.0 if value == 0 else value


def number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (float, int)):
        raise ClearanceError(f"{name} must be a finite number")
    value = finite(value)
    if value < 0 or (positive and value == 0):
        raise ClearanceError(f"{name} must be {'positive' if positive else 'nonnegative'}")
    return value


def names(value, label, nonempty=False):
    if (not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value)
            or len(set(value)) != len(value) or (nonempty and not value)):
        raise ClearanceError(f"{label} requires {'nonempty ' if nonempty else ''}unique object/collection names")
    return value


def load_spec(path):
    def invalid(value):
        raise ClearanceError(f"Invalid JSON constant {value}")
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ClearanceError(f"Duplicate JSON key {key}")
            result[key] = value
        return result
    with Path(path).open(encoding="utf-8") as stream:
        spec = json.load(stream, parse_constant=invalid, object_pairs_hook=unique_keys)
    keys = {"schema_version", "cells", "obstacles", "connectivity", "numerical_epsilon",
            "declared_margin_already_in_cells", "scope"}
    if not isinstance(spec, dict) or set(spec) - keys or spec.get("schema_version") != "1.0":
        raise ClearanceError("Expected clearance specification 1.0 with only documented keys")
    names(spec.get("cells"), "cells", True)
    obstacle = spec.get("obstacles")
    if not isinstance(obstacle, dict) or set(obstacle) - {"scope", "objects", "collections"}:
        raise ClearanceError("obstacles must specify scope and optional objects/collections")
    if obstacle.get("scope") not in {"view-layer", "scene"}:
        raise ClearanceError("obstacles.scope must explicitly be view-layer or scene")
    names(obstacle.get("objects", []), "obstacles.objects", "objects" in obstacle)
    names(obstacle.get("collections", []), "obstacles.collections", "collections" in obstacle)
    if set(spec["cells"]) & set(obstacle.get("objects", [])):
        raise ClearanceError("An explicitly named obstacle cannot also be a clearance cell")
    if spec.get("connectivity") not in {"required", "not-required"}:
        raise ClearanceError("connectivity must explicitly be required or not-required")
    spec["numerical_epsilon"] = number(spec.get("numerical_epsilon"), "numerical_epsilon", True)
    spec["declared_margin_already_in_cells"] = number(
        spec.get("declared_margin_already_in_cells"), "declared_margin_already_in_cells")
    scope = spec.get("scope", {})
    scope_keys = {"scene_revision", "contract_version", "dependency_digest"}
    if (not isinstance(scope, dict) or set(scope) - scope_keys or
            any(not isinstance(value, str) or not value.strip() for value in scope.values())):
        raise ClearanceError("scope accepts nonempty scene_revision, contract_version, dependency_digest strings")
    return spec


def sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def dot(a, b):
    return math.fsum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def unit(a):
    length = math.hypot(*a)
    return tuple(finite(x / length) for x in a) if length else None


def direction(a):
    a = unit(a)
    if a is not None and next(x for x in a if x != 0) < 0:
        a = tuple(-x for x in a)
    return a


def bounds(vertices):
    if not vertices:
        return None
    return {"min": [min(v[i] for v in vertices) for i in range(3)],
            "max": [max(v[i] for v in vertices) for i in range(3)]}


def bounds_gap(a, b):
    return max(max(a["min"][i] - b["max"][i], b["min"][i] - a["max"][i]) for i in range(3))


def groups(count, edges):
    adjacency = [set() for _ in range(count)]
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    unseen, result = set(range(count)), []
    while unseen:
        todo, found = [min(unseen)], set()
        while todo:
            current = todo.pop()
            if current not in found:
                found.add(current)
                todo.extend(adjacency[current] - found)
        unseen -= found
        result.append(sorted(found))
    return result


def split_components(mesh):
    vertex_groups = groups(len(mesh["vertices"]), mesh["edges"])
    labels = {vertex: index for index, group in enumerate(vertex_groups) for vertex in group}
    result = [{"vertices": [mesh["vertices"][i] for i in group], "edges": [], "faces": []}
              for group in vertex_groups]
    local = {vertex: index for group in vertex_groups for index, vertex in enumerate(group)}
    for edge in mesh["edges"]:
        result[labels[edge[0]]]["edges"].append(tuple(local[i] for i in edge))
    for face in mesh["faces"]:
        if not face or len({labels[i] for i in face}) != 1:
            raise ClearanceError("Invalid face connectivity in evaluated mesh")
        result[labels[face[0]]]["faces"].append(tuple(local[i] for i in face))
    return result


def convex(component, epsilon):
    """Validate a single closed orientable convex polyhedral boundary, without repair."""
    vertices, faces = component["vertices"], component["faces"]
    def invalid(reason):
        return {"supported": False, "reason": reason}
    if len(vertices) < 4 or len(faces) < 4:
        return invalid("not_a_closed_volume")
    if len(vertices) > MAX_VERTICES or len(faces) > MAX_FACES:
        return invalid("component_complexity_limit")
    if 128 * sys.float_info.epsilon * max(1.0, *(abs(x) for v in vertices for x in v)) > epsilon:
        return invalid("epsilon_below_world_coordinate_roundoff_guard")
    for a, b in itertools.combinations(vertices, 2):
        if math.dist(a, b) <= epsilon:
            return invalid("coincident_or_near_coincident_vertices")
    center = tuple(math.fsum(v[i] for v in vertices) / len(vertices) for i in range(3))
    edge_faces, vertex_links, face_keys, planes = defaultdict(list), defaultdict(list), set(), []
    for face_index, face in enumerate(faces):
        if len(face) < 3 or len(set(face)) != len(face) or tuple(sorted(face)) in face_keys:
            return invalid("degenerate_or_duplicate_face")
        face_keys.add(tuple(sorted(face)))
        for index, vertex in enumerate(face):
            vertex_links[vertex].append((face[index - 1], face[(index + 1) % len(face)]))
        polygon = [vertices[i] for i in face]
        origin = polygon[0]
        terms = [cross(sub(polygon[i], origin), sub(polygon[i + 1], origin))
                 for i in range(1, len(polygon) - 1)]
        area = tuple(math.fsum(t[i] for t in terms) for i in range(3))
        if math.hypot(*area) <= epsilon * epsilon:
            return invalid("degenerate_face_area")
        normal = unit(area)
        if max(abs(dot(normal, sub(v, origin))) for v in polygon) > epsilon:
            return invalid("nonplanar_face")
        for a, b in zip(face, face[1:] + face[:1]):
            edge = sub(vertices[b], vertices[a])
            if math.hypot(*edge) <= epsilon:
                return invalid("degenerate_edge")
            inward = cross(normal, unit(edge))
            if min(dot(inward, sub(v, vertices[a])) for v in polygon) < -epsilon:
                return invalid("nonconvex_or_self_crossing_face")
            edge_faces[tuple(sorted((a, b)))].append((face_index, a, b))
        center_distance = dot(normal, sub(center, origin))
        if abs(center_distance) <= epsilon:
            return invalid("no_resolved_interior_at_epsilon")
        if center_distance > 0:
            normal = tuple(-x for x in normal)
        if max(dot(normal, sub(v, origin)) for v in vertices) > epsilon:
            return invalid("nonconvex_component")
        planes.append((normal, origin))
    raw_edges = [tuple(sorted(edge)) for edge in component["edges"]]
    if len(set(raw_edges)) != len(raw_edges) or set(raw_edges) != set(edge_faces):
        return invalid("loose_duplicate_or_unmatched_edges")
    if any(len(items) != 2 for items in edge_faces.values()):
        return invalid("open_or_nonmanifold_edges")
    if any(items[0][1:] != tuple(reversed(items[1][1:])) for items in edge_faces.values()):
        return invalid("inconsistent_face_winding")
    for links in vertex_links.values():
        neighbors = sorted({v for edge in links for v in edge})
        indices = {v: i for i, v in enumerate(neighbors)}
        if (any(sum(v in edge for edge in links) != 2 for v in neighbors)
                or len(groups(len(neighbors), [(indices[a], indices[b]) for a, b in links])) != 1):
            return invalid("nonmanifold_vertex_link")
    if len(vertices) - len(edge_faces) + len(faces) != 2:
        return invalid("non_spherical_boundary_topology")
    if len(groups(len(faces), [(items[0][0], items[1][0]) for items in edge_faces.values()])) != 1:
        return invalid("disconnected_face_boundary")
    normals = sorted({direction(n) for n, _ in planes})
    directions = sorted({direction(sub(vertices[b], vertices[a])) for a, b in edge_faces})
    return {"supported": True, "reason": "closed_convex_polyhedron", "vertices": vertices,
            "bounds": bounds(vertices), "center": center, "planes": planes,
            "normals": normals, "edge_directions": directions}


def sat(a, b, epsilon):
    """All face normals and nonzero edge cross products; no boundary-only test."""
    if bounds_gap(a["bounds"], b["bounds"]) > epsilon:
        return {"relation": "separated", "method": "world_aabb"}
    axis_bound = len(a["normals"]) + len(b["normals"]) + len(a["edge_directions"]) * len(b["edge_directions"])
    if axis_bound > MAX_PAIR_AXES:
        return {"relation": "unverified", "reason": "pair_axis_limit", "candidate_axis_bound": axis_bound}
    origin = a["center"]
    av = [sub(v, origin) for v in a["vertices"]]
    bv = [sub(v, origin) for v in b["vertices"]]
    axes = itertools.chain(a["normals"], b["normals"],
                           (unit(cross(x, y)) for x in a["edge_directions"] for y in b["edge_directions"]))
    maximum_gap, tested = -math.inf, 0
    for axis in axes:
        if axis is None:  # Exactly parallel edge directions contribute no axis.
            continue
        pa, pb = [dot(v, axis) for v in av], [dot(v, axis) for v in bv]
        gap = finite(max(min(pa) - max(pb), min(pb) - max(pa)))
        tested += 1
        maximum_gap = max(maximum_gap, gap)
        if gap > epsilon:
            return {"relation": "separated", "method": "convex_sat", "axes_tested": tested,
                    "separating_axis": axis, "projection_gap": gap}
    return {"relation": "overlap_or_touch_within_epsilon", "method": "convex_sat",
            "axes_tested": tested, "maximum_projection_gap": maximum_gap}


def connecting_witness(a, b, epsilon):
    """A strict common interior point proves an edge; failure is inconclusive."""
    start, delta = a["center"], sub(b["center"], a["center"])
    low, high = 0.0, 1.0
    for normal, point in a["planes"] + b["planes"]:
        slope = dot(normal, delta)
        room = -2 * epsilon - dot(normal, sub(start, point))
        if slope == 0:
            if room < 0:
                return None
        elif slope > 0:
            high = min(high, room / slope)
        else:
            low = max(low, room / slope)
        if low > high:
            return None
    t = (low + high) / 2
    witness = tuple(start[i] + t * delta[i] for i in range(3))
    if all(dot(n, sub(witness, p)) < -epsilon for n, p in a["planes"] + b["planes"]):
        return witness
    return None


def connectivity(cells, epsilon, requirement):
    certain, possible, edges = [], [], []
    for i, j in itertools.combinations(range(len(cells)), 2):
        relation = sat(cells[i], cells[j], epsilon)
        if relation["relation"] == "separated":
            continue
        possible.append((i, j))
        witness = connecting_witness(cells[i], cells[j], epsilon)
        if witness is not None:
            certain.append((i, j))
            edges.append({"cells": [i, j], "strict_interior_witness": witness})
    certain_groups, possible_groups = groups(len(cells), certain), groups(len(cells), possible)
    status = "pass" if len(certain_groups) == 1 else "fail" if len(possible_groups) > 1 else "unverified"
    return {"requirement": requirement, "status": status, "witness_edges": edges,
            "witness_connected_groups": certain_groups, "possible_connected_groups": possible_groups,
            "method": "common interior witness on the segment between cell vertex centroids; SAT excludes disjoint pairs",
            "route_coverage_verified": False}


def object_identity(obj):
    obj = obj.original
    return {"name": obj.name_full, "library": obj.library.filepath if obj.library else None}


def matrix_rows(matrix):
    return [[finite(x) for x in row] for row in matrix]


def geometry(obj, matrix, depsgraph):
    rows = matrix_rows(matrix)
    mesh = None
    try:
        mesh = obj.to_mesh(preserve_all_data_layers=False, depsgraph=depsgraph)
        if mesh is None:
            raise ClearanceError("Evaluated conversion returned no mesh")
        if len(mesh.vertices) > MAX_MESH_VERTICES:
            raise ClearanceError("Evaluated mesh exceeds snapshot vertex limit")
        vertices = []
        for vertex in mesh.vertices:
            local = [finite(x) for x in vertex.co]
            vertices.append(tuple(finite(math.fsum(rows[i][j] * local[j] for j in range(3)) + rows[i][3])
                                  for i in range(3)))
        return {"vertices": vertices, "edges": [tuple(e.vertices) for e in mesh.edges],
                "faces": [tuple(p.vertices) for p in mesh.polygons]}
    finally:
        if mesh is not None:
            obj.to_mesh_clear()


def unsupported_generation(obj):
    if any(mod.type == "NODES" for mod in obj.modifiers):
        return "geometry_nodes_may_contain_unobserved_nonmesh_components"
    if obj.particle_systems:
        return "particle_system_geometry_not_fully_observed"
    return None


def select_obstacles(bpy, spec, cell_pointers):
    scope = spec["obstacles"]
    available = list(bpy.context.scene.objects if scope["scope"] == "scene" else bpy.context.view_layer.objects)
    requested = set(scope.get("objects", []))
    if requested - {obj.name_full for obj in available}:
        raise ClearanceError(f"Obstacle names absent from scope: {sorted(requested - {obj.name_full for obj in available})}")
    if any(sum(obj.name_full == name for obj in available) != 1 for name in requested):
        raise ClearanceError("Explicit obstacle names must resolve uniquely in the declared scope")
    selected = [obj for obj in available if not requested or obj.name_full in requested]
    wanted_collections = set(scope.get("collections", []))
    if wanted_collections:
        collections = [bpy.context.scene.collection, *bpy.context.scene.collection.children_recursive]
        missing = wanted_collections - {collection.name_full for collection in collections}
        if missing:
            raise ClearanceError(f"Obstacle collections absent from active scene: {sorted(missing)}")
        members = {obj.as_pointer() for collection in collections if collection.name_full in wanted_collections
                   for obj in collection.all_objects}
        selected = [obj for obj in selected if obj.as_pointer() in members]
    if (requested or wanted_collections) and not selected:
        raise ClearanceError("Obstacle selection is empty; use an existing explicit scope")
    excluded = [obj.name_full for obj in selected if obj.as_pointer() in cell_pointers]
    return sorted([obj for obj in selected if obj.as_pointer() not in cell_pointers], key=lambda o: o.name_full), sorted(excluded)


def occurrences(depsgraph, selected, cell_pointers):
    pointers = {obj.as_pointer() for obj in selected}
    result, cell_instances = [], []
    for item in depsgraph.object_instances:
        if not item.is_instance:
            continue
        obj, parent = item.object, item.parent.original if item.parent else None
        original = obj.original
        if original.as_pointer() in cell_pointers or (parent and parent.as_pointer() in cell_pointers):
            cell_instances.append(original.name_full)
        if original.as_pointer() not in pointers and (parent is None or parent.as_pointer() not in pointers):
            continue
        record = {"kind": "instance", "source": object_identity(original),
                  "instancer": object_identity(parent) if parent else None,
                  "evaluation_instance_id": list(item.persistent_id), "matrix_world": matrix_rows(item.matrix_world)}
        result.append((record, obj, item.matrix_world.copy()))
        if len(result) > MAX_OCCURRENCES:
            raise ClearanceError("Instance occurrence limit exceeded; scope the task more narrowly")
    return sorted(result, key=lambda row: digest(row[0])), cell_instances


def inspect_scene(bpy, args, spec, report):
    if not bpy.app.background or not bpy.data.filepath:
        raise ClearanceError("Run in a fresh background process on a saved .blend file")
    dirty_before = bool(bpy.data.is_dirty)
    scene_path = Path(bpy.data.filepath).resolve()
    scene_before = artifact(scene_path, "saved_scene")
    report["inputs"] = [scene_before, artifact(args.spec, "clearance_specification"), artifact(__file__, "method_implementation")]
    report["scope"] = {key: spec.get("scope", {}).get(key) for key in ("scene_revision", "contract_version", "dependency_digest")}
    epsilon = spec["numerical_epsilon"]
    report["check"]["tolerance"] = {"numerical_epsilon_blender_units": epsilon,
        "declared_margin_already_in_cells_blender_units": spec["declared_margin_already_in_cells"],
        "connectivity": spec["connectivity"]}
    view_list = list(bpy.context.view_layer.objects)
    view_objects = {obj.name_full: obj for obj in view_list}
    missing_cells = set(spec["cells"]) - set(view_objects)
    if missing_cells:
        raise ClearanceError(f"Cells absent from the active view layer: {sorted(missing_cells)}")
    if any(sum(obj.name_full == name for obj in view_list) != 1 for name in spec["cells"]):
        raise ClearanceError("Cell names must resolve uniquely in the active view layer")
    cell_objects = [view_objects[name] for name in spec["cells"]]
    cell_pointers = {obj.as_pointer() for obj in cell_objects}
    selected, excluded = select_obstacles(bpy, spec, cell_pointers)
    if len(selected) > MAX_OCCURRENCES:
        raise ClearanceError("Object occurrence limit exceeded; scope the task more narrowly")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    instance_items, cell_instances = occurrences(depsgraph, selected, cell_pointers)
    report["scene"] = {"file": str(scene_path), "name": bpy.context.scene.name,
        "view_layer": bpy.context.view_layer.name, "frame": bpy.context.scene.frame_current,
        "subframe": finite(bpy.context.scene.frame_subframe), "depsgraph_mode": depsgraph.mode,
        "nominal_meters_per_blender_unit": finite(bpy.context.scene.unit_settings.scale_length),
        "physical_scale_verified": False, "dirty_before": dirty_before}
    report["runtime"] = {"blender_version": bpy.app.version_string, "tool_version": VERSION}
    report["coverage"] = {"obstacle_selection": spec["obstacles"], "excluded_cell_objects": excluded,
        "selected_obstacle_objects": [obj.name_full for obj in selected],
        "instance_semantics": "active-depsgraph generated occurrences whose source or immediate instancer is selected",
        "cell_instances_detected": sorted(set(cell_instances)), "route_coverage_verified": False,
        "authored_margin_applied_by_tool": False, "authored_margin_independently_verified": False}
    cells, cell_records, obstacle_records, collisions, unknowns = [], [], [], [], []
    report.update(cells=cell_records, obstacles=obstacle_records, collisions=collisions, unverified=unknowns)
    for obj in cell_objects:
        record = {"source": object_identity(obj)}
        cell_records.append(record)
        reason = unsupported_generation(obj)
        if obj.type != "MESH" or reason:
            record.update(supported=False, reason=reason or "cell_must_be_mesh")
            continue
        evaluated = obj.evaluated_get(depsgraph)
        if not evaluated.is_evaluated:
            record.update(supported=False, reason="cell_evaluation_unavailable")
            continue
        snapshot = geometry(evaluated, evaluated.matrix_world, depsgraph)
        record.update(matrix_world=matrix_rows(evaluated.matrix_world), geometry_sha256=digest(snapshot))
        components = split_components(snapshot)
        validation = convex(components[0], epsilon) if len(components) == 1 else {
            "supported": False, "reason": "cell_requires_exactly_one_connected_component"}
        record.update({key: validation[key] for key in ("supported", "reason")})
        if validation["supported"]:
            record["bounds_world_blender_units"] = validation["bounds"]
            cells.append(validation)
    if cell_instances or len(cells) != len(cell_objects):
        report["check"].update(status="blocked", reason="Invalid, unsupported, or instanced clearance cells")
    else:
        report["connectivity"] = connectivity(cells, epsilon, spec["connectivity"])
        items = []
        for obj in selected:
            record = {"kind": "object", "source": object_identity(obj)}
            if obj.name_full not in view_objects:
                record.update(status="unverified", reason="outside_active_view_layer")
                record["occurrence_key"] = digest(record)
                obstacle_records.append(record)
                unknowns.append(record)
            else:
                evaluated = obj.evaluated_get(depsgraph)
                items.append((record, evaluated, evaluated.matrix_world.copy()))
        items.extend(instance_items)
        for record, obj, matrix in items:
            record.update(object_type=obj.type, matrix_world=matrix_rows(matrix))
            record["occurrence_key"] = digest(record)
            obstacle_records.append(record)
            reason = unsupported_generation(obj)
            if reason or obj.type not in MESH_TYPES | HELPER_TYPES or not obj.is_evaluated:
                record.update(status="unverified", reason=reason or "geometry_type_or_evaluation_unsupported")
                unknowns.append({"occurrence_key": record["occurrence_key"], "source": record["source"],
                                 "kind": record["kind"], "reason": record["reason"]})
                continue
            if obj.type in HELPER_TYPES:
                record.update(status="excluded", reason="non_surface_helper; generated occurrences tested separately")
                continue
            try:
                snapshot = geometry(obj, matrix, depsgraph)
                record["geometry_sha256"] = digest(snapshot)
                components = split_components(snapshot)
                record["components"] = []
                for index, component in enumerate(components):
                    box = bounds(component["vertices"])
                    comp = {"index": index, "bounds_world_blender_units": box,
                            "counts": {key: len(value) for key, value in component.items()}}
                    record["components"].append(comp)
                    candidates = [i for i, cell in enumerate(cells) if bounds_gap(box, cell["bounds"]) <= epsilon]
                    if not candidates:
                        comp.update(status="excluded", reason="full_vertex_bounds_disjoint_from_every_cell",
                                    convexity_validation="not_needed_for_disjoint_bounds")
                        continue
                    validation = convex(component, epsilon)
                    if not validation["supported"]:
                        comp.update(status="unverified", reason=validation["reason"], candidate_cells=candidates)
                        unknowns.append({"occurrence_key": record["occurrence_key"],
                                         "source": record["source"], "kind": record["kind"],
                                         "component": index, "cells": candidates, "reason": validation["reason"]})
                        continue
                    comp.update(status="clear", reason="supported_convex_component", pairs=[])
                    for cell_index in candidates:
                        relation = sat(cells[cell_index], validation, epsilon)
                        pair = {"cell": cell_index, **relation}
                        comp["pairs"].append(pair)
                        detail = {"occurrence_key": record["occurrence_key"], "source": record["source"], "kind": record["kind"],
                                  "component": index, **pair}
                        if relation["relation"] == "unverified":
                            comp["status"] = "unverified"
                            unknowns.append(detail)
                        elif relation["relation"] != "separated":
                            comp["status"] = "conflict"
                            collisions.append(detail)
                record["status"] = "observed"
            except (ClearanceError, ArithmeticError, ValueError) as exc:
                record.update(status="unverified", reason=str(exc))
                unknowns.append({"occurrence_key": record["occurrence_key"], "source": record["source"],
                                 "kind": record["kind"], "reason": str(exc)})
        connect_status = report["connectivity"]["status"] if spec["connectivity"] == "required" else "pass"
        if collisions or connect_status == "fail":
            status, reason = "fail", "Obstacle contact/overlap within epsilon, or required cell union is disconnected"
        elif unknowns or connect_status == "unverified":
            status, reason = "unverified", "Unsupported overlapping geometry or connectivity not established"
        else:
            status, reason = "pass", "Supplied cell union is clear within the declared evaluated-geometry scope"
        report["check"].update(status=status, reason=reason)
    report["check"]["measurements"] = {"cell_count": len(cell_objects), "valid_cell_count": len(cells),
        "obstacle_occurrence_count": len(obstacle_records), "conflict_pair_count": len(collisions),
        "unverified_item_count": len(unknowns)}
    scene_after = artifact(scene_path, "saved_scene")
    report["preservation"] = {"input_file_sha256_before": scene_before["sha256"],
        "input_file_sha256_after": scene_after["sha256"], "saved_file_unchanged": scene_before == scene_after,
        "dirty_after": bool(bpy.data.is_dirty), "dirty_flag_changed": dirty_before != bool(bpy.data.is_dirty),
        "scene_saved_by_tool": False}
    if scene_before != scene_after or dirty_before != bool(bpy.data.is_dirty):
        report["check"].update(status="blocked", reason="Input preservation check did not pass")
    report["computed_geometry_sha256"] = digest({"scene": report["scene"], "runtime": report["runtime"], "cells": cell_records,
        "obstacles": [{key: row.get(key) for key in ("kind", "source", "instancer", "evaluation_instance_id",
                       "matrix_world", "object_type", "geometry_sha256")} for row in obstacle_records]})
    report["result_sha256"] = digest({"spec": spec, "geometry": report["computed_geometry_sha256"],
        "check": report["check"], "connectivity": report.get("connectivity"), "obstacles": obstacle_records})


def fresh_output(path):
    path = Path(path).expanduser().absolute()
    if path.suffix.lower() != ".json" or path.is_symlink() or path.exists():
        raise ClearanceError("Output must be a fresh, nonexistent .json path, not a symlink or any input file")
    return path


def atomic_json(path, report):
    path = fresh_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         prefix=f".{path.name}.", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(report, stream, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)  # Atomic publication without replacing any existing path.
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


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
    report = {"schema_version": "2.0", "run": {"id": str(uuid.uuid4()),
        "operation_id": option_hint(argv, "--operation-id"), "status": "failed",
        "tool": "blender_clearance", "tool_version": VERSION,
        "started_at_utc": datetime.now(timezone.utc).isoformat()},
        "scope": {}, "check": {"id": option_hint(argv, "--check-id") or "clearance",
            "status": "blocked", "method": {"id": "convex_cell_union_sat", "version": VERSION},
            "measurements": {}, "tolerance": {}, "reason": "Execution did not complete"},
        "inputs": [], "evidence": [], "limitations": [
            "Only supplied cells, declared obstacle selection, current frame/view layer and active dependency graph are checked.",
            "No route generation, curved-route or swept-profile coverage proof, minimum distance, or safety-margin construction.",
            "Numeric epsilon is a floating-point tolerance, not authored physical safety margin; near contact fails conservatively.",
            "Supported solids have validated closed convex connected mesh boundaries; no automatic convexification or repair.",
            "Only mesh geometry and declared mesh-convertible surfaces are covered; unsupported overlaps cannot pass.",
            "Geometry Nodes and particle-system completeness, render-only geometry, other frames and engine collision are unverified.",
            "Scope labels, physical scale and margin inclusion are caller declarations, not authenticated by this tool.",
            "Floating-point implementation, not exact predicates or a formal engineering clearance certification.",
        ]}
    written = False
    try:
        parser = Parser(description=__doc__)
        parser.add_argument("--spec", required=True)
        parser.add_argument("--output", required=True)
        parser.add_argument("--operation-id", required=True)
        parser.add_argument("--check-id", default="clearance")
        args = parser.parse_args(argv)
        blender_argv = sys.argv[:sys.argv.index("--")] if "--" in sys.argv else sys.argv
        exit_flags = [(i, blender_argv[i + 1] if i + 1 < len(blender_argv) else None)
                      for i, value in enumerate(blender_argv) if value == "--python-exit-code"]
        if (not exit_flags or "--python" not in blender_argv or any(value != "1" for _, value in exit_flags)
                or any(i > blender_argv.index("--python") for i, _ in exit_flags)
                or any(value.startswith("--python-exit-code=") for value in blender_argv)):
            raise ClearanceError("Blender must be invoked with --python-exit-code 1 before --python")
        if not args.operation_id.strip() or not args.check_id.strip():
            raise ClearanceError("operation-id and check-id must be nonempty")
        fresh_output(args.output)
        spec = load_spec(args.spec)
        import bpy
        protected = {Path(__file__).resolve(), Path(args.spec).resolve(), Path(bpy.data.filepath).resolve()}
        if Path(args.output).expanduser().resolve() in protected:
            output = None
            raise ClearanceError("Output collides with an input")
        inspect_scene(bpy, args, spec, report)
        report["run"]["status"] = "completed"
    except Exception as exc:
        report["run"]["error"] = {"type": type(exc).__name__, "message": str(exc)}
        report["check"].update(status="blocked", reason=str(exc))
    report["run"]["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    if output:
        try:
            atomic_json(output, report)
            written = True
        except Exception as exc:
            report["run"].update(status="failed", error={"type": type(exc).__name__, "message": str(exc)})
            report["check"].update(status="blocked", reason="Fresh result publication failed")
    print("BLENDER_CLEARANCE_RESULT " + json.dumps({"run_id": report["run"]["id"],
        "operation_id": report["run"]["operation_id"], "run_status": report["run"]["status"],
        "check_status": report["check"]["status"], "output": output, "result_written": written,
        "error": report["run"].get("error")}))
    if not written or report["run"]["status"] != "completed" or report["check"]["status"] != "pass":
        raise ClearanceError(f"Clearance {report['check']['status']}; inspect fresh JSON (run {report['run']['id']})")


if __name__ == "__main__":
    main()
