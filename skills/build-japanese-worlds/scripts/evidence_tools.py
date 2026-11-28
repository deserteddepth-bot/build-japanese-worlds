#!/usr/bin/env python3
"""Measure reference agreement and validate scoped evidence. No realism score."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import sys
import tempfile
import uuid

VERSION = "2.0"
SCOPE_KEYS = ("scene_revision", "contract_version", "dependency_digest")
CHECK_STATUSES = {"pass", "fail", "unverified", "blocked", "not_applicable"}


class InputError(ValueError):
    pass


def load_json(path):
    def invalid_constant(value):
        raise InputError(f"Non-finite JSON constant: {value}")
    with Path(path).open(encoding="utf-8") as stream:
        value = json.load(stream, parse_constant=invalid_constant)
    if not isinstance(value, dict):
        raise InputError(f"Expected a JSON object: {path}")
    return value


def number(value, label, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{label} must be a number")
    value = float(value)
    if not math.isfinite(value):
        raise InputError(f"{label} must be finite")
    if minimum is not None and value < minimum:
        raise InputError(f"{label} must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise InputError(f"{label} must be <= {maximum}")
    return value


def digest(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def artifact(path, role):
    path = Path(path).resolve()
    return {"path": str(path), "sha256": digest(path), "role": role}


def write_atomic(path, value):
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False,
            prefix=f".{path.name}.", suffix=".tmp"
        ) as stream:
            temporary = stream.name
            json.dump(value, stream, ensure_ascii=False, indent=2,
                      sort_keys=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


def context(path):
    if path is None:
        return {key: None for key in SCOPE_KEYS}
    data = load_json(path)
    data = data.get("scope", data)
    if not isinstance(data, dict):
        raise InputError("context.scope must be an object")
    return {key: data.get(key) for key in SCOPE_KEYS}


def envelope(args, method):
    return {
        "schema_version": VERSION,
        "run": {
            "id": str(uuid.uuid4()), "status": "completed",
            "tool": "evidence_tools", "tool_version": VERSION,
        },
        "scope": context(getattr(args, "context", None)),
        "check": {
            "id": getattr(args, "check_id", None) or args.command,
            "status": "unverified",
            "method": {"id": method, "version": VERSION},
            "measurements": {}, "tolerance": {},
            "reason": "",
        },
        "inputs": [], "evidence": [],
        "limitations": [
            "Measures only the declared check; does not certify realism, "
            "3D clearance, material correctness, or engine readiness.",
            "Input annotations, segmentation, and scope metadata require "
            "independent verification.",
        ],
    }


def point_set(data, label):
    if data.get("coordinate_space") != "normalized":
        raise InputError(f"{label}.coordinate_space must be normalized")
    size = data.get("image_size")
    if (not isinstance(size, list) or len(size) != 2
            or any(isinstance(v, bool) or not isinstance(v, int) or v < 1
                   for v in size)):
        raise InputError(f"{label}.image_size must be [width, height] in pixels")
    if not isinstance(data.get("frame_id"), str) or not data["frame_id"]:
        raise InputError(f"{label}.frame_id must identify the approved crop/frame")
    if not isinstance(data.get("points"), list):
        raise InputError(f"{label}.points must be an array")
    points = {}
    for item in data["points"]:
        if not isinstance(item, dict):
            raise InputError(f"{label}: invalid point")
        identifier = item.get("id")
        if not isinstance(identifier, str) or not identifier:
            raise InputError(f"{label}: point requires a nonempty id")
        if identifier in points:
            raise InputError(f"{label}: duplicate point id {identifier}")
        xy = item.get("xy")
        if not isinstance(xy, list) or len(xy) != 2:
            raise InputError(f"{label}.{identifier}.xy must contain x,y")
        xy = [number(v, f"{label}.{identifier}.xy", 0, 1) for v in xy]
        visibility = item.get("visibility", "visible")
        if visibility not in {"visible", "occluded", "uncertain"}:
            raise InputError(f"{label}.{identifier}: invalid visibility")
        weight = number(item.get("weight", 1), f"{label}.{identifier}.weight", 0)
        if weight == 0:
            raise InputError("Point weights must be positive; use visibility to exclude")
        points[identifier] = {"xy": xy, "visibility": visibility, "weight": weight}
    return points


def landmarks(args):
    reference, candidate = load_json(args.reference), load_json(args.candidate)
    ref_points = point_set(reference, "reference")
    cand_points = point_set(candidate, "candidate")
    if (reference["image_size"] != candidate["image_size"]
            or reference["frame_id"] != candidate["frame_id"]):
        raise InputError("Image dimensions and approved frame_id must match")
    report = envelope(args, "normalized_landmark_error")
    report["inputs"] = [artifact(args.reference, "reference_landmarks"),
                        artifact(args.candidate, "candidate_landmarks")]
    if args.context:
        report["inputs"].append(artifact(args.context, "scope_context"))
    wanted = {key: p for key, p in ref_points.items() if p["visibility"] == "visible"}
    missing = [key for key in wanted
               if key not in cand_points or cand_points[key]["visibility"] != "visible"]
    rows = []
    width, height = reference["image_size"]
    for key, source in wanted.items():
        if key in missing:
            continue
        other = cand_points[key]
        dx, dy = [other["xy"][i] - source["xy"][i] for i in range(2)]
        rows.append({"id": key, "dx": dx, "dy": dy, "error": math.hypot(dx, dy),
                     "dx_px": dx * width, "dy_px": dy * height,
                     "weight": source["weight"]})
    metrics = {"required_count": len(wanted), "matched_count": len(rows),
               "missing_or_unusable_ids": missing,
               "excluded_reference_count": len(ref_points) - len(wanted),
               "per_point": rows, "rmse": None, "median": None, "maximum": None}
    if rows:
        metrics.update(
            rmse=math.sqrt(sum(r["weight"] * r["error"] ** 2 for r in rows)
                           / sum(r["weight"] for r in rows)),
            median=statistics.median(r["error"] for r in rows),
            maximum=max(r["error"] for r in rows),
        )
    check = report["check"]
    check["measurements"] = metrics
    if args.max_rmse is not None:
        check["tolerance"] = {"max_rmse": number(args.max_rmse, "max_rmse", 0)}
    if missing or not rows:
        check["reason"] = "Incomplete or empty usable landmark evidence"
    elif args.max_rmse is None:
        check["reason"] = "Measured; no predeclared acceptance tolerance supplied"
    else:
        check["status"] = "pass" if metrics["rmse"] <= args.max_rmse else "fail"
        check["reason"] = "Compared weighted normalized error with declared tolerance"
    return report


def masks(args):
    try:
        from PIL import Image, ImageChops
    except ImportError as error:
        raise InputError("Mask comparison requires Pillow; it is not installed") from error

    def read_mask(path):
        with Image.open(path) as image:
            if image.mode not in {"1", "L"}:
                raise InputError("Masks must be explicit 1-bit or grayscale images")
            return image.convert("L").point(lambda v: 255 if v > args.threshold else 0)

    reference, candidate = read_mask(args.reference), read_mask(args.candidate)
    if reference.size != candidate.size:
        raise InputError("Mask dimensions must match; resizing is not implicit")
    valid = Image.new("L", reference.size, 255)
    if args.ignore:
        ignore = read_mask(args.ignore)
        if ignore.size != reference.size:
            raise InputError("Ignore-mask dimensions must match")
        valid = ImageChops.invert(ignore)
    reference = ImageChops.multiply(reference, valid)
    candidate = ImageChops.multiply(candidate, valid)
    intersection = ImageChops.multiply(reference, candidate)
    union = ImageChops.lighter(reference, candidate)
    count = lambda image: image.histogram()[255]
    valid_count, union_count = count(valid), count(union)
    iou = count(intersection) / union_count if union_count and valid_count else None
    report = envelope(args, "binary_silhouette_iou")
    report["inputs"] = [artifact(args.reference, "reference_mask"),
                        artifact(args.candidate, "candidate_mask")]
    if args.ignore:
        report["inputs"].append(artifact(args.ignore, "approved_ignore_mask"))
    if args.context:
        report["inputs"].append(artifact(args.context, "scope_context"))
    check = report["check"]
    check["measurements"] = {
        "image_size": list(reference.size), "threshold": args.threshold,
        "valid_pixels": valid_count, "reference_area_px": count(reference),
        "candidate_area_px": count(candidate), "intersection_px": count(intersection),
        "union_px": union_count, "iou": iou,
        "reference_bbox_px": reference.getbbox(),
        "candidate_bbox_px": candidate.getbbox(),
    }
    if args.min_iou is not None:
        check["tolerance"] = {"min_iou": number(args.min_iou, "min_iou", 0, 1)}
    if iou is None:
        check["reason"] = "Empty foreground union or no valid comparison pixels"
    elif args.min_iou is None:
        check["reason"] = "Measured; no predeclared acceptance tolerance supplied"
    else:
        check["status"] = "pass" if iou >= args.min_iou else "fail"
        check["reason"] = "Compared binary silhouette IoU with declared tolerance"
    report["limitations"].append(
        "Ignores internal architecture, depth, appearance, and all excluded pixels; "
        "the ignore mask must be approved before candidate selection."
    )
    return report


def validate_artifacts(items, report_path):
    failures = []
    if not isinstance(items, list):
        return ["Artifact collection must be an array"]
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            failures.append("Malformed artifact entry")
            continue
        path = Path(item["path"])
        if not path.is_absolute():
            path = report_path.parent / path
        expected = item.get("sha256")
        if not isinstance(expected, str) or len(expected) != 64:
            failures.append(f"Missing or malformed artifact hash: {path}")
            continue
        try:
            if digest(path) != expected:
                failures.append(f"Changed artifact: {path}")
        except OSError:
            failures.append(f"Missing or unreadable artifact: {path}")
    return failures


def gate(args):
    contract = load_json(args.contract)
    scope = contract.get("scope")
    if contract.get("schema_version") != VERSION or not isinstance(scope, dict):
        raise InputError("Gate contract requires schema_version 2.0 and scope")
    if any(not isinstance(scope.get(key), str) or not scope[key] for key in SCOPE_KEYS):
        raise InputError("Gate scope requires nonempty revision, contract version, dependency digest")
    if not isinstance(contract.get("stage_id"), str) or not contract["stage_id"]:
        raise InputError("Gate contract requires stage_id")
    required = contract.get("required_checks")
    if not isinstance(required, list) or not required:
        raise InputError("Gate contract must list its required checks")
    required_ids = set()
    for requirement in required:
        if (not isinstance(requirement, dict)
                or not isinstance(requirement.get("id"), str)
                or not requirement["id"]
                or not isinstance(requirement.get("method_id"), str)
                or not requirement["method_id"]
                or not isinstance(requirement.get("tolerance"), dict)):
            raise InputError("Each required check needs id, method_id, and a tolerance/rubric object")
        if requirement["id"] in required_ids:
            raise InputError("Duplicate required check id")
        required_ids.add(requirement["id"])
        if "allow_not_applicable" in requirement and not isinstance(requirement["allow_not_applicable"], bool):
            raise InputError("allow_not_applicable must be boolean")
    dependency_errors = []
    dependency_check = {"status": "not_requested", "coverage": "Direct retained artifact hashes only"}
    dependency_path = None
    if "dependency_snapshot" in contract:
        value = contract["dependency_snapshot"]
        if not isinstance(value, str) or not value:
            raise InputError("dependency_snapshot must name a snapshot JSON file")
        dependency_path = Path(value)
        if not dependency_path.is_absolute():
            dependency_path = Path(args.contract).resolve().parent / dependency_path
        try:
            from dependency_graph import verify_snapshot
            dependency_errors, current = verify_snapshot(dependency_path, scope["dependency_digest"])
            dependency_check = {
                "status": "stale_or_blocked" if dependency_errors else "current",
                "snapshot_path": str(dependency_path.resolve()),
                "current_digest": current["dependency_digest"],
                "targets": current["targets"], "reasons": dependency_errors,
                "coverage": "Recomputed declared DAG; no automatic Blender dependency discovery"}
        except (OSError, ValueError) as exc:
            dependency_errors = [f"Dependency snapshot could not be verified: {exc}"]
            dependency_check = {"status": "unverified", "reasons": dependency_errors}
    grouped = {}
    for report_path in args.reports:
        data = load_json(report_path)
        for key in ("check", "scope", "run"):
            if not isinstance(data.get(key), dict):
                raise InputError(f"Report requires an object in {key}: {report_path}")
        if not isinstance(data["check"].get("method"), dict):
            raise InputError(f"Report requires a method object: {report_path}")
        identifier = data.get("check", {}).get("id")
        if not isinstance(identifier, str) or not identifier:
            raise InputError(f"Report has no check id: {report_path}")
        grouped.setdefault(identifier, []).append((Path(report_path).resolve(), data))
    rows = []
    for requirement in required:
        identifier = requirement["id"]
        matches = grouped.get(identifier, [])
        errors = list(dependency_errors)
        if len(matches) != 1:
            rows.append({"id": identifier, "status": "unverified",
                         "accepted": False,
                         "reasons": ["Required report missing or duplicate report id"]})
            continue
        path, data = matches[0]
        check = data.get("check", {})
        status = check.get("status")
        if data.get("schema_version") != VERSION:
            errors.append("Unsupported report schema")
        if status not in CHECK_STATUSES:
            errors.append("Invalid check status")
        if any(data.get("scope", {}).get(key) != scope[key] for key in SCOPE_KEYS):
            errors.append("Stale or different scope")
        method = check.get("method", {})
        if method.get("id") != requirement["method_id"] or not method.get("version"):
            errors.append("Missing or different measurement method")
        if check.get("tolerance") != requirement["tolerance"]:
            errors.append("Tolerance/rubric differs from the gate contract")
        if not isinstance(check.get("reason"), str) or not check["reason"]:
            errors.append("Missing decision reason")
        if any(not isinstance(data["run"].get(key), str) or not data["run"][key]
               for key in ("id", "tool", "tool_version")):
            errors.append("Missing execution provenance")
        if status == "not_applicable":
            if not requirement.get("allow_not_applicable", False):
                errors.append("Not-applicable exemption is not allowed")
        else:
            if data.get("run", {}).get("status") != "completed":
                errors.append("Check did not execute successfully")
            if status != "pass":
                errors.append("Check has not passed")
            inputs, evidence = data.get("inputs", []), data.get("evidence", [])
            if not isinstance(inputs, list) or not isinstance(evidence, list):
                errors.append("Malformed artifact collections")
            else:
                if not inputs and not evidence:
                    errors.append("No retained input or evidence artifacts")
                errors.extend(validate_artifacts(inputs + evidence, path))
        rows.append({"id": identifier, "status": status,
                     "accepted": not errors, "reasons": errors,
                     "report_path": str(path)})
    ready = all(row["accepted"] for row in rows)
    return {
        "schema_version": VERSION,
        "run": {"id": str(uuid.uuid4()), "status": "completed",
                "tool": "evidence_tools", "tool_version": VERSION},
        "scope": scope,
        "dependency_check": dependency_check,
        "stage": {"id": contract["stage_id"],
                  "readiness": "ready" if ready else "not_ready",
                  "checks": rows,
                  "reason": "All declared requirements accepted" if ready
                            else "One or more declared requirements are not established"},
        "inputs": [artifact(args.contract, "gate_contract")]
                  + [artifact(p, "check_report") for p in args.reports]
                  + ([artifact(dependency_path, "dependency_snapshot")]
                     if dependency_path and dependency_path.is_file() else []),
        "limitations": [
            "Validates declared evidence consistency and retained hashes, not the truth "
            "of annotations, subjective judgments, or completeness of the declared requirements.",
            "Readiness applies only to this stage and the listed scope; it is not whole-scene certification.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("landmarks", "masks"):
        sub = subs.add_parser(name)
        sub.add_argument("--reference", required=True)
        sub.add_argument("--candidate", required=True)
        sub.add_argument("--context")
        sub.add_argument("--check-id")
        sub.add_argument("--output", required=True)
        if name == "landmarks":
            sub.add_argument("--max-rmse", type=float)
        else:
            sub.add_argument("--min-iou", type=float)
            sub.add_argument("--threshold", type=int, choices=range(0, 255), default=127)
            sub.add_argument("--ignore")
    sub = subs.add_parser("gate")
    sub.add_argument("--contract", required=True)
    sub.add_argument("--reports", nargs="+", required=True)
    sub.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    unsafe_output = False
    try:
        sources = [getattr(args, key, None)
                   for key in ("reference", "candidate", "context", "ignore", "contract")]
        sources.extend(getattr(args, "reports", []))
        sources.append(__file__)
        output = Path(args.output).resolve()
        if args.command == "gate":
            contract = load_json(args.contract)
            dependency_value = contract.get("dependency_snapshot")
            if isinstance(dependency_value, str) and dependency_value:
                dependency_path = Path(dependency_value)
                if not dependency_path.is_absolute():
                    dependency_path = Path(args.contract).resolve().parent / dependency_path
                sources.append(dependency_path)
                # Protect indirect source paths too. Missing/malformed snapshots are handled
                # as not-ready by gate(), without turning them into an overwrite target.
                if dependency_path.is_file():
                    try:
                        snapshot = load_json(dependency_path)
                        graph_path = snapshot.get("graph_path")
                        if isinstance(graph_path, str) and graph_path:
                            sources.append(graph_path)
                            from dependency_graph import load_graph
                            definition, _, nodes, _, _ = load_graph(graph_path)
                            for node in nodes.values():
                                if node["kind"] in {"file", "json"}:
                                    source = Path(node["path"])
                                    sources.append(source if source.is_absolute() else definition.parent / source)
                    except (OSError, ValueError, AttributeError):
                        pass
        if any(source and Path(source).resolve() == output for source in sources):
            unsafe_output = True
            raise InputError("Output must not overwrite an input or the helper script")
        result = {"landmarks": landmarks, "masks": masks, "gate": gate}[args.command](args)
        write_atomic(args.output, result)
        status = result.get("check", {}).get("status")
        ready = result.get("stage", {}).get("readiness")
        print(json.dumps({"output": str(Path(args.output).resolve()),
                          "run_status": result["run"]["status"],
                          "check_status": status, "stage_readiness": ready}))
        if ready == "not_ready" or status == "fail":
            return 2
        if status in {"unverified", "blocked"}:
            return 3
        return 0
    except Exception as error:
        result = {
            "schema_version": VERSION,
            "run": {"id": str(uuid.uuid4()), "status": "failed",
                    "tool": "evidence_tools", "tool_version": VERSION},
            "error": {"type": type(error).__name__, "message": str(error)},
        }
        try:
            if not unsafe_output:
                write_atomic(args.output, result)
        except OSError:
            pass
        print(json.dumps(result), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
