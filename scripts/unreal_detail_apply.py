#!/usr/bin/env python3
"""Bounded detail-manifest adapter; see references/unreal-adapter.md.

--validate-only is standard-library Python. --dry-run and --apply require the
Unreal Editor. No supplied JSON text is evaluated as code. Host/mock tests are
not engine verification. Apply creates candidates; it never declares readiness.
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
from datetime import datetime, timezone

VERSION = "1.0"
MAX_BYTES = 32 * 1024 * 1024
MAX_ACTORS = 10000
MAX_MATERIAL_INSTANCES = 20000
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")
ACTOR_ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,127}\Z")
ASSET_RE = re.compile(r"/Game/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)?\Z")
NAMESPACE_RE = re.compile(r"/Game/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\Z")
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")
PARAMETER_KINDS = ("scalar", "vector", "texture")
LIMITATIONS = [
    "This report does not establish visual quality, collision, route clearance, performance, or stage readiness.",
    "Actor identity-conflict checks cover loaded actors in the current editor world, not actors in unopened maps or unloaded levels; they are not geometric collision tests.",
    "Material readback establishes requested values, not shader compilation success or rendered appearance.",
    "New actors and material instances remain unsaved; inspect and save approved candidates through the normal Editor workflow.",
    "A failure after a mutation attempt may leave partial changes. No automatic rollback is performed.",
]


class AdapterError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise AdapterError(message)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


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


def _bad_constant(value):
    raise AdapterError("non-finite JSON number: " + value)


def load_json(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "JSON input exceeds 32 MiB")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_bad_constant)
    return doc, hashlib.sha256(raw).hexdigest()


def object_path(value, where="asset"):
    require(isinstance(value, str) and len(value) <= 240 and ASSET_RE.fullmatch(value),
            where + " must be a /Game package/object path with ASCII alphanumeric/underscore segments")
    package, dot, name = value.partition(".")
    basename = package.rsplit("/", 1)[1]
    require(not dot or name == basename, where + " object and package basenames must match")
    return package + "." + basename


def validate_namespace(namespace):
    require(isinstance(namespace, str) and len(namespace) <= 120 and NAMESPACE_RE.fullmatch(namespace),
            "namespace must be an explicit /Game/... folder, at most 120 characters")
    return namespace


def _id(value, where, actor=False):
    expression = ACTOR_ID_RE if actor else ID_RE
    require(isinstance(value, str) and expression.fullmatch(value), where + " is not a supported stable ASCII ID")


def _number(value, where, low, high, exclusive_low=False):
    require(type(value) in (int, float), where + " must be a number, not a boolean")
    require(math.isfinite(value) and (value > low if exclusive_low else value >= low) and value <= high,
            where + " is non-finite or outside its supported range")


def _vector(value, where, count, low, high, exclusive_low=False):
    require(isinstance(value, list) and len(value) == count, where + " must contain " + str(count) + " numbers")
    for item in value:
        _number(item, where, low, high, exclusive_low)


def _text(value, where, limit=1024):
    require(isinstance(value, str) and 0 < len(value) <= limit and not any(ord(c) < 32 or ord(c) == 127 for c in value),
            where + " must be nonempty bounded text without control characters")


def _json_data(value, depth=0):
    require(depth <= 24, "JSON nesting exceeds 24 levels")
    if isinstance(value, dict):
        for key, child in value.items():
            require(isinstance(key, str) and len(key) <= 256, "JSON object keys must be bounded strings")
            _json_data(child, depth + 1)
    elif isinstance(value, list):
        require(len(value) <= 50000, "JSON list exceeds 50000 elements")
        for child in value:
            _json_data(child, depth + 1)
    elif type(value) in (int, float):
        require(math.isfinite(value), "non-finite JSON value")
    else:
        require(value is None or isinstance(value, (str, bool)), "contract contains non-JSON data")


def validate_manifest(doc):
    """Validate consumed fields independently of any producer's run/check claims."""
    require(isinstance(doc, dict), "manifest must be a JSON object")
    _json_data(doc)
    require(doc.get("schema_version") == "1.0", "unsupported schema_version")
    require(doc.get("coordinate_system") == "unreal_world_cm", "coordinate_system must be unreal_world_cm")
    for key in ("project_id", "operation_id"):
        _id(doc.get(key), key)
    require(isinstance(doc.get("input_sha256"), str) and SHA_RE.fullmatch(doc["input_sha256"]),
            "input_sha256 must contain 64 lowercase hexadecimal characters")
    require(type(doc.get("seed")) is int and 0 <= doc["seed"] <= 2 ** 53 - 1, "seed must be an integer in [0, 2^53-1]")
    actors = doc.get("actors")
    require(isinstance(actors, list) and len(actors) <= MAX_ACTORS, "actors must be a list of at most 10000 items")
    actor_ids, slot_ids, material_count = set(), set(), 0
    actor_keys = {"id", "slot_id", "kind", "mesh_asset", "location_cm", "rotation_deg", "scale", "materials", "metadata"}
    material_keys = {"slot_index", "parent_asset", "scalar_parameters", "vector_parameters", "texture_parameters"}
    for i, actor in enumerate(actors):
        where = "actors[" + str(i) + "]"
        require(isinstance(actor, dict) and set(actor) == actor_keys, where + " has missing or unsupported actor fields")
        for key, seen, wide in (("id", actor_ids, True), ("slot_id", slot_ids, False)):
            _id(actor[key], where + "." + key, wide)
            folded = actor[key].casefold()
            require(folded not in seen, where + ": duplicate case-insensitive " + key)
            seen.add(folded)
        require(actor["kind"] == "static_mesh", where + ": only static_mesh is supported")
        object_path(actor["mesh_asset"], where + ".mesh_asset")
        _vector(actor["location_cm"], where + ".location_cm", 3, -1e9, 1e9)
        _vector(actor["rotation_deg"], where + ".rotation_deg", 3, -360000, 360000)
        _vector(actor["scale"], where + ".scale", 3, 0, 1e6, True)
        require(isinstance(actor["materials"], list) and len(actor["materials"]) <= 64, where + ".materials must be a list of at most 64 items")
        slots = set()
        for material in actor["materials"]:
            require(isinstance(material, dict) and set(material) == material_keys, where + ": unsupported material fields")
            slot = material["slot_index"]
            require(type(slot) is int and 0 <= slot <= 63 and slot not in slots, where + ": material slot must be unique and in [0,63]")
            slots.add(slot)
            object_path(material["parent_asset"], where + ".parent_asset")
            parameter_names = set()
            for kind in PARAMETER_KINDS:
                params = material[kind + "_parameters"]
                require(isinstance(params, dict) and len(params) <= 64, where + ": at most 64 parameters per type are supported")
                for name, value in params.items():
                    _text(name, "parameter name", 128)
                    require(name == name.strip() and name.casefold() != "none", "parameter name has padding or is NAME_None")
                    require(name.casefold() not in parameter_names, "duplicate case-insensitive parameter name or ambiguous parameter type: " + name)
                    parameter_names.add(name.casefold())
                    if kind == "scalar":
                        _number(value, name, -1e6, 1e6)
                    elif kind == "vector":
                        _vector(value, name, 4, 0, 1)
                    else:
                        object_path(value, name)
        material_count += len(actor["materials"])
        meta = actor["metadata"]
        require(isinstance(meta, dict), where + ".metadata must be an object")
        require(meta.get("detail_tier") in ("priority", "background_candidate"), "unsupported detail_tier")
        for key in ("building_id", "group_id", "variation_id"):
            _id(meta.get(key), where + ".metadata." + key)
        provenance = meta.get("provenance")
        require(isinstance(provenance, dict) and provenance.get("kind") in ("observed", "derived", "assumed", "authored"), "invalid provenance kind")
        _text(provenance.get("source"), "provenance.source", 4096)
    require(material_count <= MAX_MATERIAL_INSTANCES, "candidate exceeds 20000 material instances")


