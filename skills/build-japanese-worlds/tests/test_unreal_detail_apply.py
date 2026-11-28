"""Host contract and fake-API tests only. These are NOT Unreal Engine tests."""
from __future__ import annotations

import copy
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "unreal_detail_apply.py"
spec = importlib.util.spec_from_file_location("unreal_detail_apply", SCRIPT)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


def manifest():
    return {
        "schema_version": "1.0", "project_id": "OsakaStudy", "coordinate_system": "unreal_world_cm",
        "input_sha256": "a" * 64, "seed": 17, "operation_id": "DetailReview001",
        "run": {"status": "completed"}, "check": {"status": "pass"},
        "actors": [{
            "id": "detail_0123456789abcdef01234567", "slot_id": "Window007", "kind": "static_mesh",
            "mesh_asset": "/Game/Kit/SM_Window", "location_cm": [120, -50, 300],
            "rotation_deg": [20, 30, 40], "scale": [1, 1.2, 0.8],
            "materials": [{"slot_index": 0, "parent_asset": "/Game/Kit/M_Facade",
                           "scalar_parameters": {"Weather Amount": 0.35},
                           "vector_parameters": {"Tint": [0.4, 0.3, 0.25, 1]},
                           "texture_parameters": {"Base Color": "/Game/Kit/T_Plaster"}}],
            "metadata": {"detail_tier": "priority", "building_id": "BuildingA", "group_id": "Windows",
                         "variation_id": "WindowClosed", "semantic_kind": "window_proxy",
                         "visibility": {"status": "unknown"},
                         "provenance": {"kind": "authored", "source": "synthetic adapter test fixture"}},
        }],
    }


