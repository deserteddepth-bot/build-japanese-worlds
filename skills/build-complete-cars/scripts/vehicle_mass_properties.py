#!/usr/bin/env python3
"""Aggregate supplied disjoint component masses and optional rigid inertias.

No mass is inferred from pictures, appearance, mesh volume or material names.
Read references/mass-properties.md before using the report as project evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

VERSION = "1.0"
AXES = "right_handed_x_forward_y_left_z_up_m"
MAX_BYTES = 4 * 1024 * 1024
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,127}\Z")


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def fields(value, required, optional=(), label="object"):
    require(isinstance(value, dict), label + " must be an object")
    require(set(required) <= value.keys(), label + " has missing fields")
    require(value.keys() <= set(required) | set(optional), label + " has unsupported fields")


def identifier(value, label):
    require(isinstance(value, str) and IDENTIFIER.fullmatch(value), label + " must be a stable ASCII identifier")


def number(value, low, high, label):
    require(type(value) in (int, float), label + " must be a number, not a boolean")
    require(math.isfinite(value) and low <= value <= high, label + " is nonfinite or outside supported bounds")


def vector(value, count, low, high, label):
    require(isinstance(value, list) and len(value) == count, label + " has the wrong length")
    for item in value:
        number(item, low, high, label)


def validate(data):
    fields(data, ("schema_version", "project_id", "operation_id", "frame_id", "coordinate_system", "components"), ("total_mass_range_kg",), "contract")
    require(data["schema_version"] == VERSION, "unsupported schema_version")
    require(data["coordinate_system"] == AXES, "unsupported coordinate_system")
    for key in ("project_id", "operation_id", "frame_id"):
        identifier(data[key], key)
    components = data["components"]
    require(isinstance(components, list) and 1 <= len(components) <= 4096, "components must contain 1 to 4096 entries")
    ids, owners = set(), set()
    for entry in components:
        fields(entry, ("id", "owned_mass_ids", "mass_kg", "center_m", "provenance"), ("principal_inertia_kg_m2", "principal_frame_xyzw"), "component")
        identifier(entry["id"], "component.id")
        require(entry["id"].casefold() not in ids, "duplicate component ID")
        ids.add(entry["id"].casefold())
        owned = entry["owned_mass_ids"]
        require(isinstance(owned, list) and 1 <= len(owned) <= 4096, "owned_mass_ids must be a nonempty bounded list")
        for owner in owned:
            identifier(owner, "mass owner")
            require(owner.casefold() not in owners, "mass ownership repeated: " + owner)
            owners.add(owner.casefold())
        require(len(owners) <= 20000, "too many declared mass owners")
        number(entry["mass_kg"], 1e-9, 1e6, "mass_kg")
        vector(entry["center_m"], 3, -1e6, 1e6, "center_m")
        prov = entry["provenance"]
        fields(prov, ("kind", "source", "scope"), label="provenance")
        require(prov["kind"] in ("measured", "documented", "derived", "assumed", "synthetic"), "invalid provenance kind")
        for key in ("source", "scope"):
            require(isinstance(prov[key], str) and 0 < len(prov[key].strip()) <= 4096, "provenance text must be nonempty and bounded")
        has_i, has_q = "principal_inertia_kg_m2" in entry, "principal_frame_xyzw" in entry
        require(has_i == has_q, "principal moments and orientation must be supplied together")
        if has_i:
            moments = entry["principal_inertia_kg_m2"]
            vector(moments, 3, 0, 1e12, "principal_inertia_kg_m2")
            largest = max(moments)
            require(largest <= math.fsum(moments) - largest + 1e-10 * max(1.0, largest), "principal moments violate the physical triangle inequality")
            q = entry["principal_frame_xyzw"]
            vector(q, 4, -1, 1, "principal_frame_xyzw")
            require(abs(math.fsum(v*v for v in q) - 1) <= 1e-6, "principal-frame quaternion must be unit length")
    if "total_mass_range_kg" in data:
        vector(data["total_mass_range_kg"], 2, 1e-9, 4.096e9, "total_mass_range_kg")
        require(data["total_mass_range_kg"][0] <= data["total_mass_range_kg"][1], "mass range must be ordered")


def rotation(q):
    norm = math.sqrt(math.fsum(v*v for v in q))
    x, y, z, w = (v/norm for v in q)
    return [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
            [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
            [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]


def aggregate(data, input_sha256=None):
    validate(data)
    entries = sorted(data["components"], key=lambda e: e["id"])
    mass = math.fsum(e["mass_kg"] for e in entries)
    center = [math.fsum(e["mass_kg"] * e["center_m"][i] for e in entries)/mass for i in range(3)]
    missing = [e["id"] for e in entries if "principal_inertia_kg_m2" not in e]
    inertia = None
    if not missing:
        tensors = []
        for entry in entries:
            r = rotation(entry["principal_frame_xyzw"])
            d = [entry["center_m"][i]-center[i] for i in range(3)]
            square = math.fsum(v*v for v in d)
            tensors.append([[math.fsum(r[i][k]*entry["principal_inertia_kg_m2"][k]*r[j][k] for k in range(3))
                             + entry["mass_kg"]*((square if i == j else 0)-d[i]*d[j])
                             for j in range(3)] for i in range(3)])
        inertia = [[math.fsum(t[i][j] for t in tensors) for j in range(3)] for i in range(3)]
    allowed = data.get("total_mass_range_kg")
    mass_check = "unverified" if allowed is None else ("pass" if allowed[0] <= mass <= allowed[1] else "fail")
    counts = {kind: sum(e["provenance"]["kind"] == kind for e in entries)
              for kind in ("measured", "documented", "derived", "assumed", "synthetic")}
    return {"schema_version": VERSION, "tool": "vehicle_mass_properties", "tool_version": VERSION,
            "project_id": data["project_id"], "operation_id": data["operation_id"], "frame_id": data["frame_id"],
            "coordinate_system": AXES, "input_sha256": input_sha256,
            "run": {"status": "completed"},
            "check": {"status": "fail" if mass_check == "fail" else "pass", "scope": "supplied_mass_arithmetic_and_declared_owner_uniqueness"},
            "stage": {"readiness": "unverified"},
            "mass_kg": mass, "center_m": center, "inertia_tensor_about_center_kg_m2": inertia,
            "inertia_status": "incomplete" if missing else "computed_from_supplied_principal_moments",
            "missing_inertia_components": missing,
            "total_mass_range_check": {"status": mass_check, "supplied_range_kg": allowed},
            "provenance_counts": counts, "component_count": len(entries),
            "components": entries,
            "limitations": [
                "All masses, centers, moments and ownership partitions are supplied; no image, mesh, solver or source truth is verified.",
                "Unique ownership labels cannot detect the same physical mass mislabeled under different names.",
                "The tensor treats components in this supplied pose as one aggregate; articulating or detached bodies require their own solver treatment.",
                "Missing component inertias leave the aggregate tensor null; point-mass offsets are not a substitute for missing intrinsic inertia.",
                "This report is not a crash model, structural validation, suspension setup, engine configuration or simulation-readiness certificate."]}


def load(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "input exceeds 4 MiB")
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def bad(value):
        raise ContractError("nonfinite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad), hashlib.sha256(raw).hexdigest()


def write_new(path, report):
    path = Path(path).absolute()
    require(path.suffix.lower() == ".json", "output must end in .json")
    require(not path.exists() and not path.is_symlink(), "output already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        data, digest = load(args.input)
        report = aggregate(data, digest)
        write_new(args.output, report)
    except Exception as exc:
        print(json.dumps({"status": "blocked", "error": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps({"status": "completed", "check": report["check"]["status"], "mass_kg": report["mass_kg"], "inertia_status": report["inertia_status"], "output": str(Path(args.output).absolute())}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
