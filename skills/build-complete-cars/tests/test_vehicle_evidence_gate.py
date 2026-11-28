"""Portable synthetic ledger tests; no Blender/engine or car-quality validation."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("vehicle_gate", ROOT / "scripts/vehicle_evidence_gate.py")
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def put(self, path, data):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = data if isinstance(data, bytes) else json.dumps(data, sort_keys=True, allow_nan=False).encode()
        target.write_bytes(raw)
        return {"path": path, "sha256": hashlib.sha256(raw).hexdigest()}

    def fixture(self, profile="visual_complete", through="V0"):
        vehicle = {"schema_version": "1.0", "project_id": "TestProject", "vehicle_id": "TestVehicle", "contract_revision": "contract_001", "deliverable_profile": profile}
        doc = {"schema_version": "1.0", "project_id": "TestProject", "vehicle_id": "TestVehicle", "profile": profile, "through": through,
               "scene_revision": "scene_001", "contract_revision": "contract_001", "scene": self.put("scene.blend", b"Synthetic bytes, not an actual Blender scene"),
               "vehicle_contract": self.put("vehicle.json", vehicle), "dependencies": [{"id": "References", **self.put("reference.json", {"synthetic": True})}],
               "checks": [], "evidence": []}
        for name, requirement in TOOL.required_checks(profile, through).items():
            rule = {"id": name, "record_kind": requirement["record_kinds"][0], "scope": "Synthetic " + name,
                    "criterion": {"mode": "review", "acceptance": "Synthetic ledger fixture only"},
                    "dependency_ids": ["References"], "artifact_roles": requirement["artifact_roles"]}
            doc["checks"].append(rule)
            self.write_record(doc, rule)
        return doc

    def write_record(self, doc, rule, changes=None):
        record = {"schema_version": "1.0", "check_id": rule["id"], "project_id": doc["project_id"], "vehicle_id": doc["vehicle_id"],
                  "scene_revision": doc["scene_revision"], "contract_revision": doc["contract_revision"],
                  "scene_sha256": doc["scene"]["sha256"], "vehicle_contract_sha256": doc["vehicle_contract"]["sha256"], "rule_sha256": TOOL.digest(rule),
                  "dependency_hashes": {item["id"]: item["sha256"] for item in doc["dependencies"] if item["id"] in rule["dependency_ids"]},
                  "record_kind": rule["record_kind"], "producer": {"name": "SyntheticTestFixture", "version": "1"}, "run_id": "synthetic_001",
                  "observed_at_utc": "2026-11-28T12:00:00+00:00", "scope": rule["scope"], "result": {"status": "pass", "reason": "Synthetic pass for ledger behavior only"},
                  "artifacts": [{"role": role, **self.put("artifacts/"+rule["id"]+"/"+role+".json", {"synthetic": True, "length_m": 2.5, "a/b": {"~key": [3.5]}})} for role in rule["artifact_roles"]],
                  "limitations": ["Synthetic data; no Blender or engine execution or visual review occurred."]}
        if changes:
            record.update(changes)
        entry = {"check_id": rule["id"], **self.put("evidence/"+rule["id"]+".json", record)}
        doc["evidence"] = [e for e in doc["evidence"] if e["check_id"] != rule["id"]] + [entry]
        return record

    def edit_record(self, doc, check_id, edit):
        entry = next(e for e in doc["evidence"] if e["check_id"] == check_id)
        record = json.loads((self.root / entry["path"]).read_text())
        edit(record)
        entry.update(self.put(entry["path"], record))

    def assert_blocked(self, doc, contains=None):
        report = TOOL.evaluate(doc, self.root)
        self.assertEqual(report["gate"]["status"], "blocked")
        self.assertEqual(report["stage"]["readiness"], "unverified")
        if contains:
            self.assertIn(contains, json.dumps(report["blockers"]))
        return report

    def test_consistent_records_do_not_certify_stage_or_execution(self):
        report = TOOL.evaluate(self.fixture(), self.root)
        self.assertEqual(report["gate"]["status"], "records_complete")
        self.assertEqual(report["check"]["scope"], "declared_evidence_ledger")
        self.assertEqual(report["stage"]["readiness"], "unverified")
        self.assertTrue(any("not authenticated" in line for line in report["limitations"]))

    def test_soft_body_profile_requires_solver_mass_binding_and_damage(self):
        required = TOOL.required_checks("game_soft_body", "V8")
        for name in ("solver_selection", "deformation_design", "deformation_binding", "damage_response", "deformation_stability", "mass_properties", "powertrain_model_review", "engine_persistence"):
            self.assertIn(name, required)
        doc = self.fixture("game_soft_body", "V8")
        self.assertEqual(TOOL.evaluate(doc, self.root)["gate"]["status"], "records_complete")
        doc["checks"] = [rule for rule in doc["checks"] if rule["id"] != "damage_response"]
        with self.assertRaisesRegex(TOOL.GateError, "missing mandatory"):
            TOOL.validate_gate_contract(doc)

    def test_profile_and_stage_boundaries(self):
        self.assertNotIn("articulation_sweep", TOOL.required_checks("visual_complete", "V8"))
        self.assertIn("articulation_sweep", TOOL.required_checks("articulated", "V6"))
        self.assertNotIn("target_import", TOOL.required_checks("articulated", "V8"))
        self.assertNotIn("damage_response", TOOL.required_checks("game_rigid", "V8"))
        self.assertIn("solver_selection", TOOL.required_checks("game_soft_body", "V0"))
        with self.assertRaises(TOOL.GateError): TOOL.required_checks("game_soft_body", "V9")

    def test_missing_required_record_blocks(self):
        doc = self.fixture()
        doc["evidence"] = []
        self.assert_blocked(doc, "record is missing")

    def test_missing_scene_or_artifact_blocks(self):
        doc = self.fixture()
        (self.root/"scene.blend").unlink()
        self.assert_blocked(doc)
        doc = self.fixture()
        (self.root/"artifacts/baseline/observation_report.json").unlink()
        self.assert_blocked(doc)

    def test_changed_scene_bytes_block_even_with_same_revision(self):
        doc = self.fixture()
        (self.root/"scene.blend").write_bytes(b"Changed candidate")
        self.assert_blocked(doc, "SHA256 mismatch")

    def test_rehashed_scene_requires_fresh_evidence_binding(self):
        doc = self.fixture()
        doc["scene"] = self.put("scene.blend", b"Changed candidate")
        self.assert_blocked(doc, "scene hash is stale")

    def test_changed_vehicle_contract_and_profile_block(self):
        doc = self.fixture()
        vehicle = json.loads((self.root/"vehicle.json").read_text())
        vehicle["deliverable_profile"] = "game_soft_body"
        doc["vehicle_contract"] = self.put("vehicle.json", vehicle)
        self.assert_blocked(doc, "profile differs")

    def test_scene_revision_and_scope_mismatch_block(self):
        for field, value in (("scene_revision", "old_scene"), ("contract_revision", "old_contract"), ("vehicle_id", "OtherVehicle"), ("scope", "Different view")):
            with self.subTest(field=field):
                doc = self.fixture()
                self.edit_record(doc, "baseline", lambda record: record.update({field: value}))
                self.assert_blocked(doc)

    def test_changed_dependency_bytes_or_coverage_block(self):
        doc = self.fixture()
        (self.root/"reference.json").write_text("{}")
        self.assert_blocked(doc, "SHA256 mismatch")
        doc = self.fixture()
        self.edit_record(doc, "baseline", lambda record: record.update(dependency_hashes={}))
        self.assert_blocked(doc, "coverage differs")

    def test_changed_acceptance_condition_is_stale(self):
        doc = self.fixture()
        doc["checks"][0]["criterion"]["acceptance"] = "Changed rubric"
        self.assert_blocked(doc, "criterion hash is stale")

    def test_unknown_failed_unsupported_and_blocked_never_pass(self):
        for status in ("unknown", "fail", "unsupported", "blocked"):
            with self.subTest(status=status):
                doc = self.fixture()
                self.edit_record(doc, "baseline", lambda record: record["result"].update(status=status))
                self.assert_blocked(doc, "evidence result is " + status)

    def test_engine_requirement_cannot_use_authored_or_mock_kind(self):
        doc = self.fixture("game_rigid", "V7")
        rule = next(r for r in doc["checks"] if r["id"] == "target_import")
        rule["record_kind"] = "authored_review"
        with self.assertRaisesRegex(TOOL.GateError, "wrong evidence kind"):
            TOOL.validate_gate_contract(doc)
        doc = self.fixture("game_rigid", "V7")
        self.edit_record(doc, "target_import", lambda record: record.update(record_kind="mock_engine"))
        self.assert_blocked(doc, "kind does not meet")

    def test_numeric_value_is_read_from_hashed_artifact(self):
        doc = self.fixture()
        rule = doc["checks"][0]
        rule["criterion"] = {"mode": "numeric_range", "acceptance": "Synthetic length", "artifact_role": "observation_report", "pointer": "/length_m", "unit": "m", "min": 2.4, "max": 2.6}
        self.write_record(doc, rule)
        report = TOOL.evaluate(doc, self.root)
        self.assertEqual(report["gate"]["status"], "records_complete")
        self.assertEqual(report["checks"][0]["numeric_observation"]["value"], 2.5)
        rule["criterion"]["max"] = 2.45
        self.write_record(doc, rule)
        self.assert_blocked(doc, "outside the declared range")

    def test_numeric_missing_boolean_and_nonfinite_values_rejected(self):
        doc = self.fixture()
        rule = doc["checks"][0]
        rule["criterion"] = {"mode": "numeric_range", "acceptance": "Synthetic length", "artifact_role": "observation_report", "pointer": "/missing", "unit": "m", "min": 0, "max": 10}
        self.write_record(doc, rule)
        self.assert_blocked(doc, "pointer key is absent")
        with self.assertRaises(TOOL.GateError): TOOL.pointer_get({"x": True}, "/x")
        with self.assertRaises(TOOL.GateError): TOOL.pointer_get({"x": float("inf")}, "/x")

    def test_json_pointer_escaping_and_array_rules(self):
        self.assertEqual(TOOL.pointer_get({"a/b": {"~key": [3.5]}}, "/a~1b/~0key/0"), 3.5)
        for pointer in ("/a/01", "/a/-1", "/a/5"):
            with self.assertRaises(TOOL.GateError): TOOL.pointer_get({"a": [3.5]}, pointer)

    def test_required_artifact_roles_and_hashes_cannot_be_dropped(self):
        doc = self.fixture()
        self.edit_record(doc, "baseline", lambda record: record["artifacts"][0].update(role="other"))
        self.assert_blocked(doc, "artifact is absent")
        doc = self.fixture()
        (self.root/"artifacts/baseline/observation_report.json").write_text("{}")
        self.assert_blocked(doc, "SHA256 mismatch")

    def test_duplicate_and_unknown_fields_are_rejected(self):
        doc = self.fixture()
        doc["unreviewed_skip"] = True
        with self.assertRaises(TOOL.GateError): TOOL.validate_gate_contract(doc)
        doc = self.fixture()
        doc["checks"].append(copy.deepcopy(doc["checks"][0]))
        with self.assertRaisesRegex(TOOL.GateError, "duplicate check"):
            TOOL.validate_gate_contract(doc)
        doc = self.fixture()
        doc["evidence"].append(copy.deepcopy(doc["evidence"][0]))
        with self.assertRaises(TOOL.GateError): TOOL.validate_gate_contract(doc)
        doc = self.fixture()
        self.edit_record(doc, "baseline", lambda record: record.update(ready=True))
        self.assert_blocked(doc, "unknown fields")

    def test_strict_json_rejects_duplicates_overflow_unicode_and_depth(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":1e999}', b'{"x":"\\ud800"}', b'['*40+b'0'+b']'*40):
            with self.subTest(raw=raw):
                with self.assertRaises(TOOL.GateError): TOOL.parse_json(raw)
        with patch.object(TOOL, "MAX_JSON_BYTES", 4):
            with self.assertRaises(TOOL.GateError): TOOL.parse_json(b'{"x":1}')

    def test_malformed_evidence_identifier_is_a_contract_error(self):
        doc = self.fixture()
        doc["evidence"][0]["check_id"] = ["baseline"]
        with self.assertRaises(TOOL.GateError):
            TOOL.validate_gate_contract(doc)

    def test_paths_reject_escape_absolute_alias_and_symlink(self):
        for path in ("../scene.blend", "/scene.blend", "a/../scene.blend", "./scene.blend", "a//scene.blend", "C:/scene.blend", "a\\scene.blend"):
            with self.subTest(path=path):
                with self.assertRaises(TOOL.GateError): TOOL.relative_path(path)
        doc = self.fixture()
        (self.root/"linked.blend").symlink_to(self.root/"scene.blend")
        doc["scene"]["path"] = "linked.blend"
        self.assert_blocked(doc, "symlink")

    def test_declared_file_budgets_are_bounded(self):
        doc = self.fixture()
        with patch.object(TOOL, "MAX_FILE_BYTES", 2): self.assert_blocked(doc, "exceeds 4 GiB")
        with patch.object(TOOL, "MAX_TOTAL_BYTES", 2): self.assert_blocked(doc, "exceed 16 GiB")

    def test_extra_explicit_check_supported_and_not_optional(self):
        doc = self.fixture()
        rule = copy.deepcopy(doc["checks"][0])
        rule["id"] = "extra.camera_fit"
        doc["checks"].append(rule)
        self.assert_blocked(doc, "record is missing")
        self.write_record(doc, rule)
        self.assertEqual(TOOL.evaluate(doc, self.root)["gate"]["status"], "records_complete")

    def test_cli_emits_fresh_report_and_refuses_overwrite(self):
        doc = self.fixture()
        self.put("gate.json", doc)
        command = [sys.executable, str(ROOT/"scripts/vehicle_evidence_gate.py"), "evaluate", "--contract", str(self.root/"gate.json"), "--root", str(self.root), "--output", str(self.root/"report.json")]
        environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        first = subprocess.run(command, cwd="/tmp", env=environment, capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        report = json.loads((self.root/"report.json").read_text())
        self.assertEqual(report["gate_digest_mode"], "file_bytes")
        original = (self.root/"report.json").read_bytes()
        second = subprocess.run(command, cwd="/tmp", env=environment, capture_output=True, text=True)
        self.assertEqual(second.returncode, 1)
        self.assertEqual((self.root/"report.json").read_bytes(), original)

    def test_cli_missing_evidence_returns_blocked_without_false_success(self):
        doc = self.fixture()
        doc["evidence"] = []
        self.put("gate.json", doc)
        command = [sys.executable, str(ROOT/"scripts/vehicle_evidence_gate.py"), "evaluate", "--contract", str(self.root/"gate.json"), "--root", str(self.root), "--output", str(self.root/"blocked.json")]
        result = subprocess.run(command, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout)["stage_readiness"], "unverified")

    def test_writer_refuses_dangling_symlink(self):
        target = self.root/"dangling.json"
        target.symlink_to(self.root/"missing.json")
        with self.assertRaises(TOOL.GateError): TOOL.write_new_json(target, {"x": 1})
        self.assertFalse((self.root/"missing.json").exists())


if __name__ == "__main__":
    unittest.main()
