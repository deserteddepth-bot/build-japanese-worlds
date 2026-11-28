#!/usr/bin/env python3
"""Validate authored roadside detail slots and produce a deterministic Unreal plan.

Host Python only. This module does not inspect a scene, invent placements, load
Unreal assets, check collision, or measure agreement with photographs.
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
MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_SLOTS = 10000
MAX_VARIANTS = 50000
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")
ASSET_RE = re.compile(r"/Game/(?:[A-Za-z0-9_]+/)*([A-Za-z0-9_]+)(?:\.([A-Za-z0-9_]+))?\Z")
SEMANTIC_KINDS = {
    "facade_panel", "window", "interior_proxy", "trim", "service",
    "signage", "vegetation", "street_furniture", "structural_detail",
}


class ContractError(ValueError):
    """The supplied contract is outside the supported, explicit schema."""


def _object(value, required, optional, label):
    if not isinstance(value, dict):
        raise ContractError(f"{label} must be an object")
    if any(not isinstance(key, str) for key in value):
        raise ContractError(f"{label} keys must be strings")
    missing, extra = set(required) - value.keys(), value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ContractError(f"{label}: missing {sorted(missing)}, unsupported {sorted(extra)}")
    return value


def _text(value, label, maximum=2048):
    if (not isinstance(value, str) or not value.strip() or len(value) > maximum
            or any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in value)):
        raise ContractError(f"{label} must be nonempty text, at most {maximum} characters, without controls")
    return value


def _id(value, label):
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise ContractError(f"{label} must match [A-Za-z][A-Za-z0-9_-]{{0,63}}")
    return value


def _enum(value, choices, label):
    if not isinstance(value, str) or value not in choices:
        raise ContractError(f"{label} must be one of {sorted(choices)}")
    return value


def _number(value, label, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ContractError(f"{label} must be a number")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite or not minimum <= value <= maximum:
        raise ContractError(f"{label} must be finite and within [{minimum}, {maximum}]")
    return value


def _integer(value, label, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ContractError(f"{label} must be an integer within [{minimum}, {maximum}]")
    return value


def _array(value, label, minimum, maximum):
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ContractError(f"{label} must be an array of {minimum}..{maximum} entries")
    return value


def _vector(value, label, size, minimum, maximum):
    for i, item in enumerate(_array(value, label, size, size)):
        _number(item, f"{label}[{i}]", minimum, maximum)
    return value


def _unique(value, seen, label):
    folded = value.casefold()
    if folded in seen:
        raise ContractError(f"{label}: duplicate identifier/name (case-insensitive): {value}")
    seen.add(folded)


def _asset(value, label):
    match = ASSET_RE.fullmatch(value) if isinstance(value, str) and len(value) <= 240 else None
    if not match or (match.group(2) and match.group(1) != match.group(2)):
        raise ContractError(f"{label} must be /Game/Folder/Asset or /Game/Folder/Asset.Asset")
    return value


def _provenance(value, label):
    _object(value, {"kind", "source"}, set(), label)
    _enum(value["kind"], {"observed", "derived", "assumed", "authored"}, label + ".kind")
    _text(value["source"], label + ".source")


def _visibility(value, label):
    _object(value, {"status", "basis"}, {"source", "scope", "reason", "max_projected_height_px",
            "route_sample_count", "visible_camera_count"}, label)
    _enum(value["status"], {"visible", "unknown", "not_observed"}, label + ".status")
    _enum(value["basis"], {"supplied_camera_route_observation", "assumption"}, label + ".basis")
    if value["basis"] == "supplied_camera_route_observation":
        for field in ("source", "scope"):
            _text(value.get(field), label + "." + field)
    else:
        _text(value.get("reason"), label + ".reason")
    for field in ("source", "scope", "reason"):
        if field in value:
            _text(value[field], label + "." + field)
    if "max_projected_height_px" in value:
        _number(value["max_projected_height_px"], label + ".max_projected_height_px", 0, 1000000)
    if "route_sample_count" in value:
        _integer(value["route_sample_count"], label + ".route_sample_count", 1, 1000000)
    if "visible_camera_count" in value:
        if "route_sample_count" not in value:
            raise ContractError(label + ": visible_camera_count requires route_sample_count")
        count = _integer(value["visible_camera_count"], label + ".visible_camera_count", 0,
                         value["route_sample_count"])
        if (value["status"] == "not_observed" and count > 0
                or value["status"] == "visible" and count == 0):
            raise ContractError(label + ": status contradicts visible_camera_count")


def _parameter(value, label, vector, fixed):
    if not isinstance(value, dict):
        (_vector(value, label, 4, 0, 1) if vector
         else _number(value, label, -1000000, 1000000))
        return
    _object(value, {"min", "max", "correlation", "channel"}, set(), label)
    _enum(value["correlation"], {"building", "group", "slot"}, label + ".correlation")
    _id(value["channel"], label + ".channel")
    if vector:
        lo = _vector(value["min"], label + ".min", 4, 0, 1)
        hi = _vector(value["max"], label + ".max", 4, 0, 1)
    else:
        lo = [_number(value["min"], label + ".min", -1000000, 1000000)]
        hi = [_number(value["max"], label + ".max", -1000000, 1000000)]
    if any(a > b for a, b in zip(lo, hi)):
        raise ContractError(label + ": min must not exceed max in any component")
    if fixed and lo != hi:
        raise ContractError(label + ": a fixed reference cannot contain a variable material range")


def _materials(value, label, fixed):
    indices = set()
    for i, material in enumerate(_array(value, label, 0, 16)):
        path = f"{label}[{i}]"
        _object(material, {"slot_index", "parent_asset"},
                {"scalar_parameters", "vector_parameters", "texture_parameters"}, path)
        index = _integer(material["slot_index"], path + ".slot_index", 0, 63)
        if index in indices:
            raise ContractError(path + ": duplicate material slot_index")
        indices.add(index)
        _asset(material["parent_asset"], path + ".parent_asset")
        names = set()
        for field in ("scalar_parameters", "vector_parameters", "texture_parameters"):
            parameters = material.get(field, {})
            if not isinstance(parameters, dict) or len(parameters) > 64:
                raise ContractError(path + "." + field + " must be an object of at most 64 parameters")
            for name, item in parameters.items():
                _text(name, path + ".parameter_name", 128)
                if name != name.strip() or name.casefold() == "none":
                    raise ContractError(path + ": invalid Unreal parameter name")
                _unique(name, names, path)
                parameter_path = f"{path}.{field}.{name}"
                if field == "texture_parameters":
                    _asset(item, parameter_path)
                else:
                    _parameter(item, parameter_path, field == "vector_parameters", fixed)


def _vegetation(value, transform, label):
    _object(value, {"root_anchor", "growth_form", "growth_direction", "allowed_region_id",
                   "exclusion_region_ids", "assertions"}, set(), label)
    root = value["root_anchor"]
    _object(root, {"id", "location_cm", "support_kind", "support_id", "pivot_is_root"}, set(), label + ".root_anchor")
    for field in ("id", "support_id"):
        _id(root[field], label + ".root_anchor." + field)
    _enum(root["support_kind"], {"planter", "soil_bed", "wall_attachment"}, label + ".root_anchor.support_kind")
    _vector(root["location_cm"], label + ".root_anchor.location_cm", 3, -1e9, 1e9)
    if root["pivot_is_root"] is not True or root["location_cm"] != transform["location_cm"]:
        raise ContractError(label + ": authored mesh pivot must be declared at the supported root anchor")
    _enum(value["growth_form"], {"hanging", "climbing", "upright"}, label + ".growth_form")
    direction = _vector(value["growth_direction"], label + ".growth_direction", 3, -1, 1)
    if abs(sum(c * c for c in direction) - 1) > 1e-6:
        raise ContractError(label + ": growth_direction must be an authored unit vector")
    if value["growth_form"] == "hanging" and direction[2] >= 0:
        raise ContractError(label + ": hanging growth_direction must have a negative world Z component")
    _id(value["allowed_region_id"], label + ".allowed_region_id")
    exclusions = set()
    for identifier in _array(value["exclusion_region_ids"], label + ".exclusion_region_ids", 1, 64):
        _unique(_id(identifier, label + ".exclusion_region_id"), exclusions, label)
    if value["allowed_region_id"].casefold() in exclusions:
        raise ContractError(label + ": allowed and excluded region IDs cannot be identical")
    assertions = value["assertions"]
    _object(assertions, {"root_supported", "placement_allowed", "exclusions_clear", "source", "scope"}, set(), label + ".assertions")
    for field in ("root_supported", "placement_allowed", "exclusions_clear"):
        if assertions[field] is not True:
            raise ContractError(label + ".assertions." + field + " must be explicitly true")
    for field in ("source", "scope"):
        _text(assertions[field], label + ".assertions." + field)


def _states(value, label):
    seen = set()
    for index, state in enumerate(_array(value, label, 1, 16)):
        path = f"{label}[{index}]"
        _object(state, {"id", "weight", "occupancy", "lighting", "provenance"}, set(), path)
        _unique(_id(state["id"], path + ".id"), seen, path)
        _number(state["weight"], path + ".weight", 1e-9, 1000000)
        _enum(state["occupancy"], {"occupied", "unoccupied", "unknown"}, path + ".occupancy")
        _enum(state["lighting"], {"lit", "unlit", "unknown"}, path + ".lighting")
        _provenance(state["provenance"], path + ".provenance")


def validate_contract(contract):
    """Raise ContractError for unsupported or ambiguous input; return the input."""
    _object(contract, {"schema_version", "project_id", "coordinate_system", "seed", "operation_id", "buildings"}, set(), "contract")
    if contract["schema_version"] != VERSION or contract["coordinate_system"] != "unreal_world_cm":
        raise ContractError("Require schema_version 1.0 and coordinate_system unreal_world_cm")
    for field in ("project_id", "operation_id"):
        _id(contract[field], field)
    _integer(contract["seed"], "seed", 0, 2 ** 53 - 1)
    building_ids, slot_ids = set(), set()
    variant_count = 0
    group_count = 0
    for bi, building in enumerate(_array(contract["buildings"], "buildings", 1, 256)):
        bp = f"buildings[{bi}]"
        _object(building, {"id", "name", "context", "groups"}, set(), bp)
        _unique(_id(building["id"], bp + ".id"), building_ids, bp)
        _text(building["name"], bp + ".name", 256)
        _object(building["context"], {"use", "facade_system", "maintenance"}, {"reference_summary"}, bp + ".context")
        for key, value in building["context"].items():
            _text(value, bp + ".context." + key)
        group_ids = set()
        for gi, group in enumerate(_array(building["groups"], bp + ".groups", 1, 256)):
            gp = f"{bp}.groups[{gi}]"
            _object(group, {"id", "context", "slots"}, {"window_states"}, gp)
            _unique(_id(group["id"], gp + ".id"), group_ids, gp)
            _text(group["context"], gp + ".context")
            group_count += 1
            if group_count > 2048:
                raise ContractError("At most 2048 groups are supported")
            if "window_states" in group:
                _states(group["window_states"], gp + ".window_states")
            state_ids = {s["id"] for s in group.get("window_states", [])}
            room_spellings = {}
            for si, slot in enumerate(_array(group["slots"], gp + ".slots", 1, MAX_SLOTS)):
                sp = f"{gp}.slots[{si}]"
                _object(slot, {"id", "semantic_kind", "reference", "transform", "variants"},
                        {"visibility", "window", "vegetation"}, sp)
                _unique(_id(slot["id"], sp + ".id"), slot_ids, sp)
                if len(slot_ids) > MAX_SLOTS:
                    raise ContractError(f"At most {MAX_SLOTS} slots are supported")
                _enum(slot["semantic_kind"], SEMANTIC_KINDS, sp + ".semantic_kind")
                reference = slot["reference"]
                _object(reference, {"constraint", "provenance"}, {"allow_omission"}, sp + ".reference")
                _enum(reference["constraint"], {"fixed", "allow_variation"}, sp + ".reference.constraint")
                _provenance(reference["provenance"], sp + ".reference.provenance")
                if "allow_omission" in reference and type(reference["allow_omission"]) is not bool:
                    raise ContractError(sp + ".reference.allow_omission must be a boolean")
                fixed = reference["constraint"] == "fixed"
                if fixed and reference.get("allow_omission", False):
                    raise ContractError(sp + ": fixed reference cannot authorize omission")
                transform = slot["transform"]
                _object(transform, {"location_cm", "rotation_deg", "scale"}, set(), sp + ".transform")
                _vector(transform["location_cm"], sp + ".transform.location_cm", 3, -1e9, 1e9)
                _vector(transform["rotation_deg"], sp + ".transform.rotation_deg", 3, -360000, 360000)
                _vector(transform["scale"], sp + ".transform.scale", 3, 0, 1e6)
                if any(v <= 0 for v in transform["scale"]):
                    raise ContractError(sp + ": scale components must be positive")
                if "visibility" in slot:
                    _visibility(slot["visibility"], sp + ".visibility")
                if slot["semantic_kind"] == "vegetation":
                    if "vegetation" not in slot:
                        raise ContractError(sp + ": vegetation requires explicit root/support/exclusion declarations")
                    _vegetation(slot["vegetation"], transform, sp + ".vegetation")
                elif "vegetation" in slot:
                    raise ContractError(sp + ": vegetation metadata requires semantic_kind vegetation")
                if "window" in slot:
                    if slot["semantic_kind"] not in {"window", "interior_proxy"} or not state_ids:
                        raise ContractError(sp + ": window state correlation requires window/interior_proxy kind and group window_states")
                    _object(slot["window"], {"correlation"}, {"room_id"}, sp + ".window")
                    _enum(slot["window"]["correlation"], {"group", "room"}, sp + ".window.correlation")
                    if slot["window"]["correlation"] == "room":
                        room = _id(slot["window"].get("room_id"), sp + ".window.room_id")
                        prior = room_spellings.setdefault(room.casefold(), room)
                        if prior != room:
                            raise ContractError(sp + ": room_id spelling differs only by case from " + prior)
                    elif "room_id" in slot["window"]:
                        raise ContractError(sp + ": group window correlation cannot include room_id")
                variants = _array(slot["variants"], sp + ".variants", 1, 64)
                if fixed and len(variants) != 1:
                    raise ContractError(sp + ": fixed reference requires exactly one explicit variant")
                variant_count += len(variants)
                if variant_count > MAX_VARIANTS:
                    raise ContractError(f"At most {MAX_VARIANTS} total variants are supported")
                variant_ids, covered_states = set(), set()
                for vi, variant in enumerate(variants):
                    vp = f"{sp}.variants[{vi}]"
                    _object(variant, {"id", "weight"}, {"mesh_asset", "materials", "omit", "reason", "window_state_id"}, vp)
                    _unique(_id(variant["id"], vp + ".id"), variant_ids, vp)
                    _number(variant["weight"], vp + ".weight", 1e-9, 1000000)
                    if "omit" in variant and type(variant["omit"]) is not bool:
                        raise ContractError(vp + ".omit must be a boolean")
                    if variant.get("omit", False):
                        if fixed or not reference.get("allow_omission", False):
                            raise ContractError(vp + ": omission needs allow_variation and explicit allow_omission")
                        _text(variant.get("reason"), vp + ".reason")
                        if "mesh_asset" in variant or "materials" in variant:
                            raise ContractError(vp + ": omission cannot contain a mesh or materials")
                    else:
                        _asset(variant.get("mesh_asset"), vp + ".mesh_asset")
                        _materials(variant.get("materials", []), vp + ".materials", fixed)
                        if "reason" in variant:
                            raise ContractError(vp + ": reason is reserved for explicit omission decisions")
                    if "window" in slot:
                        state_id = _id(variant.get("window_state_id"), vp + ".window_state_id")
                        if state_id not in state_ids:
                            raise ContractError(vp + ": variant must name an existing group window state")
                        covered_states.add(variant["window_state_id"])
                    elif "window_state_id" in variant:
                        raise ContractError(vp + ": window_state_id requires correlated slot.window metadata")
                if "window" in slot and covered_states != state_ids:
                    raise ContractError(sp + ": provide at least one explicit variant for every group window state")
    return contract


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _hash(parts):
    return hashlib.sha256(_canonical(parts)).hexdigest()


def _unit(parts):
    # The midpoint of one of 2**52 bins is strictly inside (0, 1), including
    # after binary64 rounding. Separate purpose strings prevent RNG coupling.
    return (int(_hash(parts)[:13], 16) + 0.5) / (2 ** 52)


def _choose(choices, key):
    # Independent weighted exponential races: order-independent and adding an
    # option can only replace an old winner when the new option wins its race.
    return min(choices, key=lambda item: (-math.log(_unit(key + [item["id"]])) / item["weight"], item["id"]))


def _resolve_parameter(value, seed_key, building_id, group_id, slot_id):
    if not isinstance(value, dict):
        return copy.deepcopy(value)
    scope = [building_id]
    if value["correlation"] in {"group", "slot"}:
        scope.append(group_id)
    if value["correlation"] == "slot":
        scope.append(slot_id)
    t = _unit(seed_key + ["material_channel", value["correlation"]] + scope + [value["channel"]])
    lo, hi = value["min"], value["max"]
    if isinstance(lo, list):
        return [a + (b - a) * t for a, b in zip(lo, hi)]
    return lo + (hi - lo) * t


def build_plan(contract, input_sha256=None):
    """Produce a deterministic plan; all transforms remain exactly authored.

    CLI callers supply SHA256 of the original file bytes. Programmatic callers
    omitting it receive a digest of canonical JSON; the digest mode is recorded.
    """
    validate_contract(contract)
    if input_sha256 is not None and (not isinstance(input_sha256, str)
                                    or not re.fullmatch(r"[0-9a-f]{64}", input_sha256)):
        raise ContractError("input_sha256 must be 64 lowercase hexadecimal characters")
    digest_mode = "source_file_bytes" if input_sha256 is not None else "canonical_json"
    input_sha256 = input_sha256 or hashlib.sha256(_canonical(contract)).hexdigest()
    seed_key = [VERSION, contract["seed"], contract["project_id"]]
    actors, decisions = [], []
    for building in sorted(contract["buildings"], key=lambda item: item["id"]):
        for group in sorted(building["groups"], key=lambda item: item["id"]):
            for slot in sorted(group["slots"], key=lambda item: item["id"]):
                identity = [building["id"], group["id"], slot["id"]]
                actor_id = "detail_" + _hash([contract["project_id"]] + identity)[:24]
                visibility = copy.deepcopy(slot.get("visibility", {
                    "status": "unknown", "basis": "assumption",
                    "reason": "No target camera-route observation was supplied.",
                }))
                detail_tier = ("background_candidate" if visibility["status"] == "not_observed"
                               and visibility["basis"] == "supplied_camera_route_observation" else "priority")
                variants = slot["variants"]
                window_state = None
                if "window" in slot:
                    window = slot["window"]
                    key = seed_key + ["window_state", building["id"], group["id"], window["correlation"]]
                    if "room_id" in window:
                        key.append(window["room_id"])
                    state = _choose(group["window_states"], key)
                    window_state = {"id": state["id"], "occupancy": state["occupancy"],
                                    "lighting": state["lighting"], "correlation": window["correlation"],
                                    "provenance": copy.deepcopy(state["provenance"])}
                    if "room_id" in window:
                        window_state["room_id"] = window["room_id"]
                    variants = [v for v in variants if v["window_state_id"] == state["id"]]
                chosen = _choose(variants, seed_key + ["mesh_variant"] + identity)
                metadata = {"detail_tier": detail_tier, "building_id": building["id"],
                            "group_id": group["id"], "variation_id": chosen["id"],
                            "provenance": copy.deepcopy(slot["reference"]["provenance"]),
                            "semantic_kind": slot["semantic_kind"], "visibility": visibility}
                if window_state is not None:
                    metadata["window_state"] = window_state
                if "vegetation" in slot:
                    metadata["vegetation"] = copy.deepcopy(slot["vegetation"])
                    metadata["vegetation"]["verification"] = "author_assertion_only"
                omitted = chosen.get("omit", False)
                decisions.append({"actor_id": actor_id, "slot_id": slot["id"],
                                  "decision": "omitted" if omitted else "planned",
                                  "reference_constraint": slot["reference"]["constraint"],
                                  "reason": chosen.get("reason", "Selected from explicit reference-permitted variants."),
                                  "metadata": copy.deepcopy(metadata)})
                if omitted:
                    continue
                materials = []
                for supplied in sorted(chosen.get("materials", []), key=lambda item: item["slot_index"]):
                    material = {"slot_index": supplied["slot_index"], "parent_asset": supplied["parent_asset"]}
                    for field in ("scalar_parameters", "vector_parameters", "texture_parameters"):
                        material[field] = {name: _resolve_parameter(value, seed_key, *identity)
                                           for name, value in sorted(supplied.get(field, {}).items())}
                    materials.append(material)
                actors.append({"id": actor_id, "slot_id": slot["id"], "kind": "static_mesh",
                               "mesh_asset": chosen["mesh_asset"], **copy.deepcopy(slot["transform"]),
                               "materials": materials, "metadata": metadata})
    if len({decision["actor_id"] for decision in decisions}) != len(decisions):
        raise ContractError("Generated actor ID collision; change a supplied identity")
    if sum(len(actor["materials"]) for actor in actors) > 20000:
        raise ContractError("Selected plan exceeds 20000 material overrides supported by the adapter")
    return {
        "schema_version": VERSION, "project_id": contract["project_id"],
        "coordinate_system": "unreal_world_cm", "input_sha256": input_sha256,
        "input_digest_mode": digest_mode, "seed": contract["seed"],
        "operation_id": contract["operation_id"],
        "run": {"status": "completed", "tool": "detail_manifest", "tool_version": VERSION},
        "check": {"status": "pass", "id": "detail_contract", "method": "authored_slots_v1",
                  "reason": "Supported contract structure, explicit bounds and authored declarations validated; plan only."},
        "actors": actors, "decisions": decisions,
        "summary": {"slot_count": len(decisions), "actor_count": len(actors),
                    "omitted_count": len(decisions) - len(actors),
                    "priority_count": sum(d["metadata"]["detail_tier"] == "priority" for d in decisions),
                    "background_candidate_count": sum(d["metadata"]["detail_tier"] == "background_candidate" for d in decisions)},
        "limitations": [
            "A plan is not built content. Unreal asset existence, asset types, material parameters and persistence require engine checks.",
            "Transforms, root positions, support and exclusion declarations are supplied by the author; no scene collision or root contact is measured.",
            "Route observations are accepted annotations scoped to supplied samples, never a global invisibility certificate.",
            "Reference constraints bound sampling but do not establish photograph accuracy, construction quality or visual realism.",
            "Window lighting states describe supplied meshes/materials; no light actors, lighting simulation or occupancy inference are generated.",
        ],
    }


def load_contract(path):
    """Read bounded strict JSON and return (validated contract, source-byte hash)."""
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise ContractError(f"Contract exceeds {MAX_INPUT_BYTES} bytes")

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ContractError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def nonfinite(value):
        raise ContractError(f"Non-finite JSON number: {value}")

    try:
        contract = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=nonfinite)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise ContractError(f"Malformed UTF-8 JSON: {error}") from error
    return validate_contract(contract), hashlib.sha256(raw).hexdigest()


def write_new_json(path, value):
    """Publish atomically without replacing any existing path, including symlinks."""
    path = Path(path).absolute()
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Refusing to overwrite existing output: {path}")
    payload = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         prefix=".detail-plan-", suffix=".tmp", delete=False) as stream:
            temporary = stream.name
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)  # Fails atomically if another writer created it.
    finally:
        if temporary is not None:
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate", help="Validate supported authored inputs; no scene checks")
    validate.add_argument("--input", required=True, type=Path)
    plan = subparsers.add_parser("plan", help="Write a deterministic static-mesh placement plan")
    plan.add_argument("--input", required=True, type=Path)
    plan.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        contract, digest = load_contract(args.input)
        result = build_plan(contract, digest)
        if args.command == "plan":
            write_new_json(args.output, result)
        print(json.dumps({"schema_version": VERSION, "run": result["run"], "check": result["check"],
                          "input_sha256": digest, "summary": result["summary"]}, sort_keys=True, allow_nan=False))
        return 0
    except (ContractError, OSError, ValueError, TypeError, RecursionError) as error:
        print(json.dumps({"schema_version": VERSION, "run": {"status": "failed", "tool": "detail_manifest"},
                          "check": {"status": "fail" if isinstance(error, ContractError) else "unverified",
                                    "id": "detail_contract"},
                          "error": {"type": type(error).__name__, "message": str(error)}}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
