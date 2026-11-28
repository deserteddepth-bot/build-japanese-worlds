#!/usr/bin/env python3
"""Check a bounded vehicle evidence ledger, not the truth of its observations.

Standard-library only. File freshness and numeric artifact criteria are checked;
producer identity, visual quality, completeness of undeclared dependencies and
real automotive/solver validity are not authenticated by this tool.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import uuid

VERSION = "1.0"
MAX_JSON_BYTES = 8 * 1024 * 1024
MAX_FILE_BYTES = 4 * 1024 ** 3
MAX_TOTAL_BYTES = 16 * 1024 ** 3
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,127}\Z")
SHA = re.compile(r"[a-f0-9]{64}\Z")
PROFILES = ("visual_complete", "articulated", "game_rigid", "game_soft_body")
KINDS = ("blender_observation", "engine_observation", "visual_review", "authored_review", "calculation")
STATUSES = ("pass", "fail", "unknown", "unsupported", "blocked")

# These are minimum evidence categories, not an exhaustive vehicle specification.
BASE = [
    (0, "baseline", ("blender_observation",), ("observation_report",)),
    (1, "reference_identity", ("authored_review",), ("reference_ledger",)),
    (1, "reference_alignment", ("visual_review",), ("comparison_images",)),
    (2, "package_measurements", ("blender_observation",), ("measurement_report",)),
    (2, "package_review", ("visual_review",), ("package_images",)),
    (3, "primary_surface_review", ("visual_review",), ("reflection_images", "comparison_images")),
    (4, "assembly_review", ("visual_review",), ("assembly_images", "subsystem_ledger")),
    (4, "powertrain_model_review", ("visual_review",), ("powertrain_images", "powertrain_ledger")),
    (5, "material_review", ("visual_review",), ("neutral_images", "intended_images", "material_manifest")),
    (8, "reopen_preservation", ("blender_observation",), ("reopen_report",)),
]
ARTICULATED = [
    (6, "articulation_sweep", ("blender_observation", "engine_observation"), ("motion_report", "motion_capture")),
]
GAME = [
    (7, "target_import", ("engine_observation",), ("import_report", "engine_capture")),
    (7, "runtime_vehicle", ("engine_observation",), ("runtime_report", "runtime_capture")),
    (7, "mass_properties", ("engine_observation",), ("mass_report", "mass_ownership_ledger")),
    (7, "runtime_performance", ("engine_observation",), ("performance_report",)),
    (8, "engine_persistence", ("engine_observation",), ("persistence_report",)),
]
SOFT = [
    (0, "solver_selection", ("authored_review",), ("solver_contract",)),
    (2, "deformation_design", ("authored_review",), ("deformation_manifest", "mount_manifest")),
    (6, "deformation_binding", ("engine_observation",), ("binding_report", "binding_capture")),
    (7, "damage_response", ("engine_observation",), ("damage_report", "damage_capture")),
    (7, "deformation_stability", ("engine_observation",), ("stability_report", "performance_report")),
]
LIMITS = [
    "A pass establishes declared ledger consistency, current file hashes and supported numeric criteria only.",
    "Producer identities, execution claims, photographs and visual-review judgments are not authenticated.",
    "Only declared files are covered; unsaved GUI state, omitted assets and runtime memory are not observed.",
    "No result certifies a complete reconstruction, collision-free continuous motion, soft-body behavior, engineering safety or target-engine readiness.",
]


class GateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def _constant(value):
    raise GateError("nonfinite JSON value: " + value)


def parse_json(raw):
    require(len(raw) <= MAX_JSON_BYTES, "JSON exceeds 8 MiB")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant)
    def inspect(item, depth=0):
        require(depth <= 32, "JSON nesting exceeds 32 levels")
        if isinstance(item, dict):
            for key, child in item.items():
                require(not any(0xD800 <= ord(c) <= 0xDFFF for c in key), "unsupported Unicode JSON key")
                inspect(child, depth + 1)
        elif isinstance(item, list):
            for child in item:
                inspect(child, depth + 1)
        elif isinstance(item, float):
            require(math.isfinite(item), "nonfinite JSON number")
        elif isinstance(item, str):
            require(not any(0xD800 <= ord(c) <= 0xDFFF for c in item), "unsupported Unicode JSON text")
    inspect(value)
    return value


def load_json(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_JSON_BYTES + 1)
    return parse_json(raw), hashlib.sha256(raw).hexdigest()


def fields(value, required, optional=(), where="object"):
    require(isinstance(value, dict), where + " must be an object")
    require(set(required) <= set(value) <= set(required) | set(optional), where + " has missing or unknown fields")


def text_value(value, where, limit=4096):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip(), where + " must be bounded nonempty text without padding")
    require(not any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in value), where + " contains unsupported control/Unicode characters")


def identity(value, where):
    require(isinstance(value, str) and ID.fullmatch(value), where + " must be a stable ASCII identifier")


def sha_value(value, where):
    require(isinstance(value, str) and SHA.fullmatch(value), where + " must be a lowercase SHA256")


def number(value, where):
    require(type(value) in (int, float), where + " must be a number, not a boolean")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    require(finite and abs(value) <= 1e100, where + " is nonfinite or outside the supported magnitude")


def relative_path(value):
    text_value(value, "relative file path", 1024)
    require("\\" not in value and ":" not in value, "use relative POSIX file paths")
    path = PurePosixPath(value)
    require(not path.is_absolute() and str(path) == value and all(p not in (".", "..", "") for p in path.parts), "path must be normalized and inside the declared project root")
    return path


def file_spec(value, extra=(), where="file"):
    fields(value, ("path", "sha256", *extra), where=where)
    relative_path(value["path"])
    sha_value(value["sha256"], where + ".sha256")


def unique_ids(values, where):
    require(isinstance(values, list) and len(values) <= 128, where + " must be a bounded list")
    seen = set()
    for value in values:
        identity(value, where)
        require(value.casefold() not in seen, where + " contains a duplicate identifier")
        seen.add(value.casefold())


def required_checks(profile, through):
    require(profile in PROFILES, "unsupported deliverable profile")
    require(isinstance(through, str) and re.fullmatch(r"V[0-8]", through), "through must be V0 through V8")
    rows = list(BASE)
    if profile != "visual_complete":
        rows += ARTICULATED
    if profile in ("game_rigid", "game_soft_body"):
        rows += GAME
    if profile == "game_soft_body":
        rows += SOFT
    return {name: {"stage": "V" + str(stage), "record_kinds": list(kinds), "artifact_roles": list(roles)}
            for stage, name, kinds, roles in rows if stage <= int(through[1])}


def validate_criterion(criterion, rule):
    require(isinstance(criterion, dict), "criterion must be an object")
    mode = criterion.get("mode")
    if mode == "review":
        fields(criterion, ("mode", "acceptance"), where="review criterion")
    elif mode == "numeric_range":
        fields(criterion, ("mode", "acceptance", "artifact_role", "pointer", "unit", "min", "max"), where="numeric criterion")
        require(rule["record_kind"] in ("blender_observation", "engine_observation", "calculation"), "numeric criteria require an observation/calculation record")
        require(criterion["artifact_role"] in rule["artifact_roles"], "numeric criterion must use a required artifact role")
        text_value(criterion["pointer"], "JSON pointer", 1024)
        require(criterion["pointer"].startswith("/"), "numeric JSON pointer must identify a non-root value")
        require(not re.search(r"~(?![01])", criterion["pointer"]), "unsupported JSON pointer escape")
        text_value(criterion["unit"], "metric unit", 64)
        number(criterion["min"], "criterion minimum")
        number(criterion["max"], "criterion maximum")
        require(criterion["min"] <= criterion["max"], "criterion range is reversed")
    else:
        raise GateError("unsupported criterion mode")
    text_value(criterion["acceptance"], "acceptance condition")


def validate_gate_contract(doc):
    fields(doc, ("schema_version", "project_id", "vehicle_id", "profile", "through", "scene_revision", "contract_revision", "scene", "vehicle_contract", "dependencies", "checks", "evidence"), where="gate contract")
    require(doc["schema_version"] == VERSION, "unsupported gate schema")
    for key in ("project_id", "vehicle_id", "scene_revision", "contract_revision"):
        identity(doc[key], key)
    minimum = required_checks(doc["profile"], doc["through"])
    file_spec(doc["scene"], where="scene")
    file_spec(doc["vehicle_contract"], where="vehicle contract")
    require(doc["scene"]["path"] != doc["vehicle_contract"]["path"], "scene and vehicle contract must be distinct files")
    require(isinstance(doc["dependencies"], list) and len(doc["dependencies"]) <= 128, "dependencies must be a bounded list")
    deps, paths = set(), {doc["scene"]["path"].casefold(), doc["vehicle_contract"]["path"].casefold()}
    for entry in doc["dependencies"]:
        file_spec(entry, ("id",), "dependency")
        identity(entry["id"], "dependency id")
        require(entry["id"].casefold() not in {x.casefold() for x in deps}, "duplicate dependency ID")
        require(entry["path"].casefold() not in paths, "duplicate source/dependency path")
        deps.add(entry["id"])
        paths.add(entry["path"].casefold())
    require(isinstance(doc["checks"], list) and 0 < len(doc["checks"]) <= 128, "checks must be a nonempty bounded list")
    checks = {}
    for rule in doc["checks"]:
        fields(rule, ("id", "record_kind", "scope", "criterion", "dependency_ids", "artifact_roles"), where="check rule")
        identity(rule["id"], "check id")
        require(rule["id"].casefold() not in {x.casefold() for x in checks}, "duplicate check ID")
        require(rule["record_kind"] in KINDS, "unsupported record_kind")
        text_value(rule["scope"], "check scope")
        unique_ids(rule["dependency_ids"], "dependency_ids")
        unique_ids(rule["artifact_roles"], "artifact_roles")
        require(rule["artifact_roles"], "each check needs retained artifacts")
        require(set(rule["dependency_ids"]) <= deps, "check names an undeclared dependency")
        if rule["id"] in minimum:
            definition = minimum[rule["id"]]
            require(rule["record_kind"] in definition["record_kinds"], "required check has wrong evidence kind: " + rule["id"])
            require(set(definition["artifact_roles"]) <= set(rule["artifact_roles"]), "required artifact role removed: " + rule["id"])
        else:
            require(rule["id"].startswith("extra."), "unknown check ID; additional criteria must use extra. prefix")
        validate_criterion(rule["criterion"], rule)
        checks[rule["id"]] = rule
    require(set(minimum) <= set(checks), "missing mandatory check rules: " + ", ".join(sorted(set(minimum)-set(checks))))
    require(isinstance(doc["evidence"], list) and len(doc["evidence"]) <= 128, "evidence must be a bounded list")
    seen, evidence_paths = set(), set()
    for entry in doc["evidence"]:
        file_spec(entry, ("check_id",), "evidence reference")
        identity(entry["check_id"], "evidence check_id")
        require(entry["check_id"] in checks and entry["check_id"] not in seen, "duplicate or unknown evidence check ID")
        require(entry["path"].casefold() not in paths | evidence_paths, "evidence path overlaps a source or another record")
        seen.add(entry["check_id"])
        evidence_paths.add(entry["path"].casefold())
    return checks


class FileReader:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        require(self.root.is_dir(), "project root must be a directory")
        self.cache = {}
        self.total_bytes = 0

    def path(self, relative):
        parts = relative_path(relative).parts
        current = self.root
        for part in parts:
            current = current / part
            require(not current.is_symlink(), "symlink paths are unsupported: " + relative)
        resolved = current.resolve(strict=True)
        require(resolved.is_relative_to(self.root) and resolved.is_file(), "not a regular file inside project root: " + relative)
        return resolved

    @staticmethod
    def stamp(path):
        stat = path.stat()
        return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns)

    def check(self, spec, want_json=False):
        relative = spec["path"]
        path = self.path(relative)
        if relative not in self.cache:
            before = self.stamp(path)
            require(before[2] <= MAX_FILE_BYTES, "file exceeds 4 GiB: " + relative)
            self.total_bytes += before[2]
            require(self.total_bytes <= MAX_TOTAL_BYTES, "declared file reads exceed 16 GiB")
            hasher = hashlib.sha256()
            with path.open("rb") as handle:
                while True:
                    block = handle.read(1024 * 1024)
                    if not block:
                        break
                    hasher.update(block)
            require(self.stamp(path) == before, "file changed during hashing: " + relative)
            self.cache[relative] = (path, before, hasher.hexdigest())
        _, stamp, observed = self.cache[relative]
        require(self.stamp(path) == stamp, "file changed during evaluation: " + relative)
        require(observed == spec["sha256"], "SHA256 mismatch: " + relative)
        if want_json:
            doc, reread = load_json(path)
            require(reread == observed and self.stamp(path) == stamp, "JSON changed while being read: " + relative)
            return doc
        return observed

    def final_check(self):
        for relative, (path, stamp, _) in self.cache.items():
            require(self.path(relative) == path and self.stamp(path) == stamp, "input changed before evaluation finished: " + relative)


def pointer_get(doc, pointer):
    current = doc
    for raw in pointer[1:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            require(key in current, "numeric JSON pointer key is absent")
            current = current[key]
        elif isinstance(current, list):
            require(re.fullmatch(r"0|[1-9][0-9]*", key), "invalid JSON array index")
            index = int(key)
            require(index < len(current), "numeric JSON pointer index is absent")
            current = current[index]
        else:
            raise GateError("numeric JSON pointer traverses a scalar")
    number(current, "observed numeric criterion")
    return current


def check_record(record, rule, contract, reader):
    fields(record, ("schema_version", "check_id", "project_id", "vehicle_id", "scene_revision", "contract_revision", "scene_sha256", "vehicle_contract_sha256", "rule_sha256", "dependency_hashes", "record_kind", "producer", "run_id", "observed_at_utc", "scope", "result", "artifacts", "limitations"), where="evidence record")
    require(record["schema_version"] == VERSION, "unsupported evidence schema")
    for key in ("project_id", "vehicle_id", "scene_revision", "contract_revision"):
        require(record[key] == contract[key], "evidence context mismatch: " + key)
    require(record["check_id"] == rule["id"] and record["scope"] == rule["scope"], "evidence check ID or scope mismatch")
    require(record["scene_sha256"] == contract["scene"]["sha256"], "evidence scene hash is stale")
    require(record["vehicle_contract_sha256"] == contract["vehicle_contract"]["sha256"], "evidence vehicle contract hash is stale")
    require(record["rule_sha256"] == digest(rule), "evidence rule/criterion hash is stale")
    expected_deps = {entry["id"]: entry["sha256"] for entry in contract["dependencies"] if entry["id"] in rule["dependency_ids"]}
    require(record["dependency_hashes"] == expected_deps, "evidence dependency hash coverage differs")
    require(record["record_kind"] == rule["record_kind"], "evidence kind does not meet the check")
    fields(record["producer"], ("name", "version"), where="producer")
    for key in ("name", "version"):
        text_value(record["producer"][key], "producer." + key, 256)
    identity(record["run_id"], "run_id")
    text_value(record["observed_at_utc"], "observed_at_utc", 64)
    observed = datetime.fromisoformat(record["observed_at_utc"].replace("Z", "+00:00"))
    require(observed.tzinfo is not None and observed.utcoffset().total_seconds() == 0, "observed_at_utc must have an explicit UTC offset")
    fields(record["result"], ("status", "reason"), where="result")
    require(record["result"]["status"] in STATUSES, "unsupported evidence result status")
    text_value(record["result"]["reason"], "result reason")
    require(isinstance(record["limitations"], list) and 0 < len(record["limitations"]) <= 32, "record needs bounded explicit limitations")
    for note in record["limitations"]:
        text_value(note, "limitation")
    require(isinstance(record["artifacts"], list) and 0 < len(record["artifacts"]) <= 32, "record needs bounded retained artifacts")
    artifacts = {}
    paths = set()
    for artifact in record["artifacts"]:
        file_spec(artifact, ("role",), "artifact")
        identity(artifact["role"], "artifact role")
        require(artifact["role"].casefold() not in {role.casefold() for role in artifacts}, "duplicate artifact role")
        require(artifact["path"].casefold() not in paths, "duplicate artifact path")
        paths.add(artifact["path"].casefold())
        artifacts[artifact["role"]] = artifact
        reader.check(artifact)
    require(set(rule["artifact_roles"]) <= set(artifacts), "required evidence artifact is absent")
    require(record["result"]["status"] == "pass", "evidence result is " + record["result"]["status"])
    detail = {"check_id": rule["id"], "status": "record_valid", "record_kind": record["record_kind"], "scope": rule["scope"]}
    criterion = rule["criterion"]
    if criterion["mode"] == "numeric_range":
        metric_doc = reader.check(artifacts[criterion["artifact_role"]], want_json=True)
        value = pointer_get(metric_doc, criterion["pointer"])
        detail["numeric_observation"] = {"value": value, "unit": criterion["unit"], "min": criterion["min"], "max": criterion["max"]}
        require(criterion["min"] <= value <= criterion["max"], "observed numeric value is outside the declared range")
    return detail


def evaluate(contract, root, contract_file_sha256=None):
    rules = validate_gate_contract(contract)
    report = {"schema_version": VERSION, "tool": "vehicle_evidence_gate", "tool_version": VERSION,
              "evaluation_id": "gate_" + uuid.uuid4().hex, "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
              "project_id": contract["project_id"], "vehicle_id": contract["vehicle_id"], "profile": contract["profile"], "through": contract["through"],
              "scene_revision": contract["scene_revision"], "contract_revision": contract["contract_revision"],
              "gate_contract_sha256": contract_file_sha256 or digest(contract),
              "gate_digest_mode": "file_bytes" if contract_file_sha256 else "canonical_json",
              "run": {"status": "completed"}, "check": {"status": "unverified", "scope": "declared_evidence_ledger"},
              "gate": {"status": "blocked"}, "stage": {"readiness": "unverified"}, "checks": [], "blockers": [], "limitations": LIMITS}
    try:
        reader = FileReader(root)
        reader.check(contract["scene"])
        vehicle = reader.check(contract["vehicle_contract"], want_json=True)
        require(isinstance(vehicle, dict), "vehicle planning contract must be an object")
        for key in ("schema_version", "project_id", "vehicle_id", "contract_revision"):
            require(vehicle.get(key) == contract[key], "vehicle planning contract context differs: " + key)
        require(vehicle.get("deliverable_profile") == contract["profile"], "vehicle planning profile differs from gate profile")
        for entry in contract["dependencies"]:
            reader.check(entry)
    except (GateError, OSError, ValueError, UnicodeError, OverflowError) as exc:
        report["blockers"].append({"check_id": "input_snapshot", "reason": str(exc)})
        report["check"]["status"] = "fail"
        return report
    supplied = {entry["check_id"]: entry for entry in contract["evidence"]}
    for check_id, rule in rules.items():
        try:
            require(check_id in supplied, "required evidence record is missing")
            record = reader.check(supplied[check_id], want_json=True)
            report["checks"].append(check_record(record, rule, contract, reader))
        except (GateError, OSError, ValueError, UnicodeError, OverflowError) as exc:
            item = {"check_id": check_id, "status": "blocked", "reason": str(exc)}
            report["checks"].append(item)
            report["blockers"].append({"check_id": check_id, "reason": str(exc)})
    try:
        reader.final_check()
    except (GateError, OSError) as exc:
        report["blockers"].append({"check_id": "input_snapshot", "reason": str(exc)})
    report["verified_file_count"] = len(reader.cache)
    report["hashed_bytes"] = reader.total_bytes
    if not report["blockers"]:
        report["check"]["status"] = "pass"
        report["gate"]["status"] = "records_complete"
    else:
        report["check"]["status"] = "fail"
    return report


def write_new_json(path, data):
    path = Path(path)
    require(not os.path.lexists(path), "output already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".vehicle_gate_", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    description = sub.add_parser("requirements")
    description.add_argument("--profile", required=True, choices=PROFILES)
    description.add_argument("--through", required=True, choices=["V"+str(i) for i in range(9)])
    check = sub.add_parser("evaluate")
    check.add_argument("--contract", required=True)
    check.add_argument("--root", required=True)
    check.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "requirements":
            print(json.dumps(required_checks(args.profile, args.through), indent=2))
            return 0
        require(Path(args.output).resolve() != Path(args.contract).resolve(), "output must differ from input contract")
        require(not os.path.lexists(args.output), "output already exists")
        contract, sha = load_json(args.contract)
        report = evaluate(contract, args.root, sha)
        write_new_json(args.output, report)
        print(json.dumps({"status": report["gate"]["status"], "through": report["through"], "profile": report["profile"], "blocker_count": len(report["blockers"]), "stage_readiness": report["stage"]["readiness"], "output": str(args.output)}))
        return 0 if report["gate"]["status"] == "records_complete" else 2
    except (GateError, OSError, ValueError, UnicodeError, OverflowError, RecursionError) as exc:
        print(json.dumps({"status": "invalid_input_or_execution_error", "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
