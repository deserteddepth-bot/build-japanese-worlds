#!/usr/bin/env python3
"""Read-only sampled route survey. Run in Blender; see road-visibility.md.

Projected bounds are conservative estimates. A miss is not proof of invisibility.
Only explicitly named, ordinary evaluated meshes are supported as targets.
"""
import argparse
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import uuid

VERSION = "1.0"


def _number(value, name, low=None, high=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite numeric data")
    if (low is not None and value < low) or (high is not None and value > high):
        raise ValueError(f"{name} is outside the supported range")
    return float(value)


def _text(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 512:
        raise ValueError(f"{name} must be a nonempty string of at most 512 characters")
    return value


def _vec(value, name):
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"{name} must have three components")
    return tuple(_number(v, name, -1e9, 1e9) for v in value)


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _unit(a):
    length = math.sqrt(_dot(a, a))
    if length < 1e-10:
        raise ValueError("Camera target and up must define a nondegenerate frame")
    return tuple(v/length for v in a)


def _basis(camera):
    forward = _unit(_sub(camera["target_m"], camera["position_m"]))
    right = _unit(_cross(forward, camera["up"]))
    up = _unit(_cross(right, forward))
    return right, up, forward


def validate_contract(data):
    if not isinstance(data, dict) or data.get("schema_version") != VERSION:
        raise ValueError("Expected a schema_version 1.0 object")
    allowed = {"schema_version", "operation_id", "route_id", "frame_id", "meters_per_blender_unit",
               "scale_basis", "cameras", "targets", "surface_samples_per_object", "near_m", "ray_epsilon_m"}
    if set(data)-allowed:
        raise ValueError("Unknown contract fields: " + ", ".join(sorted(set(data)-allowed)))
    for name in ("operation_id", "route_id", "frame_id", "scale_basis"):
        _text(data.get(name), name)
    _number(data.get("meters_per_blender_unit"), "meters_per_blender_unit", 1e-6, 1e6)
    samples = data.get("surface_samples_per_object", 32)
    if isinstance(samples, bool) or not isinstance(samples, int) or not 2 <= samples <= 128:
        raise ValueError("surface_samples_per_object must be an integer from 2 through 128")
    _number(data.get("near_m", .01), "near_m", 1e-6, 10)
    _number(data.get("ray_epsilon_m", .002), "ray_epsilon_m", 1e-7, .1)
    cameras = data.get("cameras")
    targets = data.get("targets")
    if not isinstance(cameras, list) or not 1 <= len(cameras) <= 500:
        raise ValueError("Supply 1 through 500 explicit camera samples")
    if not isinstance(targets, list) or not 1 <= len(targets) <= 2000:
        raise ValueError("Supply 1 through 2000 named targets")
    ids = set()
    for camera in cameras:
        if not isinstance(camera, dict) or set(camera) != {"id", "position_m", "target_m", "up", "fov_y_deg", "aspect", "height_px"}:
            raise ValueError("Camera fields must be id, position_m, target_m, up, fov_y_deg, aspect, height_px")
        identifier = _text(camera["id"], "camera.id")
        if identifier in ids:
            raise ValueError("Duplicate camera ID")
        ids.add(identifier)
        for name in ("position_m", "target_m", "up"):
            _vec(camera[name], "camera."+name)
        _basis(camera)
        _number(camera["fov_y_deg"], "fov_y_deg", 1, 175)
        _number(camera["aspect"], "aspect", .1, 10)
        if isinstance(camera["height_px"], bool) or not isinstance(camera["height_px"], int) or not 16 <= camera["height_px"] <= 32768:
            raise ValueError("height_px must be an integer from 16 through 32768")
    ids, objects = set(), 0
    for target in targets:
        if not isinstance(target, dict) or set(target) != {"id", "object_names"}:
            raise ValueError("Target fields must be id and object_names")
        identifier = _text(target["id"], "target.id")
        if identifier in ids:
            raise ValueError("Duplicate target ID")
        ids.add(identifier)
        names = target["object_names"]
        if not isinstance(names, list) or not names or len(names) > 100:
            raise ValueError("Each target needs 1 through 100 object names")
        for name in names:
            _text(name, "object name")
        if len(set(names)) != len(names):
            raise ValueError("Duplicate object name within target")
        objects += len(names)
    if objects * samples * len(cameras) > 2_000_000:
        raise ValueError("Survey exceeds two million candidate rays; divide it into documented batches")
    return data


def _project(point, camera, basis):
    q = _sub(point, camera["position_m"])
    depth = _dot(q, basis[2])
    if depth <= 0:
        return None
    half_y = math.tan(math.radians(camera["fov_y_deg"])/2)
    return (_dot(q, basis[0])/(depth*half_y*camera["aspect"]),
            _dot(q, basis[1])/(depth*half_y), depth)


def projected_bounds(corners, camera, near):
    basis = _basis(camera)
    depths = [_dot(_sub(p, camera["position_m"]), basis[2]) for p in corners]
    if max(depths) <= near:
        return None
    if min(depths) <= near:
        return {"height_px": camera["height_px"], "area_fraction": 1.0,
                "near_plane_crossing": True}
    values = [_project(p, camera, basis) for p in corners]
    x0, x1 = max(-1, min(v[0] for v in values)), min(1, max(v[0] for v in values))
    y0, y1 = max(-1, min(v[1] for v in values)), min(1, max(v[1] for v in values))
    if x1 <= x0 or y1 <= y0:
        return None
    return {"height_px": (y1-y0)*camera["height_px"]/2,
            "area_fraction": (x1-x0)*(y1-y0)/4, "near_plane_crossing": False}


def _mesh_sample(obj, depsgraph, scale, samples):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        if not mesh or not mesh.vertices or not mesh.polygons:
            raise ValueError("Target has no evaluated polygon surface")
        matrix = evaluated.matrix_world
        vertices = [tuple(float(c)*scale for c in matrix @ v.co) for v in mesh.vertices]
        if any(not math.isfinite(c) for v in vertices for c in v):
            raise ValueError("Evaluated geometry contains nonfinite coordinates")
        low = [min(v[a] for v in vertices) for a in range(3)]
        high = [max(v[a] for v in vertices) for a in range(3)]
        corners = list(itertools.product(*zip(low, high)))
        mesh.calc_loop_triangles()
        count = len(mesh.loop_triangles)
        if count == 0:
            raise ValueError("Target has no evaluated triangles")
        indices = list(range(count)) if count <= samples else sorted({round(i*(count-1)/(samples-1)) for i in range(samples)})
        points = []
        for index in indices:
            triangle = mesh.loop_triangles[index]
            points.append(tuple(sum(vertices[v][a] for v in triangle.vertices)/3 for a in range(3)))
        digest = hashlib.sha256()
        for vertex in vertices:
            digest.update(repr(vertex).encode())
        for polygon in mesh.polygons:
            digest.update(repr(tuple(polygon.vertices)).encode())
        return {"corners": corners, "points": points, "geometry_sha256": digest.hexdigest(),
                "evaluated_vertices": len(vertices), "evaluated_triangles": count}
    finally:
        evaluated.to_mesh_clear()


def survey(contract, input_sha256=None):
    validate_contract(contract)
    import bpy
    from mathutils import Vector
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    scale = contract["meters_per_blender_unit"]
    near = contract.get("near_m", .01)
    epsilon = contract.get("ray_epsilon_m", .002)
    samples = contract.get("surface_samples_per_object", 32)
    instance_sources = set()
    for instance in depsgraph.object_instances:
        if instance.is_instance:
            instance_sources.add(instance.object.original.name)
            if instance.parent:
                instance_sources.add(instance.parent.original.name)
    cache = {}
    targets = []
    for target in contract["targets"]:
        supported, unsupported = [], []
        for name in target["object_names"]:
            if name not in cache:
                obj = bpy.context.view_layer.objects.get(name)
                try:
                    if obj is None or obj.type != "MESH":
                        raise ValueError("Target is missing from the current view layer or is not a mesh")
                    if name in instance_sources or obj.is_instancer:
                        raise ValueError("Instanced target coverage is unsupported; supply an evaluated ordinary mesh copy")
                    if not obj.visible_get(view_layer=bpy.context.view_layer):
                        raise ValueError("Target is hidden in the current view layer")
                    cache[name] = _mesh_sample(obj, depsgraph, scale, samples)
                except (ValueError, RuntimeError) as error:
                    cache[name] = {"unsupported": str(error)}
            item = cache[name]
            if "unsupported" in item:
                unsupported.append({"object": name, "reason": item["unsupported"]})
            else:
                supported.append((name, item))
        per_camera = []
        target_names = {name for name, _ in supported}
        for camera in contract["cameras"]:
            basis = _basis(camera)
            projected = []
            rays, hits = 0, 0
            hit_objects = set()
            for name, item in supported:
                bounds = projected_bounds(item["corners"], camera, near)
                if bounds:
                    projected.append(bounds)
                for point in item["points"]:
                    p = _project(point, camera, basis)
                    if not p or p[2] <= near or abs(p[0]) > 1 or abs(p[1]) > 1:
                        continue
                    delta = _sub(point, camera["position_m"])
                    length_m = math.sqrt(_dot(delta, delta))
                    if length_m <= epsilon:
                        continue
                    rays += 1
                    hit, location, normal, face, obj, matrix = scene.ray_cast(
                        depsgraph, Vector(camera["position_m"])/scale,
                        Vector(delta).normalized(), distance=(length_m+epsilon)/scale)
                    if hit and obj is not None and obj.original.name in target_names:
                        hits += 1
                        hit_objects.add(obj.original.name)
            per_camera.append({"camera_id": camera["id"], "ray_samples": rays, "target_hits": hits,
                               "hit_objects": sorted(hit_objects), "sample_visible": hits > 0,
                               "max_object_height_px": max((x["height_px"] for x in projected), default=0),
                               "max_object_area_fraction": max((x["area_fraction"] for x in projected), default=0),
                               "near_plane_crossing": any(x["near_plane_crossing"] for x in projected)})
        visible = sum(x["sample_visible"] for x in per_camera)
        status = "visible" if visible else "not_observed"
        if unsupported:
            status = "unknown"
        targets.append({"id": target["id"], "status": status, "basis": "supplied_camera_route_observation",
                        "scope": "opaque first-hit samples in the active Blender dependency graph",
                        "visible_camera_count": visible, "route_sample_count": len(per_camera),
                        "max_projected_height_px": max((x["max_object_height_px"] for x in per_camera), default=0),
                        "direct_detail_priority": "priority" if status in ("visible", "unknown") else "review",
                        "unsupported": unsupported, "cameras": per_camera,
                        "geometry": [{"object": name, "sha256": item["geometry_sha256"],
                                      "vertices": item["evaluated_vertices"], "triangles": item["evaluated_triangles"]}
                                     for name, item in supported]})
    return {"schema_version": VERSION, "tool": "blender_route_visibility", "tool_version": VERSION,
            "operation_id": contract["operation_id"], "run_id": str(uuid.uuid4()),
            "input_sha256": input_sha256, "route_id": contract["route_id"], "frame_id": contract["frame_id"],
            "run": {"status": "completed"},
            "check": {"status": "unverified", "reason": "Sample observations do not certify full-route or engine visibility"},
            "scene": {"file": bpy.data.filepath or None, "unsaved_changes": bpy.data.is_dirty,
                      "name": scene.name, "view_layer": bpy.context.view_layer.name,
                      "frame": scene.frame_current, "blender_version": bpy.app.version_string,
                      "meters_per_blender_unit": scale, "scale_basis": contract["scale_basis"]},
            "targets": targets,
            "limitations": ["Camera poses and metric scale are supplied, not recovered from photographs.",
                            "Screen bounds are conservative geometry estimates, not rendered pixel masks.",
                            "Rays treat all encountered geometry as opaque, including glass and cutout foliage.",
                            "A miss or out-of-frame sample never proves invisibility between route samples.",
                            "Instance targets, render-only geometry, shader displacement and dynamic state are not certified.",
                            "Off-camera shadows, GI, reflections, mirrors, and alternate cameras require separate review.",
                            "Target geometry hashes do not fingerprint occluders or the entire live scene.",
                            "This survey never deletes geometry, allocates LODs, or establishes Unreal readiness."]}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result


def write_new_json(path, data):
    path = Path(path)
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Refusing existing output: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".route-visibility-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    source, destination = Path(args.input), Path(args.output)
    if destination.exists() or destination.is_symlink() or source.resolve() == destination.resolve():
        raise ValueError("Use a new output path distinct from the input")
    raw = source.read_bytes()
    contract = json.loads(raw, object_pairs_hook=_unique_object,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Nonfinite JSON number: "+value)))
    report = survey(contract, hashlib.sha256(raw).hexdigest())
    write_new_json(destination, report)
    print(json.dumps({"run": report["run"], "check": report["check"], "targets": len(report["targets"])}))


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    main(arguments)