def material_name(project_id, actor, material):
    readable = re.sub(r"[^A-Za-z0-9_]", "_", actor["id"])[:32]
    identity = [project_id, actor["id"], actor["slot_id"], material]
    return "MI_" + readable + "_s" + str(material["slot_index"]) + "_" + digest(identity)[:24]


def operation_tag(doc):
    return "BJW.Operation." + doc["operation_id"]


def actor_tags(doc, actor):
    meta = actor["metadata"]
    return ["BJW.Managed", operation_tag(doc), "BJW.Project." + doc["project_id"],
            "BJW.Actor." + actor["id"], "BJW.Slot." + actor["slot_id"],
            "BJW.Tier." + meta["detail_tier"], "BJW.Building." + meta["building_id"],
            "BJW.Group." + meta["group_id"], "BJW.Variation." + meta["variation_id"]]


def make_plan(doc, namespace):
    validate_manifest(doc)
    validate_namespace(namespace)
    materials, actors, names = [], [], set()
    for actor in sorted(doc["actors"], key=lambda item: item["id"]):
        bindings = []
        for material in sorted(actor["materials"], key=lambda item: item["slot_index"]):
            name = material_name(doc["project_id"], actor, material)
            require(name.casefold() not in names, "generated material name collision")
            names.add(name.casefold())
            path = namespace + "/" + name + "." + name
            require(len(path) <= 240, "candidate asset path exceeds 240 characters; use a shorter namespace")
            entry = {"name": name, "asset_path": path, "actor_id": actor["id"], "material": material}
            materials.append(entry)
            bindings.append({"slot_index": material["slot_index"], "asset_path": path})
        actors.append({"id": actor["id"], "label": "BJW_" + actor["id"], "tags": actor_tags(doc, actor),
                       "mesh_asset": object_path(actor["mesh_asset"]), "location_cm": actor["location_cm"],
                       "rotation_deg": actor["rotation_deg"], "scale": actor["scale"], "materials": bindings,
                       "metadata": actor["metadata"]})
    return {"namespace": namespace, "materials": materials, "actors": actors}