def fake_unreal(content):
    """A small API contract double, not an Unreal compatibility simulator."""
    env = types.SimpleNamespace(assets={}, directories=set(), actors=[], actions=[],
                                fail_setter=False, fail_spawn=False, fail_mesh=False,
                                bad_readback=False, version="5.7.0-test-double", pie=False)

    class Object:
        def __init__(self, path="", **props):
            self.path, self.props = path, props

        def get_path_name(self):
            return self.path

        def get_editor_property(self, key):
            return self.props[key]

        def set_editor_property(self, key, value):
            self.props[key] = value
            env.actions.append(("set_property", self.path, key))

    class Vector:
        def __init__(self, x=0, y=0, z=0):
            self.x, self.y, self.z = x, y, z

    class Rotator:
        def __init__(self, roll=0, pitch=0, yaw=0):
            self.pitch, self.yaw, self.roll = pitch, yaw, roll

        def quaternion(self):
            r, p, y = [math.radians(a) / 2 for a in (self.roll, self.pitch, self.yaw)]
            cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
            return types.SimpleNamespace(x=sr * cp * cy - cr * sp * sy, y=cr * sp * cy + sr * cp * sy,
                                         z=cr * cp * sy - sr * sp * cy, w=cr * cp * cy + sr * sp * sy)

    class LinearColor:
        def __init__(self, r=0, g=0, b=0, a=1):
            self.r, self.g, self.b, self.a = r, g, b, a

    class StaticMesh(Object):
        pass

    class Texture2D(Object):
        pass

    class MaterialInterface(Object):
        def get_base_material(self):
            return self if isinstance(self, Material) else self.props["parent"].get_base_material()

    class Material(MaterialInterface):
        pass

    class MaterialInstanceConstant(MaterialInterface):
        pass

    class StaticMeshComponent(Object):
        def __init__(self, path):
            super().__init__(path, static_mesh=None)
            self.materials = {}

        def set_static_mesh(self, mesh):
            env.actions.append(("set_mesh", self.path))
            if env.fail_mesh:
                return False
            self.props["static_mesh"] = mesh
            return True

        def set_material(self, index, material):
            env.actions.append(("set_material", self.path, index))
            self.materials[index] = material

        def get_material(self, index):
            return self.materials.get(index)

    class StaticMeshActor(Object):
        def __init__(self, path, location, rotation):
            super().__init__(path, tags=[], static_mesh_component=StaticMeshComponent(path + ".StaticMeshComponent"))
            self.location, self.rotation, self.scale = location, rotation, Vector(1, 1, 1)

        def get_actor_location(self):
            return Vector(999, 0, 0) if env.bad_readback else self.location

        def get_actor_rotation(self):
            return self.rotation

        def get_actor_scale3d(self):
            return self.scale

        def set_actor_scale3d(self, scale):
            self.scale = scale
            env.actions.append(("set_scale", self.path))

        def set_actor_label(self, label):
            self.props["label"] = label
            env.actions.append(("set_label", self.path))

        def get_level(self):
            return env.level

    class EditorActorSubsystem:
        def get_all_level_actors(self):
            return list(env.actors)

        def spawn_actor_from_class(self, actor_class, location, rotation, transient=False):
            env.actions.append(("spawn", actor_class.__name__, transient))
            if env.fail_spawn:
                return None
            actor = actor_class(env.level.path + ".Actor" + str(len(env.actors)), location, rotation)
            env.actors.append(actor)
            return actor

    class LevelEditorSubsystem:
        def get_current_level(self):
            return env.level

        def is_in_play_in_editor(self):
            return env.pie

    class UnrealEditorSubsystem:
        def get_editor_world(self):
            return env.world

    class EditorLevelUtils:
        @staticmethod
        def get_levels(world):
            return env.levels

    class AssetTools:
        def create_asset(self, name, package_path, asset_class, factory):
            path = package_path + "/" + name + "." + name
            env.actions.append(("create_material", path))
            obj = asset_class(path, parent=None)
            obj.values = {kind: {} for kind in adapter.PARAMETER_KINDS}
            env.assets[path] = obj
            env.directories.add(package_path)
            return obj

    class EditorAssetLibrary:
        @staticmethod
        def does_directory_exist(path):
            return path in env.directories

        @staticmethod
        def does_directory_have_assets(path, recursive=True):
            return any(p.startswith(path + "/") for p in env.assets)

        @staticmethod
        def does_asset_exist(path):
            return path in env.assets or path + "." + path.rsplit("/", 1)[-1] in env.assets

        @staticmethod
        def load_asset(path):
            return env.assets.get(path)

        @staticmethod
        def set_metadata_tag(obj, key, value):
            obj.props.setdefault("metadata", {})[key] = value
            env.actions.append(("metadata", obj.path, key))

    class MaterialEditingLibrary:
        @staticmethod
        def set_material_instance_parent(instance, parent):
            env.actions.append(("set_parent", instance.path))
            instance.props["parent"] = parent

        @staticmethod
        def update_material_instance(instance):
            env.actions.append(("update_material", instance.path))

        @staticmethod
        def get_material_default_texture_parameter_value(parent, name):
            return parent.defaults[name]

    def parameter_names(kind):
        return staticmethod(lambda parent: list(parent.get_base_material().names[kind]))

    def parameter_source(kind):
        return staticmethod(lambda parent, name: object() if name in parent.get_base_material().names[kind] else None)

    def setter(kind):
        def set_value(instance, name, value, association=None):
            env.actions.append(("set_parameter", instance.path, name))
            if env.fail_setter:
                return False
            instance.values[kind][name] = value
            return True
        return staticmethod(set_value)

    def getter(kind):
        def get_value(instance, name, association=None):
            if name in instance.values[kind]:
                return instance.values[kind][name]
            return instance.get_base_material().defaults[name]
        return staticmethod(get_value)

    for kind in adapter.PARAMETER_KINDS:
        setattr(MaterialEditingLibrary, "get_" + kind + "_parameter_names", parameter_names(kind))
        setattr(MaterialEditingLibrary, "get_" + kind + "_parameter_source", parameter_source(kind))
        setattr(MaterialEditingLibrary, "set_material_instance_" + kind + "_parameter_value", setter(kind))
        setattr(MaterialEditingLibrary, "get_material_instance_" + kind + "_parameter_value", getter(kind))
    env.level = Object("/Game/Maps/Review.Review:PersistentLevel")
    env.levels = [env.level]
    env.settings = Object(world_partition=None)
    env.world = Object("/Game/Maps/Review.Review")
    env.world.get_world_settings = lambda: env.settings
    mesh = StaticMesh("/Game/Kit/SM_Window.SM_Window", static_materials=[object()])
    texture = Texture2D("/Game/Kit/T_Plaster.T_Plaster", srgb=True, compression_settings="DEFAULT", virtual_texture_streaming=False)
    parent = Material("/Game/Kit/M_Facade.M_Facade", material_domain="SURFACE", use_material_attributes=False)
    parent.names = {"scalar": ["Weather Amount"], "vector": ["Tint"], "texture": ["Base Color"]}
    parent.defaults = {"Base Color": texture}
    for obj in (mesh, texture, parent):
        env.assets[obj.path] = obj
    env.parent = parent
    env.texture = texture
    classes = {name: value for name, value in locals().copy().items() if isinstance(value, type)}
    u = types.SimpleNamespace(**classes)
    u.SystemLibrary = types.SimpleNamespace(get_engine_version=lambda: env.version)
    u.Paths = types.SimpleNamespace(project_content_dir=lambda: str(content), convert_relative_path_to_full=lambda p: str(Path(p).resolve()))
    u.MaterialInstanceConstantFactoryNew = type("MaterialInstanceConstantFactoryNew", (), {})
    u.MaterialParameterAssociation = types.SimpleNamespace(GLOBAL_PARAMETER="GLOBAL")
    u.MaterialDomain = types.SimpleNamespace(MD_SURFACE="SURFACE")
    u.Name = str
    u.get_editor_subsystem = lambda cls: cls()
    u.AssetToolsHelpers = types.SimpleNamespace(get_asset_tools=lambda: AssetTools())
    u.env = env
    return u


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.content = self.root / "Content"
        self.content.mkdir()
        self.u = fake_unreal(self.content)
        self.doc = manifest()
        self.manifest_path = self.root / "manifest.json"
        self.write_manifest()
        self.counter = 0

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self):
        self.manifest_path.write_text(json.dumps(self.doc), encoding="utf-8")

    def args(self, mode, preflight=None):
        self.counter += 1
        values = ["--manifest", str(self.manifest_path), "--namespace", "/Game/DetailCandidates/Run001",
                  "--report", str(self.root / ("report" + str(self.counter) + ".json")),
                  "--expected-level", self.u.env.level.path, "--" + mode]
        if preflight is not None:
            values += ["--preflight-report", str(preflight)]
        return adapter.parser().parse_args(values)

    def dry_run(self):
        args = self.args("dry-run")
        code, report = adapter.execute(args, self.u)
        self.assertEqual(code, 0, report.get("error"))
        self.assertEqual(report["engine"]["evidence_kind"], "mock_contract")
        self.assertFalse(self.u.env.actions)
        return args.report, report

    def assert_preflight_blocked(self):
        code, report = adapter.execute(self.args("dry-run"), self.u)
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["mutation_attempted"])
        self.assertFalse(self.u.env.actions)
        return report

    def test_real_stdlib_cli_validation(self):
        args = self.args("validate-only")
        completed = subprocess.run([sys.executable, str(SCRIPT), "--manifest", args.manifest,
                                    "--namespace", args.namespace, "--report", args.report, "--validate-only"],
                                   capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
        report = json.loads(Path(args.report).read_text())
        self.assertEqual(report["status"], "contract_valid")
        self.assertEqual(report["engine"]["status"], "not_run")
        self.assertEqual(report["stage"]["readiness"], "unverified")

    def test_duplicate_json_key_rejected(self):
        self.manifest_path.write_text('{"schema_version":"1.0","schema_version":"1.0"}')
        code, report = adapter.execute(self.args("validate-only"))
        self.assertEqual(code, 2)
        self.assertIn("duplicate JSON key", report["error"]["message"])

    def test_forged_pass_does_not_approve_bad_contract(self):
        self.doc["actors"][0]["scale"][0] = 0
        self.write_manifest()
        code, report = adapter.execute(self.args("validate-only"))
        self.assertEqual(code, 2)
        self.assertEqual(report["check"]["status"], "fail")

    def test_namespace_and_asset_path_boundaries(self):
        for path in ("/Game", "/Engine/Temp", "/Game/../../Temp", "/Game/A/B.C", "/Game/A/"):
            with self.subTest(path=path), self.assertRaises(adapter.AdapterError):
                adapter.validate_namespace(path)
        for path in ("/Game/A.B", "Texture'/Game/A.A'", "/Game/A.A:Subobject", "/Game/A;exec"):
            with self.subTest(path=path), self.assertRaises(adapter.AdapterError):
                adapter.object_path(path)

    def test_casefold_parameter_and_id_collisions(self):
        self.doc["actors"][0]["materials"][0]["scalar_parameters"]["weather amount"] = 0.4
        with self.assertRaises(adapter.AdapterError):
            adapter.validate_manifest(self.doc)
        doc = manifest()
        other = copy.deepcopy(doc["actors"][0])
        other["id"] = other["id"].upper()
        other["slot_id"] = "Window008"
        doc["actors"].append(other)
        with self.assertRaises(adapter.AdapterError):
            adapter.validate_manifest(doc)

    def test_names_stable_under_order_and_sanitize_collisions(self):
        doc = manifest()
        first = doc["actors"][0]
        first["id"] = "Facade-A"
        second = copy.deepcopy(first)
        second["id"], second["slot_id"] = "Facade_A", "Window008"
        doc["actors"].append(second)
        a = adapter.make_plan(doc, "/Game/NewCandidate")
        doc["actors"].reverse()
        b = adapter.make_plan(doc, "/Game/NewCandidate")
        self.assertEqual(a, b)
        self.assertNotEqual(a["materials"][0]["name"], a["materials"][1]["name"])

    def test_preflight_is_read_only(self):
        _, report = self.dry_run()
        self.assertEqual(report["status"], "preflight_pass")
        self.assertFalse(report["changes"]["materials"])
        self.assertEqual(report["stage"]["readiness"], "unverified")

    def test_missing_asset_and_wrong_type_fail_before_mutation(self):
        path = "/Game/Kit/SM_Window.SM_Window"
        del self.u.env.assets[path]
        self.assert_preflight_blocked()
        self.u.env.assets[path] = self.u.Texture2D(path)
        self.assert_preflight_blocked()

    def test_bad_slot_fails_before_mutation(self):
        self.doc["actors"][0]["materials"][0]["slot_index"] = 1
        self.write_manifest()
        self.assert_preflight_blocked()

    def test_wrong_parameter_name_type_or_case_fails_before_mutation(self):
        for name in ("Missing", "Tint", "weather amount"):
            self.doc["actors"][0]["materials"][0]["scalar_parameters"] = {name: 0.2}
            self.write_manifest()
            self.assert_preflight_blocked()

    def test_layered_parent_fails_before_mutation(self):
        self.u.env.parent.props["use_material_attributes"] = True
        self.assert_preflight_blocked()

    def test_texture_type_and_data_settings_fail_before_mutation(self):
        default = self.u.Texture2D("/Game/Kit/T_Default.T_Default", srgb=False, compression_settings="DEFAULT", virtual_texture_streaming=False)
        self.u.env.parent.defaults["Base Color"] = default
        self.assert_preflight_blocked()
        self.u.env.parent.defaults["Base Color"] = None
        self.assert_preflight_blocked()

    def test_existing_namespace_fails_on_registry_and_disk(self):
        self.u.env.directories.add("/Game/DetailCandidates/Run001")
        self.assert_preflight_blocked()
        self.u.env.directories.clear()
        (self.content / "DetailCandidates" / "Run001").mkdir(parents=True)
        self.assert_preflight_blocked()

    def test_existing_operation_id_is_rejected(self):
        actor = self.u.StaticMeshActor("ExistingActor", self.u.Vector(), self.u.Rotator())
        actor.props["tags"] = [adapter.operation_tag(self.doc).lower()]
        self.u.env.actors.append(actor)
        self.assert_preflight_blocked()

    def test_world_partition_pie_and_wrong_version_rejected(self):
        self.u.env.settings.props["world_partition"] = object()
        self.assert_preflight_blocked()
        self.u.env.settings.props["world_partition"] = None
        self.u.env.pie = True
        self.assert_preflight_blocked()
        self.u.env.pie = False
        self.u.env.version = "4.27.2-test-double"
        self.assert_preflight_blocked()

    def test_missing_api_fails_before_mutation(self):
        self.u.MaterialEditingLibrary.get_scalar_parameter_names = None
        report = self.assert_preflight_blocked()
        self.assertIn("capability missing", report["error"]["message"])

    def test_apply_rechecks_engine_despite_prior_pass(self):
        previous, _ = self.dry_run()
        del self.u.env.assets["/Game/Kit/T_Plaster.T_Plaster"]
        code, report = adapter.execute(self.args("apply", previous), self.u)
        self.assertEqual(code, 2)
        self.assertFalse(report["mutation_attempted"])
        self.assertFalse(self.u.env.actions)

    def test_apply_rejects_stale_preflight_binding(self):
        previous, _ = self.dry_run()
        self.u.env.version = "5.7.1-test-double"
        code, report = adapter.execute(self.args("apply", previous), self.u)
        self.assertEqual(code, 2)
        self.assertIn("differ", report["error"]["message"])
        self.assertFalse(self.u.env.actions)

    def test_apply_requires_reviewed_preflight(self):
        code, report = adapter.execute(self.args("apply"), self.u)
        self.assertEqual(code, 2)
        self.assertFalse(self.u.env.actions)
        self.assertIn("requires --preflight-report", report["error"]["message"])

    def test_mock_apply_new_candidates_read_back_without_saving(self):
        previous, _ = self.dry_run()
        original_props = copy.deepcopy(self.u.env.parent.props)
        code, report = adapter.execute(self.args("apply", previous), self.u)
        self.assertEqual(code, 0, report.get("error"))
        self.assertEqual(report["status"], "applied_unreviewed")
        self.assertEqual(report["check"]["scope"], "mock_contract_readback")
        self.assertEqual(report["stage"]["readiness"], "unverified")
        self.assertEqual(self.u.env.parent.props, original_props)
        self.assertEqual(len(self.u.env.actors), 1)
        actor = self.u.env.actors[0]
        self.assertEqual((actor.rotation.pitch, actor.rotation.yaw, actor.rotation.roll), (20, 30, 40))
        self.assertIn(adapter.operation_tag(self.doc), actor.props["tags"])
        self.assertFalse(any("save" in action[0] or "delete" in action[0] for action in self.u.env.actions))
        lines = [json.loads(line) for line in Path(report["journal_path"]).read_text().splitlines()]
        self.assertEqual(lines[-1]["event"], "application_complete_unreviewed")
        self.assertEqual(lines[1]["event"], "attempt_create_material")

    def test_setter_failure_retains_partial_material_journal(self):
        previous, _ = self.dry_run()
        self.u.env.fail_setter = True
        code, report = adapter.execute(self.args("apply", previous), self.u)
        self.assertEqual(code, 3)
        self.assertEqual(report["status"], "partial_failure")
        self.assertFalse(report["rollback_performed"])
        self.assertEqual(len(report["changes"]["materials"]), 1)
        self.assertFalse(self.u.env.actors)
        self.assertIn("application_failed", Path(report["journal_path"]).read_text())

    def test_spawn_and_property_failures_are_partial(self):
        for failure in ("fail_spawn", "fail_mesh", "bad_readback"):
            with self.subTest(failure=failure):
                self.u = fake_unreal(self.content)
                previous, _ = self.dry_run()
                setattr(self.u.env, failure, True)
                code, report = adapter.execute(self.args("apply", previous), self.u)
                self.assertEqual(code, 3)
                self.assertEqual(report["status"], "partial_failure")
                self.assertEqual(report["stage"]["readiness"], "unverified")

    def test_report_never_overwrites_existing_evidence(self):
        args = self.args("validate-only")
        report_path = Path(args.report)
        report_path.write_text("previous evidence")
        with self.assertRaises(FileExistsError):
            adapter.execute(args)
        self.assertEqual(report_path.read_text(), "previous evidence")

    def test_final_report_failure_does_not_claim_no_scene_changes(self):
        previous, _ = self.dry_run()
        original_write = adapter._write_report

        def failing_write(handle, report):
            if report["status"] == "applied_unreviewed":
                raise OSError("synthetic report write failure")
            return original_write(handle, report)

        with patch.object(adapter, "_write_report", side_effect=failing_write):
            code, report = adapter.execute(self.args("apply", previous), self.u)
        self.assertEqual(code, 3)
        self.assertEqual(report["status"], "partial_failure")
        self.assertEqual(report["check"]["scope"], "report_persistence")
        self.assertEqual(len(self.u.env.actors), 1)
        self.assertIn("report_persistence_failed", Path(report["journal_path"]).read_text())


if __name__ == "__main__":
    unittest.main()
