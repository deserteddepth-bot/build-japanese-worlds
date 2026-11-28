"""Portable declared-state tests; these do not inspect cars, buildings or scenes."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/condition_progression.py"
SPEC = importlib.util.spec_from_file_location("condition_progression", SCRIPT)
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def condition(*values):
    return dict(zip(TOOL.FIELDS, values))


def fixture():
    damaged = condition("dented", "dirty", "chipped", "rusted", "hanging", "passive", "stock")
    fresh = condition("straight", "clean", "factory", "none", "secure", "passive", "stock")
    sport = condition("flared", "clean", "primer", "none", "secure", "passive", "sport")
    broken = condition("intact", "clean", "factory", "none", "secure", "broken", "stock")
    running = dict(broken, function="running")
    wheel = condition("round", "clean", "factory", "none", "secure", "rolling", "stock")
    wide = dict(wheel, equipment="wide")
    components, entries = [], []
    for cid, initial, definitions in (
            ("panel", damaged, [("stock", fresh, {}), ("sport", sport, {"wheel": ["wide"]})]),
            ("motor", broken, [("stock", running, {})]),
            ("wheel", wheel, [("stock", wheel, {}), ("wide", wide, {})])):
        variants = [dict(id=vid, interface_id=cid + "Mount", defaults=defaults,
                         mapping_id=cid + "Uv" + vid, requires=requires)
                    for vid, defaults, requires in definitions]
        states = {field: sorted({initial[field]} | {v["defaults"][field] for v in variants}) for field in TOOL.FIELDS}
        if cid == "panel":
            states["coating"].append("repainted")
        components.append(dict(id=cid, instance_id="asset." + cid, part_id=cid + "Original", variant_id="stock",
                               state=initial, appearance_seed=1701, mapping_id=cid + "Uvstock",
                               part_history=[cid + "Original"], event_history=["observed_" + cid]))
        entries.append(dict(component_id=cid, interface_id=cid + "Mount", states=states, depends_on=[], variants=variants))
    source = dict(project_id="SyntheticTest", revision_id="captured01", seed=42, components=components)
    return dict(schema_version="1.0", source_state=source, source_state_sha256=TOOL.digest(source), catalog=entries, transitions=[])


def add(data, tid, parent, operations):
    plan = TOOL.build_plan(data)
    state = data["source_state"] if parent == "source" else next(t["state"] for t in plan["transitions"] if t["id"] == parent)
    data["transitions"].append(dict(id=tid, parent=parent, parent_state_sha256=TOOL.digest(state), operations=operations))


def action(oid, kind, old, new, field=None, component="panel"):
    result = dict(id=oid, kind=kind, component_id=component, **{"from": old, "to": new})
    if field is not None:
        result["field"] = field
    return result


def replace(oid="replacePanel", kind="replace", component="panel", variant="stock", retain=()):
    result = dict(id=oid, kind=kind, component_id=component, from_part_id=component + "Original",
                  variant_id=variant, new_part_id=component + "New", retain=list(retain),
                  reset=[f for f in TOOL.REPLACEMENT_FIELDS if f not in retain])
    if "appearance_seed" not in retain:
        result["appearance_seed"] = 1801
    return result


def component(state, cid="panel"):
    return next(c for c in state["components"] if c["id"] == cid)


class ProgressionTests(unittest.TestCase):
    def assert_blocked(self, data, pattern=None):
        with self.assertRaisesRegex(TOOL.ContractError, pattern or ".+"):
            TOOL.build_plan(data)

    def test_clean_repaint_and_attachment_repair_preserve_independent_damage(self):
        data = fixture()
        add(data, "mounted", "source", [action("fixMount", "repair", "hanging", "secure", "attachment")])
        add(data, "painted", "mounted", [action("wash", "clean", "dirty", "clean"),
                                        action("paint", "repaint", "chipped", "repainted")])
        untouched = copy.deepcopy(data)
        report = TOOL.build_plan(data)
        result = report["transitions"][-1]["state"]
        panel = component(result)
        self.assertEqual(panel["state"], condition("dented", "clean", "repainted", "rusted", "secure", "passive", "stock"))
        self.assertEqual(panel["appearance_seed"], 1701)
        self.assertEqual(panel["mapping_id"], "panelUvstock")
        self.assertEqual(panel["part_history"], ["panelOriginal"])
        self.assertEqual(panel["event_history"], ["observed_panel", "fixMount", "wash", "paint"])
        for cid in ("motor", "wheel"):
            self.assertEqual(component(result, cid), component(data["source_state"], cid))
        self.assertEqual(component(result, "motor")["state"]["function"], "broken")
        self.assertEqual(report["transitions"][-1]["unchanged_component_ids"], ["motor", "wheel"])
        self.assertEqual(report["stage"]["readiness"], "unverified")
        self.assertEqual(data, untouched)
        self.assertEqual(report, TOOL.build_plan(copy.deepcopy(data)))

    def test_repaint_cannot_heal_geometry_or_reseed_any_component(self):
        for mutation in ({"field": "geometry"}, {"geometry": "straight"}, {"appearance_seed": 999},
                         {"changes": {"geometry": "straight"}}, {"mapping_id": "newUv"}):
            data = fixture(); op = action("paint", "repaint", "chipped", "repainted"); op.update(mutation)
            add(data, "candidate", "source", [op])
            self.assert_blocked(data, "unsupported fields")

    def test_attachment_repair_cannot_change_motor_function(self):
        data = fixture(); op = action("fixMount", "repair", "hanging", "secure", "attachment")
        op["function"] = "running"
        add(data, "candidate", "source", [op]); self.assert_blocked(data, "unsupported fields")
        data = fixture(); add(data, "candidate", "source", [action("fixMount", "repair", "hanging", "running", "attachment")])
        self.assert_blocked(data, "undeclared condition")

    def test_scoped_damage_and_function_repair(self):
        data = fixture()
        data["catalog"][2]["states"]["geometry"].append("bent")
        add(data, "wheel_damage", "source", [action("impactWheel", "damage", "round", "bent", "geometry", "wheel")])
        add(data, "motor_repair", "wheel_damage", [action("fixMotor", "repair", "broken", "running", "function", "motor")])
        result = TOOL.build_plan(data)["transitions"][-1]["state"]
        self.assertEqual(component(result, "wheel")["state"]["geometry"], "bent")
        self.assertEqual(component(result, "motor")["state"]["function"], "running")
        self.assertEqual(component(result)["state"]["geometry"], "dented")

    def test_exact_source_and_parent_binding_and_current_snapshot(self):
        data = fixture(); add(data, "mounted", "source", [action("fix", "repair", "hanging", "secure", "attachment")])
        self.assertEqual(TOOL.build_plan(data, current_state=copy.deepcopy(data["source_state"]))["current_state_comparison"], "matched")
        stale = copy.deepcopy(data["source_state"]); component(stale, "motor")["appearance_seed"] += 1
        with self.assertRaisesRegex(TOOL.ContractError, "input_sha256"):
            TOOL.build_plan(data, input_sha256="not-a-digest")
        with self.assertRaisesRegex(TOOL.ContractError, "current source state"):
            TOOL.build_plan(data, current_state=stale)
        for mutate in (lambda d: d["source_state"].update(seed=43),
                       lambda d: d["transitions"][0].update(parent_state_sha256="0" * 64)):
            changed = copy.deepcopy(data); mutate(changed); self.assert_blocked(changed, "stale")

    def test_order_and_branch_preconditions(self):
        data = fixture()
        add(data, "mounted", "source", [action("fix", "repair", "hanging", "secure", "attachment")])
        add(data, "washed", "mounted", [action("wash", "clean", "dirty", "clean")])
        add(data, "paint_branch", "mounted", [action("paint", "repaint", "chipped", "repainted")])
        report = TOOL.build_plan(data)
        self.assertEqual(report["transitions"][-1]["lineage"], ["mounted", "paint_branch"])
        self.assertEqual(component(report["transitions"][-1]["state"])["state"]["soil"], "dirty")
        reordered = copy.deepcopy(data); reordered["transitions"].reverse(); self.assert_blocked(reordered, "earlier transition")
        wrong_parent = copy.deepcopy(data); wrong_parent["transitions"][-1]["parent"] = "washed"
        self.assert_blocked(wrong_parent, "stale")
        data["transitions"][-1]["operations"][0]["from"] = "factory"
        self.assert_blocked(data, "from state is stale")

    def test_replacement_retains_explicit_fields_and_part_history(self):
        data = fixture()
        add(data, "replaced", "source", [replace(retain=("coating", "appearance_seed", "mapping_id"))])
        result = TOOL.build_plan(data)["transitions"][0]
        panel = component(result["state"])
        self.assertEqual(panel["state"]["geometry"], "straight")
        self.assertEqual(panel["state"]["coating"], "chipped")
        self.assertEqual(panel["appearance_seed"], 1701)
        self.assertEqual(panel["instance_id"], "asset.panel")
        self.assertEqual(panel["part_history"], ["panelOriginal", "panelNew"])
        self.assertEqual(panel["event_history"], ["observed_panel", "replacePanel"])
        self.assertEqual(result["changes"][0]["retain"], ["appearance_seed", "coating", "mapping_id"])
        self.assertIn("part_identity", result["verification_obligations"][0]["checks"])

    def test_replacement_rejects_reused_identity_implicit_reset_and_stale_part(self):
        for patch in ({"new_part_id": "panelOriginal"}, {"new_part_id": "MOTORORIGINAL"},
                      {"reset": list(TOOL.FIELDS)}, {"retain": ["geometry"]},
                      {"from_part_id": "stale"}, {"instance_id": "newActor"}, {"appearance_seed": True}):
            data = fixture(); op = replace(); op.update(patch)
            add(data, "replaced", "source", [op]); self.assert_blocked(data)

    def test_upgrades_require_declared_interfaces_and_compatible_variants(self):
        data = fixture(); add(data, "sport", "source", [replace(kind="upgrade", variant="sport")])
        self.assert_blocked(data, "incompatible variant combination")
        data = fixture()
        add(data, "sport", "source", [replace("newWheel", "upgrade", "wheel", "wide"), replace(kind="upgrade", variant="sport")])
        result = TOOL.build_plan(data)["transitions"][0]["state"]
        self.assertEqual(component(result)["mapping_id"], "panelUvsport")
        self.assertEqual(component(result, "wheel")["state"]["equipment"], "wide")
        bad = copy.deepcopy(data); bad["catalog"][0]["variants"][1]["interface_id"] = "WrongMount"
        self.assert_blocked(bad, "incompatible declared interface")
        bad = copy.deepcopy(data); op = bad["transitions"][0]["operations"][1]
        op["reset"].remove("mapping_id"); op["retain"].append("mapping_id")
        self.assert_blocked(bad, "mapping_id conflicts")

    def test_no_implicit_equipment_change_or_same_variant_upgrade(self):
        for op in (action("tune", "repair", "stock", "sport", "equipment"),
                   action("damage", "damage", "stock", "sport", "equipment"), replace(kind="upgrade")):
            data = fixture(); add(data, "candidate", "source", [op]); self.assert_blocked(data)

    def test_event_and_new_part_ids_cannot_be_replayed_on_sibling_branches(self):
        data = fixture(); add(data, "a", "source", [replace()])
        add(data, "b", "source", [replace("differentEvent")]); self.assert_blocked(data, "unique part_id")
        data = fixture(); add(data, "a", "source", [action("wash", "clean", "dirty", "clean")])
        add(data, "b", "source", [action("WASH", "repaint", "chipped", "repainted")]); self.assert_blocked(data, "duplicate operation")
        data = fixture(); add(data, "a", "source", [action("observed_panel", "clean", "dirty", "clean")])
        self.assert_blocked(data, "duplicate operation")

    def test_dependencies_invalidate_evidence_without_mutating_dependents(self):
        data = fixture(); data["catalog"][2]["depends_on"] = ["panel"]; data["catalog"][1]["depends_on"] = ["wheel"]
        add(data, "painted", "source", [action("paint", "repaint", "chipped", "repainted")])
        report = TOOL.build_plan(data)["transitions"][0]
        obligations = {o["component_id"]: o for o in report["verification_obligations"]}
        self.assertEqual(set(obligations), {"panel", "motor", "wheel"})
        self.assertEqual(obligations["motor"]["reason"], "declared_downstream_dependency")
        self.assertTrue(all(o["status"] == "unverified" for o in obligations.values()))
        self.assertEqual(component(report["state"], "motor"), component(data["source_state"], "motor"))

    def test_direct_change_does_not_hide_dependency_obligations(self):
        data = fixture(); data["catalog"][0]["depends_on"] = ["motor"]
        add(data, "candidate", "source", [action("paint", "repaint", "chipped", "repainted"),
                                          action("fixMotor", "repair", "broken", "running", "function", "motor")])
        obligations = TOOL.build_plan(data)["transitions"][0]["verification_obligations"]
        panel = next(o for o in obligations if o["component_id"] == "panel")
        self.assertEqual(panel["reason"], "direct_change_and_declared_dependency")
        self.assertIn("functional_behavior", panel["checks"])

    def test_geometry_corrosion_and_attachment_changes_recheck_mass_and_runtime(self):
        for field, old, new in (("geometry", "dented", "straight"), ("corrosion", "rusted", "none"),
                                ("attachment", "hanging", "secure")):
            data = fixture(); add(data, "candidate", "source", [action("repair", "repair", old, new, field)])
            checks = TOOL.build_plan(data)["transitions"][0]["verification_obligations"][0]["checks"]
            self.assertIn("mass_and_runtime", checks)

    def test_invalid_types_case_duplicates_unknown_states_and_noops(self):
        for mutation in (lambda d: d.update(unexpected=True),
                         lambda d: d["source_state"].update(seed=True),
                         lambda d: d["source_state"]["components"][1].update(id="PANEL"),
                         lambda d: d["source_state"]["components"][1].update(instance_id="asset.panel"),
                         lambda d: d["catalog"][0]["states"].update(geometry=["dented", "DENTED"]),
                         lambda d: d["catalog"][0]["variants"][0].update(requires={"unknown": ["stock"]})):
            data = fixture(); mutation(data); self.assert_blocked(data)
        for op in (action("wash", "clean", "dirty", "dirty"), action("paint", "repaint", "chipped", "unknown")):
            data = fixture(); add(data, "candidate", "source", [op]); self.assert_blocked(data)

    def test_packaged_example(self):
        data = json.loads((ROOT / "assets/condition-progression.example.json").read_text())
        report = TOOL.build_plan(data)
        self.assertGreater(len(report["transitions"]), 0)
        self.assertEqual(report["check"]["scope"], "declared_state_transition_consistency")

    def test_cli_digest_validate_plan_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); src = root / "proposal.json"; state = root / "state.json"; out = root / "plan.json"
            data = fixture(); add(data, "mounted", "source", [action("fix", "repair", "hanging", "secure", "attachment")])
            src.write_text(json.dumps(data)); state.write_text(json.dumps(data["source_state"]))
            base = [sys.executable, "-B", str(SCRIPT)]
            hashed = subprocess.run(base + ["digest", "--input", str(state)], capture_output=True, text=True)
            self.assertEqual(hashed.returncode, 0, hashed.stderr)
            self.assertEqual(json.loads(hashed.stdout)["state_sha256"], data["source_state_sha256"])
            checked = subprocess.run(base + ["validate", "--input", str(src)], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            args = base + ["plan", "--input", str(src), "--current-state", str(state), "--output", str(out)]
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            previous = out.read_bytes(); report = json.loads(previous)
            self.assertEqual(report["input_sha256"], hashlib.sha256(src.read_bytes()).hexdigest())
            self.assertEqual(report["input_digest_mode"], "file_bytes")
            self.assertEqual(report["current_state_comparison"], "matched")
            self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
            self.assertEqual(out.read_bytes(), previous)
            link = root / "linked.json"; link.symlink_to(out)
            args[-1] = str(link)
            self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
            self.assertTrue(link.is_symlink()); self.assertEqual(out.read_bytes(), previous)
            changed = copy.deepcopy(data["source_state"]); changed["revision_id"] = "later"
            state.write_text(json.dumps(changed)); args[-1] = str(root / "stale.json")
            rejected = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 2); self.assertFalse((root / "stale.json").exists())
            self.assertIn("current source state", rejected.stderr)

    def test_cli_rejects_malformed_duplicate_nonfinite_and_oversized_json(self):
        invalid = [b'{"a":1,"a":2}', b'{"seed":NaN}', b'{"seed":Infinity}', b'{"seed":1e309}',
                   b'\xff', b'{', b'[]', b'[' * 1100 + b']' * 1100, b' ' * (TOOL.MAX_BYTES + 1)]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "invalid.json"; dest = Path(tmp) / "never.json"
            for raw in invalid:
                with self.subTest(prefix=raw[:40]):
                    source.write_bytes(raw)
                    run = subprocess.run([sys.executable, "-B", str(SCRIPT), "plan", "--input", str(source), "--output", str(dest)], capture_output=True, text=True)
                    self.assertEqual(run.returncode, 2, run.stderr)
                    self.assertEqual(json.loads(run.stderr)["status"], "blocked")
                    self.assertFalse(dest.exists()); self.assertNotIn("Traceback", run.stderr)


if __name__ == "__main__":
    unittest.main()