def _components(value, fields):
    return [float(getattr(value, field)) for field in fields]


def _close_values(actual, wanted, rel_tol=1e-6, abs_tol=1e-5):
    return len(actual) == len(wanted) and all(math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol) for a, b in zip(actual, wanted))


class UnrealAdapter:
    """Only these explicit methods interact with Unreal. No generic property patcher."""
    def __init__(self, module, evidence_kind="real_editor"):
        self.u = module
        self.evidence_kind = evidence_kind
        self.assets = {}

    def capabilities(self):
        self.checked_capabilities = []
        methods = {
            "SystemLibrary": ("get_engine_version",),
            "Paths": ("project_content_dir", "convert_relative_path_to_full"),
            "EditorAssetLibrary": ("does_directory_exist", "does_directory_have_assets", "does_asset_exist", "load_asset", "set_metadata_tag"),
            "AssetToolsHelpers": ("get_asset_tools",),
            "AssetTools": ("create_asset",),
            "EditorActorSubsystem": ("get_all_level_actors", "spawn_actor_from_class"),
            "LevelEditorSubsystem": ("get_current_level", "is_in_play_in_editor"),
            "UnrealEditorSubsystem": ("get_editor_world",),
            "EditorLevelUtils": ("get_levels",),
            "MaterialInterface": ("get_base_material",),
            "StaticMeshComponent": ("set_static_mesh", "set_material", "get_material"),
            "StaticMeshActor": ("get_actor_location", "get_actor_rotation", "get_actor_scale3d", "set_actor_scale3d", "set_actor_label", "get_level"),
            "Rotator": ("quaternion",),
            "MaterialEditingLibrary": ("set_material_instance_parent", "update_material_instance",
                "get_scalar_parameter_names", "get_vector_parameter_names", "get_texture_parameter_names",
                "get_scalar_parameter_source", "get_vector_parameter_source", "get_texture_parameter_source",
                "get_material_default_texture_parameter_value",
                "get_material_instance_scalar_parameter_value", "get_material_instance_vector_parameter_value", "get_material_instance_texture_parameter_value",
                "set_material_instance_scalar_parameter_value", "set_material_instance_vector_parameter_value", "set_material_instance_texture_parameter_value"),
        }
        for symbol in ("get_editor_subsystem", "StaticMesh", "Material", "MaterialInstanceConstant", "Texture2D", "MaterialInstanceConstantFactoryNew", "Vector", "LinearColor", "Name", "MaterialDomain", "MaterialParameterAssociation"):
            require(hasattr(self.u, symbol), "Unreal capability missing: " + symbol)
            self.checked_capabilities.append(symbol)
        for owner, required in methods.items():
            cls = getattr(self.u, owner, None)
            for name in required:
                require(callable(getattr(cls, name, None)), "Unreal capability missing: " + owner + "." + name)
                self.checked_capabilities.append(owner + "." + name)
        require(hasattr(self.u.MaterialParameterAssociation, "GLOBAL_PARAMETER"), "global parameter association unavailable")
        require(hasattr(self.u.MaterialDomain, "MD_SURFACE"), "surface material domain unavailable")
        self.eal = self.u.EditorAssetLibrary
        self.mel = self.u.MaterialEditingLibrary
        self.actor_system = self.u.get_editor_subsystem(self.u.EditorActorSubsystem)
        self.level_system = self.u.get_editor_subsystem(self.u.LevelEditorSubsystem)
        self.editor_system = self.u.get_editor_subsystem(self.u.UnrealEditorSubsystem)
        self.asset_tools = self.u.AssetToolsHelpers.get_asset_tools()
        require(all(x is not None for x in (self.actor_system, self.level_system, self.editor_system, self.asset_tools)), "required Editor subsystem unavailable")

    def load(self, path, expected_type):
        path = object_path(path)
        if path not in self.assets:
            require(self.eal.does_asset_exist(path), "asset does not exist: " + path)
            self.assets[path] = self.eal.load_asset(path)
        asset = self.assets[path]
        require(isinstance(asset, expected_type), "wrong asset type or failed load: " + path)
        require(asset.get_path_name().casefold() == path.casefold(), "redirected/renamed asset is unsupported: " + path)
        return asset

    def namespace_unused(self, namespace):
        require(not self.eal.does_directory_exist(namespace) and not self.eal.does_directory_have_assets(namespace, recursive=True),
                "candidate namespace already exists: " + namespace)
        require(not self.eal.does_asset_exist(namespace), "candidate namespace collides with an asset: " + namespace)
        content = Path(self.u.Paths.convert_relative_path_to_full(self.u.Paths.project_content_dir()))
        require(content.is_dir(), "project Content directory is unavailable")
        candidate = content.joinpath(*namespace.removeprefix("/Game/").split("/"))
        require(not candidate.exists() and not candidate.is_symlink(), "candidate namespace exists on disk: " + namespace)
        return str(content.resolve())

    def context(self, expected_level):
        require(not self.level_system.is_in_play_in_editor(), "stop Play/Simulate In Editor before running the adapter")
        world = self.editor_system.get_editor_world()
        level = self.level_system.get_current_level()
        require(world is not None and level is not None, "no current Editor world/level")
        level_path = level.get_path_name()
        require(level_path == expected_level, "current level differs from --expected-level: " + level_path)
        require(level_path == world.get_path_name() + ":PersistentLevel", "only the current world's persistent level is supported")
        require(world.get_world_settings().get_editor_property("world_partition") is None, "World Partition is unsupported by this adapter")
        levels = list(self.u.EditorLevelUtils.get_levels(world))
        require(len(levels) == 1 and levels[0] == level, "multiple loaded levels are unsupported; use a standalone review map")
        return {"world": world.get_path_name(), "level": level_path}

    def reject_actor_collisions(self, doc):
        op = operation_tag(doc).casefold()
        project = ("BJW.Project." + doc["project_id"]).casefold()
        desired_ids = {("BJW.Actor." + actor["id"]).casefold() for actor in doc["actors"]}
        existing = list(self.actor_system.get_all_level_actors())
        for actor in existing:
            tags = {str(tag).casefold() for tag in actor.get_editor_property("tags")}
            require(op not in tags, "operation ID already occurs on a loaded actor: " + actor.get_path_name())
            require(not (project in tags and tags.intersection(desired_ids)), "managed actor ID already occurs in this project: " + actor.get_path_name())
        return len(existing)

    def texture_signature(self, texture):
        require(isinstance(texture, self.u.Texture2D), "only Texture2D parameters with an existing Texture2D default are supported")
        require(not texture.get_editor_property("virtual_texture_streaming"), "virtual textures are unsupported")
        return {"srgb": bool(texture.get_editor_property("srgb")),
                "compression_settings": str(texture.get_editor_property("compression_settings")),
                "virtual_texture_streaming": False}

    def preflight(self, doc, plan, expected_level):
        self.capabilities()
        version = str(self.u.SystemLibrary.get_engine_version())
        match = re.match(r"(\d+)\.(\d+)\.", version)
        require(match is not None and int(match[1]) == 5 and int(match[2]) >= 4,
                "adapter requires Unreal Editor 5.4+ within major 5, plus every checked API; version is " + version)
        context = self.context(expected_level)
        content = self.namespace_unused(plan["namespace"])
        loaded_count = self.reject_actor_collisions(doc)
        observations = {"meshes": {}, "parents": {}, "textures": {}}
        for actor in doc["actors"]:
            mesh = self.load(actor["mesh_asset"], self.u.StaticMesh)
            slots = list(mesh.get_editor_property("static_materials"))
            observations["meshes"][mesh.get_path_name()] = {"material_slot_count": len(slots)}
            for material in actor["materials"]:
                require(material["slot_index"] < len(slots), "material slot outside supplied mesh: " + actor["id"])
                parent = self.load(material["parent_asset"], (self.u.Material, self.u.MaterialInstanceConstant))
                base = parent.get_base_material()
                require(isinstance(base, self.u.Material), "parent has no usable base Material")
                require(base.get_editor_property("material_domain") == self.u.MaterialDomain.MD_SURFACE, "only Surface materials are supported")
                require(not base.get_editor_property("use_material_attributes"), "material attributes/layers are unsupported; supply a flat global-parameter parent")
                inventories = {kind: [str(name) for name in getattr(self.mel, "get_" + kind + "_parameter_names")(parent)] for kind in PARAMETER_KINDS}
                parent_evidence = {"base_material": base.get_path_name(), "parameters": {kind: sorted(names) for kind, names in inventories.items()}, "sources": {}}
                for kind in PARAMETER_KINDS:
                    for name, value in material[kind + "_parameters"].items():
                        require(inventories[kind].count(name) == 1 and sum(n.casefold() == name.casefold() for n in inventories[kind]) == 1,
                                "missing, ambiguous, or wrong-type parameter: " + name)
                        require(all(name.casefold() not in {n.casefold() for n in inventories[other]} for other in PARAMETER_KINDS if other != kind), "parameter exists under multiple types: " + name)
                        source = getattr(self.mel, "get_" + kind + "_parameter_source")(parent, name)
                        require(source is not None, "global parameter source cannot be resolved: " + name)
                        # The API returns SoftObjectPath or None. Do not hash its
                        # wrapper repr, which can contain a transient memory address.
                        parent_evidence["sources"][name] = {"resolved": True}
                        if kind == "texture":
                            texture = self.load(value, self.u.Texture2D)
                            if isinstance(parent, self.u.MaterialInstanceConstant):
                                default = self.mel.get_material_instance_texture_parameter_value(parent, name, association=self.u.MaterialParameterAssociation.GLOBAL_PARAMETER)
                            else:
                                default = self.mel.get_material_default_texture_parameter_value(parent, name)
                            expected = self.texture_signature(default)
                            actual = self.texture_signature(texture)
                            require(actual == expected, "texture sRGB/compression flags differ from the parent parameter default: " + name)
                            observations["textures"][object_path(value)] = {"settings": actual, "parent_default": default.get_path_name()}
                old = observations["parents"].setdefault(parent.get_path_name(), parent_evidence)
                old["sources"].update(parent_evidence["sources"])
        for material in plan["materials"]:
            require(not self.eal.does_asset_exist(material["asset_path"]), "candidate asset already exists: " + material["asset_path"])
        # Struct construction is read-only and verifies the exact axis/argument API.
        for actor in plan["actors"]:
            self.vector(actor["location_cm"])
            self.vector(actor["scale"])
            self.rotation(actor["rotation_deg"]).quaternion()
        binding = {"engine_version": version, "project_content_dir": content, "context": context,
                   "manifest_digest": digest(doc), "plan_digest": digest(plan), "observations": observations}
        return {"status": "pass", "evidence_kind": self.evidence_kind, "engine_version": version,
                "capabilities_checked": sorted(self.checked_capabilities),
                "context": context, "loaded_actor_count": loaded_count, "observations": observations,
                "binding_sha256": digest(binding), "scope": "current Editor world and loaded supplied assets"}

    def vector(self, values):
        return self.u.Vector(x=values[0], y=values[1], z=values[2])

    def rotation(self, values):
        # Rotator's positional order is roll,pitch,yaw; the contract is pitch,yaw,roll.
        return self.u.Rotator(pitch=values[0], yaw=values[1], roll=values[2])

    def apply(self, doc, plan, expected_level, journal, report):
        # A fresh preflight was just run by execute(); check context/collisions again
        # immediately before the first write. This is not an atomic editor transaction.
        self.context(expected_level)
        self.namespace_unused(plan["namespace"])
        self.reject_actor_collisions(doc)
        created_materials = {}
        for item in plan["materials"]:
            require(not self.eal.does_asset_exist(item["asset_path"]), "candidate path became occupied: " + item["asset_path"])
            report["mutation_attempted"] = True
            journal.record("attempt_create_material", asset_path=item["asset_path"])
            instance = self.asset_tools.create_asset(item["name"], plan["namespace"], self.u.MaterialInstanceConstant, self.u.MaterialInstanceConstantFactoryNew())
            require(instance is not None, "material creation returned no object: " + item["asset_path"])
            state = {"asset_path": instance.get_path_name(), "status": "created_unsaved"}
            report["changes"]["materials"].append(state)
            journal.record("created_material", **state)
            require(isinstance(instance, self.u.MaterialInstanceConstant) and instance.get_path_name() == item["asset_path"], "factory returned an unexpected candidate object")
            material = item["material"]
            parent = self.assets[object_path(material["parent_asset"])]
            self.mel.set_material_instance_parent(instance, parent)
            require(instance.get_editor_property("parent") == parent, "material parent assignment did not persist")
            for kind in PARAMETER_KINDS:
                setter = getattr(self.mel, "set_material_instance_" + kind + "_parameter_value")
                getter = getattr(self.mel, "get_material_instance_" + kind + "_parameter_value")
                for name, value in sorted(material[kind + "_parameters"].items()):
                    engine_value = value
                    if kind == "vector":
                        engine_value = self.u.LinearColor(r=value[0], g=value[1], b=value[2], a=value[3])
                    elif kind == "texture":
                        engine_value = self.assets[object_path(value)]
                    require(setter(instance, name, engine_value, association=self.u.MaterialParameterAssociation.GLOBAL_PARAMETER) is True,
                            "material setter rejected " + kind + " parameter " + name)
                    observed = getter(instance, name, association=self.u.MaterialParameterAssociation.GLOBAL_PARAMETER)
                    if kind == "scalar":
                        good = _close_values([float(observed)], [value])
                    elif kind == "vector":
                        good = _close_values(_components(observed, "rgba"), value)
                    else:
                        good = observed == engine_value
                    require(good, "material parameter readback failed: " + name)
            self.mel.update_material_instance(instance)
            for key, value in {"BJW.Operation": doc["operation_id"], "BJW.Project": doc["project_id"], "BJW.Actor": item["actor_id"], "BJW.InputSHA256": doc["input_sha256"], "BJW.ManifestDigest": digest(doc), "BJW.Seed": str(doc["seed"])}.items():
                self.eal.set_metadata_tag(instance, key, value)
            state["status"] = "configured_unsaved"
            journal.record("configured_material", **state)
            created_materials[item["asset_path"]] = instance
        for item in plan["actors"]:
            self.context(expected_level)
            report["mutation_attempted"] = True
            journal.record("attempt_spawn_actor", actor_id=item["id"], label=item["label"], tags=item["tags"])
            actor = self.actor_system.spawn_actor_from_class(self.u.StaticMeshActor, self.vector(item["location_cm"]), self.rotation(item["rotation_deg"]), transient=False)
            require(actor is not None, "actor spawn returned no object: " + item["id"])
            state = {"actor_id": item["id"], "actor_path": actor.get_path_name(), "status": "spawned_unsaved"}
            report["changes"]["actors"].append(state)
            journal.record("spawned_actor", **state)
            require(isinstance(actor, self.u.StaticMeshActor), "spawn returned an unexpected actor class")
            actor.set_editor_property("tags", [self.u.Name(tag) for tag in item["tags"]])
            actor.set_actor_label(item["label"])
            component = actor.get_editor_property("static_mesh_component")
            require(isinstance(component, self.u.StaticMeshComponent), "actor has no StaticMeshComponent")
            mesh = self.assets[item["mesh_asset"]]
            require(component.set_static_mesh(mesh) is True, "mesh assignment failed: " + item["id"])
            actor.set_actor_scale3d(self.vector(item["scale"]))
            for binding in item["materials"]:
                instance = created_materials[binding["asset_path"]]
                component.set_material(binding["slot_index"], instance)
                require(component.get_material(binding["slot_index"]) == instance, "actor material readback failed")
            require(component.get_editor_property("static_mesh") == mesh, "actor mesh readback failed")
            require(actor.get_level().get_path_name() == expected_level, "actor spawned into unexpected level")
            require(set(item["tags"]).issubset({str(tag) for tag in actor.get_editor_property("tags")}), "actor tag readback failed")
            require(_close_values(_components(actor.get_actor_location(), "xyz"), item["location_cm"], rel_tol=0, abs_tol=0.01), "actor location readback failed")
            require(_close_values(_components(actor.get_actor_scale3d(), "xyz"), item["scale"]), "actor scale readback failed")
            wanted = _components(self.rotation(item["rotation_deg"]).quaternion(), "xyzw")
            observed = _components(actor.get_actor_rotation().quaternion(), "xyzw")
            require(_close_values(observed, wanted) or _close_values(observed, [-v for v in wanted]), "actor rotation readback failed")
            state["status"] = "configured_unsaved"
            journal.record("configured_actor", **state)
        journal.record("application_complete_unreviewed", actor_count=len(plan["actors"]), material_count=len(plan["materials"]))


