#!/usr/bin/env python3
"""Plan declared condition transitions; never inspect or mutate a scene.

Read references/condition-progression-contract.md. All condition labels,
interfaces, dependencies and replacement defaults are supplied declarations.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

VERSION = "1.0"
MAX_BYTES = 4 * 1024 * 1024
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,95}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
FIELDS = ("geometry", "soil", "coating", "corrosion", "attachment", "function", "equipment")
REPLACEMENT_FIELDS = FIELDS + ("appearance_seed", "mapping_id")
REPAIR_FIELDS = {"geometry", "corrosion", "attachment", "function"}
CHECKS = {
    "geometry": {"shape", "clearance", "collision", "deformation_binding", "mass_and_runtime"},
    "soil": {"appearance", "material_mapping"},
    "coating": {"appearance", "material_mapping"},
    "corrosion": {"corrosion_extent", "shape", "functional_behavior", "appearance", "mass_and_runtime"},
    "attachment": {"attachment_interfaces", "motion", "clearance", "collision", "mass_and_runtime"},
    "function": {"functional_behavior"},
    "equipment": {"equipment_compatibility", "functional_behavior", "mass_and_runtime"},
    "appearance_seed": {"appearance", "material_mapping"},
    "mapping_id": {"material_mapping", "deformation_binding"},
}
ALL_CHECKS = set().union(*CHECKS.values()) | {"part_identity", "scene_resource_mapping"}


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def obj(value, required, optional=(), label="object"):
    require(isinstance(value, dict) and all(isinstance(k, str) for k in value), label + " must be an object with string keys")
    require(set(required) <= value.keys(), label + " has missing fields")
    require(value.keys() <= set(required) | set(optional), label + " has unsupported fields")


def ident(value, label="identifier"):
    require(isinstance(value, str) and ID.fullmatch(value), label + " must be a stable ASCII identifier")
    return value


def array(value, low, high, label):
    require(isinstance(value, list) and low <= len(value) <= high, f"{label} must contain {low}..{high} entries")
    return value


def ids(value, low, high, label):
    result = array(value, low, high, label)
    seen = set()
    for item in result:
        key = ident(item, label).casefold()
        require(key not in seen, label + " has a case-insensitive duplicate")
        seen.add(key)
    return result


def seed(value):
    require(type(value) is int and 0 <= value <= 2**53 - 1, "seed must be an integer in 0..2^53-1")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")).hexdigest()


def bound(value, expected, label):
    require(isinstance(value, str) and SHA.fullmatch(value), label + " must be a lowercase SHA256")
    require(value == expected, label + " is stale or does not match its exact source state")


def snapshot(value):
    obj(value, ("project_id", "revision_id", "seed", "components"), label="state")
    ident(value["project_id"]); ident(value["revision_id"]); seed(value["seed"])
    component_ids, instances, parts, events = set(), set(), set(), set()
    for component in array(value["components"], 1, 256, "components"):
        obj(component, ("id", "instance_id", "part_id", "variant_id", "state", "appearance_seed", "mapping_id", "part_history", "event_history"), label="component")
        for field in ("id", "instance_id", "part_id", "variant_id", "mapping_id"):
            ident(component[field], field)
        for field, seen in (("id", component_ids), ("instance_id", instances)):
            key = component[field].casefold()
            require(key not in seen, "duplicate " + field)
            seen.add(key)
        seed(component["appearance_seed"])
        obj(component["state"], FIELDS, label="component.state")
        for field in FIELDS:
            ident(component["state"][field], field)
        history = ids(component["part_history"], 1, 128, "part_history")
        require(history[-1] == component["part_id"], "part_history must end with the current part_id")
        for part in history:
            require(part.casefold() not in parts, "a part identity is shared by multiple components")
            parts.add(part.casefold())
        for event in ids(component["event_history"], 0, 1024, "event_history"):
            require(event.casefold() not in events, "an event identity is shared by multiple components")
            events.add(event.casefold())
    return parts, events


def catalog(data, state):
    entries, variants = {}, {}
    seen = set()
    for entry in array(data, 1, 256, "catalog"):
        obj(entry, ("component_id", "interface_id", "states", "depends_on", "variants"), label="catalog entry")
        cid = ident(entry["component_id"])
        require(cid.casefold() not in seen, "duplicate catalog component")
        seen.add(cid.casefold()); entries[cid] = entry
        ident(entry["interface_id"])
        obj(entry["states"], FIELDS, label="catalog.states")
        for field in FIELDS:
            ids(entry["states"][field], 1, 64, "allowed " + field)
        ids(entry["depends_on"], 0, 256, "depends_on")
        variants[cid] = {}
        variant_ids = set()
        for variant in array(entry["variants"], 1, 16, "variants"):
            obj(variant, ("id", "interface_id", "defaults", "mapping_id", "requires"), label="variant")
            vid = ident(variant["id"])
            require(vid.casefold() not in variant_ids, "duplicate variant")
            variant_ids.add(vid.casefold()); variants[cid][vid] = variant
            require(variant["interface_id"] == entry["interface_id"], "variant has an incompatible declared interface")
            ident(variant["mapping_id"])
            obj(variant["defaults"], FIELDS, label="variant.defaults")
            for field in FIELDS:
                ident(variant["defaults"][field])
                require(variant["defaults"][field] in entry["states"][field], "variant default is not a declared state")
            require(isinstance(variant["requires"], dict) and len(variant["requires"]) <= 256, "variant.requires must be a bounded object")
            for target, allowed in variant["requires"].items():
                ident(target); ids(allowed, 1, 16, "required variants")
    require(set(entries) == {c["id"] for c in state["components"]}, "catalog and source component IDs must match exactly")
    for cid, entry in entries.items():
        for target in entry["depends_on"]:
            require(target in entries and target != cid, "depends_on has an unknown or self dependency")
        for variant in variants[cid].values():
            for target, allowed in variant["requires"].items():
                require(target in entries and target != cid, "variant requires an unknown or self component")
                require(set(allowed) <= variants[target].keys(), "variant requires an unknown variant")
    return entries, variants


def compatible(state, entries, variants):
    components = {c["id"]: c for c in state["components"]}
    for cid, component in components.items():
        require(component["variant_id"] in variants[cid], "undeclared selected variant")
        variant = variants[cid][component["variant_id"]]
        for field in FIELDS:
            require(component["state"][field] in entries[cid]["states"][field], "undeclared condition state: " + field)
        require(component["state"]["equipment"] == variant["defaults"]["equipment"], "equipment conflicts with the selected variant")
        require(component["mapping_id"] == variant["mapping_id"], "mapping_id conflicts with the selected variant")
        for target, allowed in variant["requires"].items():
            require(components[target]["variant_id"] in allowed, "incompatible variant combination: " + cid + " requires " + target)


def operate(operation, components, variants, used_parts, used_operations):
    require(isinstance(operation, dict), "operation must be an object")
    common = ("id", "kind", "component_id")
    kind = operation.get("kind")
    require(isinstance(kind, str) and kind in {"clean", "repaint", "repair", "damage", "replace", "upgrade"}, "unsupported operation kind")
    replacement = kind in {"replace", "upgrade"}
    required = ("from_part_id", "variant_id", "new_part_id", "reset", "retain") if replacement else ("from", "to")
    if kind in {"repair", "damage"}:
        required += ("field",)
    obj(operation, common + required, ("appearance_seed",) if replacement else (), "operation")
    oid = ident(operation["id"])
    require(oid.casefold() not in used_operations, "duplicate operation ID")
    used_operations.add(oid.casefold())
    cid = ident(operation["component_id"])
    require(cid in components, "operation has unknown component_id")
    component = components[cid]
    before = copy.deepcopy(component)
    if replacement:
        require(operation["from_part_id"] == component["part_id"], "replacement from_part_id is stale")
        vid = ident(operation["variant_id"])
        require(vid in variants[cid], "replacement has an undeclared variant")
        require(kind != "upgrade" or vid != component["variant_id"], "upgrade must select a different declared variant")
        part = ident(operation["new_part_id"])
        require(part.casefold() not in used_parts, "replacement must use a fresh, globally unique part_id")
        reset = set(ids(operation["reset"], 0, 9, "reset"))
        retain = set(ids(operation["retain"], 0, 9, "retain"))
        require(not reset & retain and reset | retain == set(REPLACEMENT_FIELDS), "reset and retain must partition all replacement fields")
        require(("appearance_seed" in operation) == ("appearance_seed" in reset), "provide appearance_seed exactly when resetting it")
        variant = variants[cid][vid]
        for field in reset:
            if field in FIELDS:
                component["state"][field] = variant["defaults"][field]
            elif field == "mapping_id":
                component[field] = variant[field]
            else:
                seed(operation[field]); component[field] = operation[field]
        component["variant_id"] = vid
        component["part_id"] = part
        component["part_history"].append(part)
        require(len(component["part_history"]) <= 128, "part_history exceeds 128 entries")
        used_parts.add(part.casefold())
    else:
        field = {"clean": "soil", "repaint": "coating"}.get(kind, operation.get("field"))
        allowed = REPAIR_FIELDS if kind == "repair" else set(FIELDS) - {"equipment"}
        require(isinstance(field, str) and field in allowed, "operation cannot change this field")
        ident(operation["from"]); ident(operation["to"])
        require(operation["from"] == component["state"][field], "operation from state is stale")
        require(operation["to"] != operation["from"], "operation must change its declared field")
        component["state"][field] = operation["to"]
    component["event_history"].append(oid)
    require(len(component["event_history"]) <= 1024, "event_history exceeds 1024 entries")
    changed = sorted(f for f in FIELDS if before["state"][f] != component["state"][f])
    changed += sorted(f for f in ("variant_id", "part_id", "part_history", "event_history", "appearance_seed", "mapping_id") if before[f] != component[f])
    checks = ALL_CHECKS if replacement else set().union(*(CHECKS[f] for f in changed if f in CHECKS))
    change = {"operation_id": oid, "kind": kind, "component_id": cid, "instance_id": component["instance_id"],
              "previous_part_id": before["part_id"], "part_id": component["part_id"], "changed_fields": changed}
    if replacement:
        change.update(reset=sorted(reset), retain=sorted(retain))
    else:
        change.update(field=field, previous_value=operation["from"], value=operation["to"])
    return change, checks


def obligations(entries, direct):
    affected, dependent = set(direct), set()
    while True:
        dependent |= {cid for cid, entry in entries.items() if set(entry["depends_on"]) & affected}
        added = dependent - affected
        if not added:
            break
        affected |= added
    return [{"component_id": cid,
             "reason": "direct_change_and_declared_dependency" if cid in direct and cid in dependent else
                       "direct_change" if cid in direct else "declared_downstream_dependency",
             "checks": sorted(ALL_CHECKS if cid in dependent else direct[cid]), "status": "unverified"}
            for cid in sorted(affected)]


def build_plan(data, input_sha256=None, current_state=None):
    if input_sha256 is not None:
        require(isinstance(input_sha256, str) and SHA.fullmatch(input_sha256), "input_sha256 must be a lowercase SHA256")
    obj(data, ("schema_version", "source_state", "source_state_sha256", "catalog", "transitions"), label="contract")
    require(data["schema_version"] == VERSION, "unsupported schema_version")
    source = data["source_state"]
    used_parts, used_operations = snapshot(source)
    source_hash = digest(source)
    bound(data["source_state_sha256"], source_hash, "source_state_sha256")
    if current_state is not None:
        snapshot(current_state)
        bound(data["source_state_sha256"], digest(current_state), "current source state")
    entries, variants = catalog(data["catalog"], source)
    compatible(source, entries, variants)
    states, paths, records = {"source": source}, {"source": []}, []
    stage_ids, operation_count = {"source", source["revision_id"].casefold()}, 0
    for transition in array(data["transitions"], 0, 64, "transitions"):
        obj(transition, ("id", "parent", "parent_state_sha256", "operations"), label="transition")
        tid, parent = ident(transition["id"]), ident(transition["parent"])
        require(tid.casefold() not in stage_ids, "duplicate or reserved transition ID")
        stage_ids.add(tid.casefold())
        require(parent in states, "transition parent must be source or an earlier transition; merges are unsupported")
        bound(transition["parent_state_sha256"], digest(states[parent]), "parent_state_sha256 for " + tid)
        candidate = copy.deepcopy(states[parent])
        candidate["revision_id"] = tid
        components = {c["id"]: c for c in candidate["components"]}
        changes, direct = [], {}
        for operation in array(transition["operations"], 1, 128, "operations"):
            operation_count += 1
            require(operation_count <= 1024, "more than 1024 total operations")
            change, checks = operate(operation, components, variants, used_parts, used_operations)
            changes.append(change)
            direct.setdefault(change["component_id"], set()).update(checks)
            for field in FIELDS:
                cid = change["component_id"]
                require(components[cid]["state"][field] in entries[cid]["states"][field], "operation selects an undeclared condition state")
        compatible(candidate, entries, variants)
        states[tid], paths[tid] = candidate, paths[parent] + [tid]
        records.append({"id": tid, "parent": parent, "lineage": paths[tid], "parent_state_sha256": digest(states[parent]),
                        "state_sha256": digest(candidate), "state": candidate, "changes": changes,
                        "unchanged_component_ids": sorted(set(components) - set(direct)),
                        "verification_obligations": obligations(entries, direct)})
    return {"schema_version": VERSION, "tool": "condition_progression", "tool_version": VERSION,
            "project_id": source["project_id"], "input_sha256": input_sha256 or digest(data),
            "input_digest_mode": "file_bytes" if input_sha256 else "canonical_json",
            "source_state_sha256": source_hash, "source_state": copy.deepcopy(source),
            "current_state_comparison": "matched" if current_state is not None else "not_supplied",
            "run": {"status": "completed"}, "check": {"status": "pass", "scope": "declared_state_transition_consistency"},
            "stage": {"readiness": "unverified"}, "transitions": records,
            "limitations": ["States, interfaces, dependencies and defaults are authored declarations, not scene observations.",
                "Digests bind supplied JSON state; they do not discover live scene edits or authenticate a producer.",
                "Compatibility is checked at complete transition boundaries, not during physical installation.",
                "No geometry, material, rig, simulation, renderer, engine, asset loading, network or scene mutation is performed.",
                "All verification obligations remain unverified; this proposal establishes no rendered or runtime readiness."]}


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
    def floating(value):
        result = float(value)
        require(math.isfinite(result), "nonfinite JSON number")
        return result
    def invalid(value):
        raise ContractError("nonfinite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=floating, parse_constant=invalid), hashlib.sha256(raw).hexdigest()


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
            handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
        os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("digest", "validate", "plan"))
    parser.add_argument("--input", required=True)
    parser.add_argument("--current-state")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        data, input_hash = load(args.input)
        if args.command == "digest":
            require(args.output is None and args.current_state is None, "digest accepts only --input containing a standalone state")
            snapshot(data)
            print(json.dumps({"status": "completed", "state_sha256": digest(data), "input_sha256": input_hash}))
            return 0
        require((args.output is not None) == (args.command == "plan"), "--output is required only for plan")
        current = load(args.current_state)[0] if args.current_state else None
        report = build_plan(data, input_hash, current)
        if args.command == "plan":
            write_new(args.output, report)
        print(json.dumps({"status": "completed", "check": "pass", "scope": report["check"]["scope"],
                          "transition_count": len(report["transitions"]), "source_state_sha256": report["source_state_sha256"],
                          "current_state_comparison": report["current_state_comparison"], "readiness": "unverified"}))
        return 0
    except (ContractError, OSError, ValueError, TypeError, RecursionError, OverflowError) as exc:
        print(json.dumps({"status": "blocked", "error": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
