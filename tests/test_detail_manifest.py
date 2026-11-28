"""Portable contract/planning tests; these do not exercise Blender or Unreal."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import detail_manifest as dm


def fixture():
    return json.loads((SKILL_ROOT / "assets" / "road-detail-contract.example.json").read_text(encoding="utf-8"))


def slots(contract):
    return [slot for b in contract["buildings"] for g in b["groups"] for slot in g["slots"]]


def slot(contract, identifier):
    return next(s for s in slots(contract) if s["id"] == identifier)


def actors_by_slot(plan):
    return {actor["slot_id"]: actor for actor in plan["actors"]}


def material_slot(contract):
    target = slot(contract, "front_panel_a")
    target["variants"] = target["variants"][:1]
    return target["variants"][0]["materials"][0]


class DetailManifestTests(unittest.TestCase):
    def test_example_is_a_plan_without_claiming_runtime_success(self):
        contract = fixture()
        before = copy.deepcopy(contract)
        plan = dm.build_plan(contract)
        self.assertEqual(plan, dm.build_plan(contract))
        self.assertEqual(contract, before)
        self.assertEqual(plan["run"]["status"], "completed")
        self.assertEqual(plan["check"]["id"], "detail_contract")
        self.assertIn("plan only", plan["check"]["reason"])
        self.assertEqual(plan["summary"]["slot_count"], len(slots(contract)))
        self.assertTrue(all(a["kind"] == "static_mesh" for a in plan["actors"]))
        self.assertNotIn("scene_validation", plan)
        self.assertTrue(any("no scene collision" in text for text in plan["limitations"]))

    def test_transforms_are_exactly_authored_and_ids_survive_reseed(self):
        contract = fixture()
        source = {s["id"]: s for s in slots(contract)}
        first = dm.build_plan(contract)
        for actor in first["actors"]:
            for key, value in source[actor["slot_id"]]["transform"].items():
                self.assertEqual(actor[key], value)
        contract["seed"] += 1
        second = dm.build_plan(contract)
        first_ids = {d["slot_id"]: d["actor_id"] for d in first["decisions"]}
        self.assertEqual(first_ids, {d["slot_id"]: d["actor_id"] for d in second["decisions"]})

    def test_collection_order_does_not_change_decisions(self):
        contract = fixture()
        second_building = copy.deepcopy(contract["buildings"][0])
        second_building["id"] = "other_building"
        for s in second_building["groups"][0]["slots"]:
            s["id"] += "_other"
        contract["buildings"].append(second_building)
        first = dm.build_plan(contract)
        contract["buildings"].reverse()
        for building in contract["buildings"]:
            building["groups"].reverse()
            for group in building["groups"]:
                group["slots"].reverse()
                group["window_states"].reverse()
                for s in group["slots"]:
                    s["variants"].reverse()
        second = dm.build_plan(contract)
        self.assertEqual(first["actors"], second["actors"])
        self.assertEqual(first["decisions"], second["decisions"])

    def test_inserting_unrelated_slot_group_and_building_preserves_existing(self):
        contract = fixture()
        first = dm.build_plan(contract)
        source_slot = copy.deepcopy(slot(contract, "shop_sign"))
        source_slot["id"] = "new_unrelated_slot"
        contract["buildings"][0]["groups"][0]["slots"].insert(0, source_slot)
        new_group_slot = copy.deepcopy(source_slot)
        new_group_slot["id"] = "another_group_slot"
        contract["buildings"][0]["groups"].insert(0, {
            "id": "another_group", "context": "Independent group.", "slots": [new_group_slot]})
        new_building = copy.deepcopy(contract["buildings"][0])
        new_building["id"] = "additional_building"
        new_building["groups"] = [copy.deepcopy(contract["buildings"][0]["groups"][0])]
        new_building["groups"][0]["slots"][0]["id"] = "another_building_slot"
        contract["buildings"].insert(0, new_building)
        second = dm.build_plan(contract)
        second_by_slot = actors_by_slot(second)
        for actor in first["actors"]:
            self.assertEqual(actor, second_by_slot[actor["slot_id"]])
        decisions = {d["slot_id"]: d for d in second["decisions"]}
        for decision in first["decisions"]:
            self.assertEqual(decision, decisions[decision["slot_id"]])

    def test_added_variant_cannot_swap_between_existing_variants(self):
        contract = fixture()
        changed = copy.deepcopy(contract)
        slot(changed, "front_panel_a")["variants"].append({
            "id": "new_allowed_variant", "weight": 2,
            "mesh_asset": "/Game/Tests/SM_NewPanel"})
        observed = set()
        for seed in range(24):
            contract["seed"] = changed["seed"] = seed
            before = actors_by_slot(dm.build_plan(contract))["front_panel_a"]["metadata"]["variation_id"]
            after = actors_by_slot(dm.build_plan(changed))["front_panel_a"]["metadata"]["variation_id"]
            observed.add(after)
            if after != "new_allowed_variant":
                self.assertEqual(before, after)
        self.assertIn("new_allowed_variant", observed)
        self.assertGreater(len(observed), 1)

    def test_materials_share_an_authored_group_channel(self):
        contract = fixture()
        material_slot(contract)
        actors = actors_by_slot(dm.build_plan(contract))
        first = actors["front_panel_a"]["materials"][0]
        second = actors["front_panel_b"]["materials"][0]
        self.assertEqual(first["scalar_parameters"], second["scalar_parameters"])
        self.assertEqual(first["vector_parameters"], second["vector_parameters"])
        roughness_t = (first["scalar_parameters"]["Roughness"] - 0.55) / 0.13
        tint_t = (first["vector_parameters"]["BaseColorTint"][0] - 0.34) / 0.09
        self.assertAlmostEqual(roughness_t, tint_t)
        self.assertGreaterEqual(roughness_t, 0)
        self.assertLessEqual(roughness_t, 1)

    def test_unrelated_material_channel_does_not_reseed_other_values(self):
        contract = fixture()
        material = material_slot(contract)
        first = actors_by_slot(dm.build_plan(contract))
        material["scalar_parameters"]["Unrelated Scale"] = {
            "min": 1, "max": 2, "correlation": "slot", "channel": "separate_scale"}
        second = actors_by_slot(dm.build_plan(contract))
        self.assertEqual(first["room201_window"], second["room201_window"])
        before = first["front_panel_a"]["materials"][0]
        after = second["front_panel_a"]["materials"][0]
        self.assertEqual(before["scalar_parameters"]["Roughness"], after["scalar_parameters"]["Roughness"])
        self.assertEqual(before["vector_parameters"], after["vector_parameters"])

    def test_window_and_interior_use_one_room_state(self):
        contract = fixture()
        seen = set()
        for seed in range(24):
            contract["seed"] = seed
            actors = actors_by_slot(dm.build_plan(contract))
            window = actors["room201_window"]["metadata"]["window_state"]
            interior = actors["room201_interior"]["metadata"]["window_state"]
            self.assertEqual(window, interior)
            seen.add(window["id"])
        self.assertEqual(seen, {"quiet", "occupied"})

    def test_group_window_correlation_works_without_room_ids(self):
        contract = fixture()
        for identifier in ("room201_window", "room201_interior"):
            slot(contract, identifier)["window"] = {"correlation": "group"}
        actors = actors_by_slot(dm.build_plan(contract))
        self.assertEqual(actors["room201_window"]["metadata"]["window_state"],
                         actors["room201_interior"]["metadata"]["window_state"])

    def test_fixed_reference_is_preserved_across_seeds(self):
        contract = fixture()
        first = actors_by_slot(dm.build_plan(contract))["shop_sign"]
        for seed in (0, 1, 983724, 2 ** 53 - 1):
            contract["seed"] = seed
            self.assertEqual(first, actors_by_slot(dm.build_plan(contract))["shop_sign"])

    def test_fixed_reference_rejects_sampling_and_omission(self):
        for alteration in ("second_variant", "variable_material", "allow_omission"):
            with self.subTest(alteration=alteration):
                contract = fixture()
                target = slot(contract, "shop_sign")
                if alteration == "second_variant":
                    target["variants"].append({"id": "another", "weight": 1, "mesh_asset": "/Game/Tests/SM_Other"})
                elif alteration == "variable_material":
                    target["variants"][0]["materials"] = [{
                        "slot_index": 0, "parent_asset": "/Game/Tests/M_Test",
                        "scalar_parameters": {"Roughness": {
                            "min": 0.3, "max": 0.8, "correlation": "group", "channel": "paint"}}}]
                else:
                    target["reference"]["allow_omission"] = True
                with self.assertRaises(dm.ContractError):
                    dm.build_plan(contract)

    def test_omission_is_explicit_and_keeps_its_decision(self):
        contract = fixture()
        target = slot(contract, "balcony_vines")
        target["variants"] = [v for v in target["variants"] if v.get("omit")]
        plan = dm.build_plan(contract)
        self.assertNotIn("balcony_vines", actors_by_slot(plan))
        decision = next(d for d in plan["decisions"] if d["slot_id"] == "balcony_vines")
        self.assertEqual(decision["decision"], "omitted")
        self.assertIn("empty planter", decision["reason"])
        self.assertEqual(decision["metadata"]["vegetation"]["verification"], "author_assertion_only")
        del target["reference"]["allow_omission"]
        with self.assertRaises(dm.ContractError):
            dm.build_plan(contract)

    def test_visibility_never_removes_content_or_demotes_unknown(self):
        cases = [
            (None, "priority"),
            ({"status": "unknown", "basis": "assumption", "reason": "No survey."}, "priority"),
            ({"status": "not_observed", "basis": "assumption", "reason": "Unseen rear wall."}, "priority"),
            ({"status": "unknown", "basis": "supplied_camera_route_observation",
              "source": "survey.json", "scope": "sampled route revision 1"}, "priority"),
            ({"status": "visible", "basis": "supplied_camera_route_observation",
              "source": "survey.json", "scope": "sampled route revision 1",
              "route_sample_count": 5, "visible_camera_count": 2}, "priority"),
            ({"status": "not_observed", "basis": "supplied_camera_route_observation",
              "source": "survey.json", "scope": "sampled route revision 1",
              "route_sample_count": 5, "visible_camera_count": 0}, "background_candidate"),
        ]
        original = dm.build_plan(fixture())
        for visibility, tier in cases:
            with self.subTest(visibility=visibility):
                contract = fixture()
                target = slot(contract, "shop_sign")
                if visibility is not None:
                    target["visibility"] = visibility
                plan = dm.build_plan(contract)
                actors = actors_by_slot(plan)
                self.assertEqual(actors["shop_sign"]["metadata"]["detail_tier"], tier)
                self.assertEqual(len(plan["actors"]), len(original["actors"]))
                self.assertEqual(actors["shop_sign"]["mesh_asset"],
                                 actors_by_slot(original)["shop_sign"]["mesh_asset"])

    def test_visibility_requires_scope_and_consistent_counts(self):
        for visibility in (
            {"status": "not_visible", "basis": "assumption", "reason": "Unsupported certainty."},
            {"status": "unknown", "basis": "supplied_camera_route_observation", "source": "survey"},
            {"status": "not_observed", "basis": "supplied_camera_route_observation",
             "source": "survey", "scope": "route", "route_sample_count": 2, "visible_camera_count": 1},
        ):
            contract = fixture()
            slot(contract, "shop_sign")["visibility"] = visibility
            with self.assertRaises(dm.ContractError):
                dm.build_plan(contract)

    def test_vegetation_requires_root_support_and_exclusion_assertions(self):
        for alteration in ("missing", "unsupported", "wrong_root", "bad_direction", "upward_hanging", "unclear_exclusions"):
            with self.subTest(alteration=alteration):
                contract = fixture()
                target = slot(contract, "balcony_vines")
                vegetation = target["vegetation"]
                if alteration == "missing":
                    del target["vegetation"]
                elif alteration == "unsupported":
                    vegetation["assertions"]["root_supported"] = False
                elif alteration == "wrong_root":
                    vegetation["root_anchor"]["location_cm"][0] += 1
                elif alteration == "bad_direction":
                    vegetation["growth_direction"] = [0, 0, 0]
                elif alteration == "upward_hanging":
                    vegetation["growth_direction"] = [0, 0, 1]
                else:
                    vegetation["assertions"]["exclusions_clear"] = False
                with self.assertRaises(dm.ContractError):
                    dm.build_plan(contract)

    def test_window_state_coverage_is_explicit(self):
        contract = fixture()
        target = slot(contract, "room201_interior")
        target["variants"] = target["variants"][:1]
        with self.assertRaisesRegex(dm.ContractError, "every group window state"):
            dm.build_plan(contract)
        contract = fixture()
        del slot(contract, "room201_window")["window"]
        with self.assertRaises(dm.ContractError):
            dm.build_plan(contract)

    def test_malformed_window_state_ids_and_ambiguous_room_names_are_rejected(self):
        contract = fixture()
        slot(contract, "room201_window")["variants"][0]["window_state_id"] = {"id": "quiet"}
        with self.assertRaises(dm.ContractError):
            dm.build_plan(contract)
        contract = fixture()
        slot(contract, "room201_interior")["window"]["room_id"] = "ROOM201"
        with self.assertRaisesRegex(dm.ContractError, "spelling differs only by case"):
            dm.build_plan(contract)

    def test_invalid_unicode_text_is_rejected_before_output(self):
        contract = fixture()
        contract["buildings"][0]["name"] = "Unpaired surrogate: \ud800"
        with self.assertRaises(dm.ContractError):
            dm.build_plan(contract)

    def test_invalid_transforms_numbers_and_unknown_keys_are_rejected(self):
        for value in (True, float("nan"), float("inf"), -float("inf"), 10 ** 1000):
            with self.subTest(value=repr(value)[:40]):
                contract = fixture()
                slot(contract, "shop_sign")["transform"]["location_cm"][0] = value
                with self.assertRaises(dm.ContractError):
                    dm.build_plan(contract)
        for field, value in (("scale", [1, 0, 1]), ("rotation_deg", [0, 0]), ("location_cm", [0, 0, 1e10])):
            contract = fixture()
            slot(contract, "shop_sign")["transform"][field] = value
            with self.assertRaises(dm.ContractError):
                dm.build_plan(contract)
        contract = fixture()
        contract["auto_scatter"] = True
        with self.assertRaisesRegex(dm.ContractError, "unsupported"):
            dm.build_plan(contract)

    def test_asset_paths_are_explicit_project_assets(self):
        for path in ("/Engine/BasicShapes/Cube", "/Game/../Outside", "/Game/Foo.AssetMismatch",
                     "StaticMesh'/Game/Test.Test'", "/Game/Foo:Subobject"):
            contract = fixture()
            slot(contract, "shop_sign")["variants"][0]["mesh_asset"] = path
            with self.subTest(path=path), self.assertRaises(dm.ContractError):
                dm.build_plan(contract)

    def test_material_bounds_names_and_duplicate_slots_are_rejected(self):
        for alteration in ("color", "reversed", "duplicate_name", "none_name", "duplicate_slot"):
            contract = fixture()
            material = material_slot(contract)
            if alteration == "color":
                material["vector_parameters"]["BadColor"] = [2, 0, 0, 1]
            elif alteration == "reversed":
                material["scalar_parameters"]["Roughness"]["min"] = 0.9
            elif alteration == "duplicate_name":
                material["scalar_parameters"]["roughness"] = 0.4
            elif alteration == "none_name":
                material["scalar_parameters"]["None"] = 0.4
            else:
                slot(contract, "front_panel_a")["variants"][0]["materials"].append(copy.deepcopy(material))
            with self.subTest(alteration=alteration), self.assertRaises(dm.ContractError):
                dm.build_plan(contract)

    def test_duplicate_ids_are_rejected_case_insensitively(self):
        contract = fixture()
        duplicate = copy.deepcopy(slot(contract, "shop_sign"))
        duplicate["id"] = "SHOP_SIGN"
        contract["buildings"][0]["groups"][0]["slots"].append(duplicate)
        with self.assertRaisesRegex(dm.ContractError, "duplicate"):
            dm.build_plan(contract)

    def test_strict_json_rejects_duplicates_nonfinite_and_oversize(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.json"
            for raw in (b'{"schema_version":"1.0","schema_version":"1.0"}', b'{"seed":NaN}',
                        b'{"seed":Infinity}', b'{"seed":1e10000}', b'\xff'):
                path.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(dm.ContractError):
                    dm.load_contract(path)
            path.write_bytes(b" " * (dm.MAX_INPUT_BYTES + 1))
            with self.assertRaisesRegex(dm.ContractError, "exceeds"):
                dm.load_contract(path)

    def test_file_digest_tracks_actual_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.json"
            raw = json.dumps(fixture(), indent=4).encode()
            path.write_bytes(raw)
            contract, digest = dm.load_contract(path)
            self.assertEqual(digest, hashlib.sha256(raw).hexdigest())
            plan = dm.build_plan(contract, digest)
            self.assertEqual(plan["input_sha256"], digest)
            self.assertEqual(plan["input_digest_mode"], "source_file_bytes")

    def test_cli_writes_plan_once_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "contract.json"
            output = Path(directory) / "plan.json"
            source.write_text(json.dumps(fixture()), encoding="utf-8")
            command = [sys.executable, str(SKILL_ROOT / "scripts" / "detail_manifest.py"),
                       "plan", "--input", str(source), "--output", str(output)]
            environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            first = subprocess.run(command, capture_output=True, text=True, env=environment)
            self.assertEqual(first.returncode, 0, first.stderr)
            original = output.read_bytes()
            self.assertEqual(json.loads(original)["input_sha256"], hashlib.sha256(source.read_bytes()).hexdigest())
            second = subprocess.run(command, capture_output=True, text=True, env=environment)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("Refusing to overwrite", second.stderr)
            self.assertEqual(original, output.read_bytes())
            source.write_text('{"schema_version":"unsupported"}', encoding="utf-8")
            command[-1] = str(Path(directory) / "invalid-plan.json")
            invalid = subprocess.run(command, capture_output=True, text=True, env=environment)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(Path(command[-1]).exists())

    def test_output_writer_refuses_dangling_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "plan.json"
            try:
                output.symlink_to(Path(directory) / "missing.json")
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks unavailable on this host")
            with self.assertRaises(FileExistsError):
                dm.write_new_json(output, {"test": True})
            self.assertTrue(output.is_symlink())


if __name__ == "__main__":
    unittest.main()