class Journal:
    """Append and fsync intentions/results; a killed process may omit the last result."""
    def __init__(self, path):
        self.path = str(path)
        self.handle = Path(path).open("x", encoding="utf-8")
        self.sequence = 0

    def record(self, event, **data):
        self.sequence += 1
        self.handle.write(canonical({"sequence": self.sequence, "time_utc": utc_now(), "event": event, **data}) + "\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())

    def close(self):
        self.handle.close()


def _write_report(handle, report):
    handle.seek(0)
    json.dump(report, handle, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False)
    handle.write("\n")
    handle.truncate()
    handle.flush()
    os.fsync(handle.fileno())


def execute(args, unreal_module=None):
    """Injected engines are labelled mock_contract, even if they emulate unreal."""
    report = {"schema_version": "1.0", "tool": "unreal_detail_apply", "tool_version": VERSION,
              "mode": args.mode, "status": "preparing", "started_utc": utc_now(),
              "run": {"status": "running"}, "check": {"status": "unverified"},
              "stage": {"readiness": "unverified"}, "engine": {"status": "not_run"},
              "mutation_attempted": False, "changes": {"materials": [], "actors": []},
              "limitations": LIMITATIONS, "rollback_performed": False}
    path = Path(args.report).resolve()
    require(path.suffix.lower() == ".json", "--report must end in .json")
    require(path != Path(args.manifest).resolve(), "report must differ from manifest")
    path.parent.mkdir(parents=True, exist_ok=True)
    journal = None
    # Exclusive create preserves previous evidence and rejects accidental reruns.
    with path.open("x", encoding="utf-8") as handle:
        _write_report(handle, report)
        try:
            doc, manifest_sha256 = load_json(args.manifest)
            plan = make_plan(doc, args.namespace)
            report.update({"project_id": doc["project_id"], "operation_id": doc["operation_id"],
                           "input_sha256": doc["input_sha256"], "manifest_file_sha256": manifest_sha256,
                           "namespace": args.namespace, "plan": plan})
            report["check"] = {"status": "pass", "scope": "manifest_contract_only"}
            if args.mode == "validate_only":
                report["status"] = "contract_valid"
            else:
                require(isinstance(args.expected_level, str) and args.expected_level.endswith(":PersistentLevel"), "engine modes require --expected-level with the full persistent-level object path")
                object_path(args.expected_level.removesuffix(":PersistentLevel"), "expected level")
                if unreal_module is None:
                    try:
                        import unreal as unreal_module
                    except ImportError as exc:
                        raise AdapterError("Unreal Editor Python is unavailable; only --validate-only can run in this host") from exc
                    evidence_kind = "real_editor"
                else:
                    evidence_kind = "mock_contract"
                adapter = UnrealAdapter(unreal_module, evidence_kind)
                report["engine"] = {"status": "checking", "evidence_kind": evidence_kind}
                live = adapter.preflight(doc, plan, args.expected_level)
                report["engine"] = live
                report["check"] = {"status": "pass", "scope": "editor_api_preflight" if evidence_kind == "real_editor" else "mock_contract_preflight"}
                if args.mode == "dry_run":
                    report["status"] = "preflight_pass"
                else:
                    require(args.preflight_report, "--apply requires --preflight-report from a prior --dry-run")
                    prior, _ = load_json(args.preflight_report)
                    require(prior.get("tool") == "unreal_detail_apply" and prior.get("tool_version") == VERSION and prior.get("mode") == "dry_run" and prior.get("status") == "preflight_pass", "preflight report is not a matching adapter dry-run")
                    require(prior.get("manifest_file_sha256") == manifest_sha256 and prior.get("namespace") == args.namespace, "manifest bytes or namespace differ from reviewed preflight")
                    require(prior.get("engine", {}).get("evidence_kind") == evidence_kind and prior.get("engine", {}).get("binding_sha256") == live["binding_sha256"], "fresh Editor checks differ from prior preflight; review a new dry-run")
                    # The prior JSON is not authority: the live preflight above always runs.
                    journal = Journal(str(path) + ".journal.jsonl")
                    report["journal_path"] = journal.path
                    journal.record("application_started", operation_id=doc["operation_id"], manifest_file_sha256=manifest_sha256, namespace=args.namespace, expected_level=args.expected_level, evidence_kind=evidence_kind)
                    report["status"] = "applying"
                    _write_report(handle, report)
                    adapter.apply(doc, plan, args.expected_level, journal, report)
                    report["status"] = "applied_unreviewed"
                    report["check"] = {"status": "pass", "scope": "editor_property_readback" if evidence_kind == "real_editor" else "mock_contract_readback"}
            report["run"]["status"] = "completed"
            exit_code = 0
        except (Exception, KeyboardInterrupt) as exc:
            report["status"] = "partial_failure" if report["mutation_attempted"] else "blocked"
            report["run"]["status"] = report["status"]
            report["check"] = {"status": "fail", "scope": "adapter_execution"}
            report["error"] = {"type": type(exc).__name__, "message": str(exc)}
            if report["engine"]["status"] == "checking":
                report["engine"]["status"] = "preflight_failed"
            if journal is not None:
                try:
                    journal.record("application_failed", status=report["status"], error=report["error"])
                except Exception as journal_error:
                    report["journal_error"] = str(journal_error)
            exit_code = 3 if report["mutation_attempted"] else 2
        finally:
            report["finished_utc"] = utc_now()
            try:
                _write_report(handle, report)
            except Exception as output_error:
                # Do not misreport a completed/partial scene mutation as a clean
                # preflight block just because its final evidence could not save.
                report["status"] = "partial_failure" if report["mutation_attempted"] else "blocked"
                report["run"]["status"] = report["status"]
                report["check"] = {"status": "fail", "scope": "report_persistence"}
                report["error"] = {"type": type(output_error).__name__, "message": "Final report could not be persisted: " + str(output_error)}
                exit_code = 3 if report["mutation_attempted"] else 2
                if journal is not None:
                    try:
                        journal.record("report_persistence_failed", error=report["error"])
                    except Exception:
                        pass
            finally:
                if journal is not None:
                    journal.close()
    return exit_code, report


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--manifest", required=True, help="detail_manifest output or schema-valid JSON from another producer")
    result.add_argument("--namespace", required=True, help="new unused /Game/... candidate folder")
    result.add_argument("--report", required=True, help="new .json report path; existing evidence is never overwritten")
    result.add_argument("--expected-level", help="exact current persistent-level path, e.g. /Game/Maps/Review.Review:PersistentLevel")
    result.add_argument("--preflight-report", help="prior matching dry-run; apply also reruns all live checks")
    modes = result.add_mutually_exclusive_group(required=True)
    modes.add_argument("--validate-only", dest="mode", action="store_const", const="validate_only")
    modes.add_argument("--dry-run", dest="mode", action="store_const", const="dry_run")
    modes.add_argument("--apply", dest="mode", action="store_const", const="apply")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        code, report = execute(args)
        print(canonical({"status": report["status"], "report": str(Path(args.report).resolve()),
                         "stage_readiness": "unverified", "error": report.get("error")}))
        return code
    except Exception as exc:
        # An unexpected I/O/close failure can escape after scene writes. Without
        # a retained result, do not claim either no mutation or successful apply.
        print(canonical({"status": "result_unavailable", "error": str(exc),
                         "stage_readiness": "unverified",
                         "recovery": "Inspect any report, journal, and current Editor state before retrying."}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
