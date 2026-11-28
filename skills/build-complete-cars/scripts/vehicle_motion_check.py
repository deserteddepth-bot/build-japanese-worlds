#!/usr/bin/env python3
"""Check explicitly supplied sampled hardpoint poses; no kinematics or scene edits.

See references/motion-constraints.md for scope, schema and evidence limits.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

VERSION = "1.0"
COORDINATE_SYSTEM = "right_handed_x_forward_y_left_z_up_m"
MAX_BYTES = 16 * 1024 * 1024
MAX_POSES = 256
MAX_CONSTRAINTS = 4096
MAX_RESULTS = 200000
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,95}\Z")
LIMITATIONS = [
    "Only declared distances and frame-relative anchor positions in supplied sampled poses are checked.",
    "A pass does not solve or validate complete suspension kinematics, rigid-body orientation, collision, swept clearance, engine internals, deformation, dynamics or target-engine behavior.",
    "Input hashes identify the supplied reports, not the current live scene or the correctness of their declared frame, scale or observations.",
    "Unlisted constraints and unsampled intervals remain outside this check; stage readiness is always unverified.",
]


class MotionError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise MotionError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def _nonfinite(value):
    raise MotionError("non-finite JSON number: " + value)


def read_json(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "input exceeds 16 MiB: " + str(path))
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_nonfinite)
    return value, hashlib.sha256(raw).hexdigest()


def _id(value, where):
    require(isinstance(value, str) and ID_RE.fullmatch(value), where + " must be a stable ASCII identifier, at most 96 characters")


def _text(value, where):
    require(isinstance(value, str) and 0 < len(value) <= 4096 and value.strip() == value
            and not any(ord(c) < 32 or ord(c) == 127 for c in value), where + " must be bounded, nonempty text without controls or padding")


def _number(value, where, minimum, maximum):
    require(type(value) in (int, float), where + " must be numeric, not boolean")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    require(finite and minimum <= value <= maximum, where + " is non-finite or outside its supported range")


def _position(value, where):
    require(isinstance(value, list) and len(value) == 3, where + " must contain exactly three coordinates")
    for coordinate in value:
        _number(coordinate, where, -1e6, 1e6)


def _keys(obj, required, optional, where):
    require(isinstance(obj, dict), where + " must be an object")
    require(set(required) <= set(obj) <= set(required) | set(optional), where + " has missing or unknown fields")


def validate_contract(contract):
    required = {"schema_version", "operation_id", "frame_id", "coordinate_system", "baseline_pose_id", "required_pose_ids", "constraints", "scope"}
    _keys(contract, required, set(), "contract")
    require(contract["schema_version"] == "1.0", "unsupported contract schema_version")
    require(contract["coordinate_system"] == COORDINATE_SYSTEM, "unsupported coordinate_system")
    for key in ("operation_id", "frame_id", "baseline_pose_id"):
        _id(contract[key], key)
    _text(contract["scope"], "scope")
    poses = contract["required_pose_ids"]
    require(isinstance(poses, list) and 1 <= len(poses) <= MAX_POSES, "required_pose_ids must contain 1..256 identifiers")
    pose_ids = set()
    for pose_id in poses:
        _id(pose_id, "required_pose_ids item")
        require(pose_id.casefold() not in pose_ids, "duplicate case-insensitive required pose ID")
        pose_ids.add(pose_id.casefold())
    require(contract["baseline_pose_id"] in poses, "baseline_pose_id must occur exactly in required_pose_ids")
    constraints = contract["constraints"]
    require(isinstance(constraints, list) and 1 <= len(constraints) <= MAX_CONSTRAINTS, "constraints must contain 1..4096 items")
    require(len(constraints) * len(poses) <= MAX_RESULTS, "constraint/sample budget exceeds 200000 results")
    constraint_ids = set()
    anchor_spellings = {}
    for item in constraints:
        require(isinstance(item, dict), "constraint must be an object")
        kind = item.get("kind")
        common = {"id", "kind", "tolerance_m", "basis"}
        if kind == "rigid_link":
            specific = {"anchor_a", "anchor_b"}
        elif kind == "telescoping_link":
            specific = {"anchor_a", "anchor_b", "min_length_m", "max_length_m"}
        elif kind == "fixed_anchor":
            specific = {"anchor"}
        else:
            raise MotionError("unsupported constraint kind")
        _keys(item, common | specific, set(), "constraint")
        _id(item["id"], "constraint.id")
        require(item["id"].casefold() not in constraint_ids, "duplicate case-insensitive constraint ID")
        constraint_ids.add(item["id"].casefold())
        _number(item["tolerance_m"], "tolerance_m", 0, 10)
        _text(item["basis"], "constraint.basis")
        anchor_keys = ("anchor",) if kind == "fixed_anchor" else ("anchor_a", "anchor_b")
        for key in anchor_keys:
            value = item[key]
            _id(value, "constraint." + key)
            old = anchor_spellings.setdefault(value.casefold(), value)
            require(old == value, "ambiguous case-only spelling of anchor ID")
        if kind != "fixed_anchor":
            require(item["anchor_a"] != item["anchor_b"], "a link must reference two distinct anchor IDs")
        if kind == "telescoping_link":
            _number(item["min_length_m"], "min_length_m", 0, 10000)
            _number(item["max_length_m"], "max_length_m", 0, 10000)
            require(item["max_length_m"] > 0 and item["min_length_m"] <= item["max_length_m"], "invalid telescoping length interval")


def validate_pose(pose):
    require(isinstance(pose, dict), "pose report must be an object")
    require(pose.get("schema_version") == "1.0", "unsupported pose schema_version")
    for key in ("pose_id", "frame_id"):
        _id(pose.get(key), "pose." + key)
    require(pose.get("coordinate_system") == COORDINATE_SYSTEM, "unsupported pose coordinate_system")
    anchors = pose.get("anchors")
    require(isinstance(anchors, dict) and len(anchors) <= 100000, "pose anchors must be an object with at most 100000 entries")
    seen = set()
    for anchor_id, anchor in anchors.items():
        _id(anchor_id, "anchor ID")
        require(anchor_id.casefold() not in seen, "duplicate case-insensitive pose anchor ID")
        seen.add(anchor_id.casefold())
        require(isinstance(anchor, dict) and isinstance(anchor.get("status"), str), "anchor requires a status")
        if anchor["status"] == "observed":
            _position(anchor.get("position_m"), "anchor.position_m")
        # Unknown or unsupported statuses never contribute a position to a check.
        # Additional audit metadata is deliberately not interpreted as authority.
    try:
        canonical(pose)
    except (ValueError, TypeError, OverflowError) as exc:
        raise MotionError("pose metadata must be finite JSON data") from exc


def _anchor(pose, anchor_id):
    if pose is None:
        return None, "required pose report is missing"
    value = pose["anchors"].get(anchor_id)
    if value is None:
        return None, "anchor is missing: " + anchor_id
    if value.get("status") != "observed":
        return None, "anchor is not observed: " + anchor_id
    return value["position_m"], None


def check_motion(contract, poses, provenance=None):
    """Check immutable data; report a narrowly scoped pass/fail/unverified result."""
    validate_contract(contract)
    require(isinstance(poses, list) and len(poses) <= MAX_POSES, "at most 256 pose reports are supported")
    by_id, folded = {}, set()
    for pose in poses:
        validate_pose(pose)
        require(pose["frame_id"] == contract["frame_id"], "pose frame_id differs from contract")
        require(pose["pose_id"].casefold() not in folded, "duplicate case-insensitive supplied pose ID")
        folded.add(pose["pose_id"].casefold())
        by_id[pose["pose_id"]] = pose
    for required_pose in contract["required_pose_ids"]:
        require(required_pose.casefold() not in folded or required_pose in by_id, "case-only supplied/required pose ID mismatch")
    baseline = by_id.get(contract["baseline_pose_id"])
    results = []
    for pose_id in contract["required_pose_ids"]:
        pose = by_id.get(pose_id)
        for item in contract["constraints"]:
            kind = item["kind"]
            keys = ("anchor",) if kind == "fixed_anchor" else ("anchor_a", "anchor_b")
            observed, reasons = [], []
            for key in keys:
                point, reason = _anchor(pose, item[key])
                if reason:
                    reasons.append(reason)
                observed.append(point)
            reference = []
            if kind in ("rigid_link", "fixed_anchor"):
                for key in keys:
                    point, reason = _anchor(baseline, item[key])
                    if reason:
                        reasons.append("baseline: " + reason)
                    reference.append(point)
            result = {"pose_id": pose_id, "constraint_id": item["id"], "kind": kind,
                      "anchor_ids": [item[key] for key in keys], "tolerance_m": item["tolerance_m"], "basis": item["basis"]}
            if reasons:
                result.update({"status": "unverified", "reasons": sorted(set(reasons))})
            else:
                tolerance = item["tolerance_m"]
                if kind == "rigid_link":
                    expected = math.dist(*reference)
                    measured = math.dist(*observed)
                    residual = abs(measured - expected)
                    result.update({"reference_length_m": expected, "observed_length_m": measured, "residual_m": residual})
                    if expected <= 1e-12:
                        result.update({"status": "unverified", "reasons": ["baseline link length is degenerate"]})
                    else:
                        result["status"] = "pass" if residual <= tolerance else "fail"
                elif kind == "fixed_anchor":
                    residual = math.dist(observed[0], reference[0])
                    result.update({"reference_position_m": reference[0], "observed_position_m": observed[0],
                                   "residual_m": residual, "status": "pass" if residual <= tolerance else "fail"})
                else:
                    measured = math.dist(*observed)
                    below = max(item["min_length_m"] - measured, 0.0)
                    above = max(measured - item["max_length_m"], 0.0)
                    residual = max(below, above)
                    result.update({"allowed_length_m": [item["min_length_m"], item["max_length_m"]],
                                   "observed_length_m": measured, "residual_m": residual,
                                   "status": "pass" if residual <= tolerance else "fail"})
            results.append(result)
    counts = {status: sum(item["status"] == status for item in results) for status in ("pass", "fail", "unverified")}
    status = "fail" if counts["fail"] else "unverified" if counts["unverified"] else "pass"
    if provenance is None:
        provenance = {"mode": "in_memory_canonical_json", "contract_sha256": digest(contract),
                      "poses": [{"pose_id": pose["pose_id"], "sha256": digest(pose)} for pose in poses]}
    return {"schema_version": "1.0", "tool": "vehicle_motion_check", "tool_version": VERSION,
            "operation_id": contract["operation_id"], "frame_id": contract["frame_id"], "coordinate_system": COORDINATE_SYSTEM,
            "created_utc": datetime.now(timezone.utc).isoformat(), "baseline_pose_id": contract["baseline_pose_id"],
            "required_pose_ids": list(contract["required_pose_ids"]),
            "supplied_pose_ids": sorted(by_id), "unused_pose_ids": sorted(set(by_id) - set(contract["required_pose_ids"])),
            "run": {"status": "completed"}, "check": {"status": status, "scope": "declared_sampled_hardpoint_constraints", "counts": counts},
            "stage": {"readiness": "unverified"}, "authored_scope": contract["scope"],
            "provenance": provenance, "constraints": contract["constraints"], "results": results, "limitations": LIMITATIONS}


def write_new_json(path, data):
    """Publish a complete new file without replacing even a dangling symlink."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    descriptor, temporary = tempfile.mkstemp(prefix=".vehicle-motion-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, target)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", required=True)
    parser.add_argument("--pose", action="append", default=[], help="Pose report; repeat once per supplied sample")
    parser.add_argument("--output", required=True, help="New report file; existing paths are refused")
    args = parser.parse_args(argv)
    try:
        require(len(args.pose) <= MAX_POSES, "at most 256 pose files are supported")
        target = Path(args.output)
        require(not target.exists() and not target.is_symlink(), "output path already exists")
        contract, contract_hash = read_json(args.contract)
        poses, sources = [], []
        for path in args.pose:
            pose, sha256 = read_json(path)
            poses.append(pose)
            sources.append({"pose_id": pose.get("pose_id") if isinstance(pose, dict) else None, "path": str(Path(path).resolve()), "sha256": sha256})
        report = check_motion(contract, poses, {"mode": "cli_file_bytes", "contract_path": str(Path(args.contract).resolve()),
                                              "contract_sha256": contract_hash, "poses": sources})
        write_new_json(target, report)
        status = report["check"]["status"]
        print(canonical({"run": "completed", "check": status, "counts": report["check"]["counts"], "output": str(target.resolve()), "stage_readiness": "unverified"}))
        return {"pass": 0, "fail": 1, "unverified": 3}[status]
    except (MotionError, OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        print(canonical({"run": "blocked", "check": "unverified", "error": {"type": type(exc).__name__, "message": str(exc)}}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
