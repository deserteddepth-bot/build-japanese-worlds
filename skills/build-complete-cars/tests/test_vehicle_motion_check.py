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
SCRIPT = ROOT / "scripts/vehicle_motion_check.py"
SPEC = importlib.util.spec_from_file_location("vehicle_motion_check", SCRIPT)
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def fixture():
    contract = json.loads((ROOT / "assets/motion-contract.example.json").read_text())
    poses = [json.loads((ROOT / "assets/motion-poses" / name).read_text())
             for name in ("neutral.example.json", "bump.example.json")]
    return contract, poses


class MotionTests(unittest.TestCase):
    def test_example_passes_only_its_sampled_contract(self):
        report = TOOL.check_motion(*fixture())
        self.assertEqual(report["check"]["status"], "pass")
        self.assertEqual(report["check"]["counts"], {"pass": 8, "fail": 0, "unverified": 0})
        self.assertEqual(report["stage"]["readiness"], "unverified")
        self.assertIn("sampled", report["check"]["scope"])

    def test_rigid_link_rotation_preserves_length(self):
        contract, poses = fixture()
        contract["constraints"] = contract["constraints"][:1]
        poses[1]["anchors"]["outer_ball_joint"]["position_m"] = [0, 0.4, 0]
        report = TOOL.check_motion(contract, poses)
        self.assertEqual(report["check"]["status"], "pass")
        self.assertEqual(report["results"][1]["residual_m"], 0)

    def test_changed_rigid_length_fails(self):
        contract, poses = fixture()
        poses[1]["anchors"]["outer_ball_joint"]["position_m"] = [0.5, 0, 0]
        report = TOOL.check_motion(contract, poses)
        found = next(r for r in report["results"] if r["pose_id"] == "authored_bump" and r["constraint_id"] == "lower_arm_length")
        self.assertEqual(found["status"], "fail")
        self.assertAlmostEqual(found["residual_m"], 0.1)

    def test_declared_tolerance_changes_only_that_decision(self):
        contract, poses = fixture()
        contract["constraints"] = contract["constraints"][:1]
        poses[1]["anchors"]["outer_ball_joint"]["position_m"] = [0.40005, 0, 0]
        self.assertEqual(TOOL.check_motion(contract, poses)["check"]["status"], "pass")
        contract["constraints"][0]["tolerance_m"] = 0.00001
        self.assertEqual(TOOL.check_motion(contract, poses)["check"]["status"], "fail")

    def test_telescoping_both_limits_and_tolerance(self):
        contract, poses = fixture()
        contract["constraints"] = [contract["constraints"][1]]
        for length, expected in ((0.3, "fail"), (0.7, "fail"), (0.34995, "pass"), (0.65005, "pass")):
            with self.subTest(length=length):
                poses[1]["anchors"]["damper_lower"]["position_m"] = [0.2 + length, 0, 0.6]
                report = TOOL.check_motion(contract, poses)
                self.assertEqual(report["results"][1]["status"], expected)

    def test_fixed_anchor_checks_frame_relative_displacement(self):
        contract, poses = fixture()
        poses[1]["anchors"]["lower_mount"]["position_m"] = [0, 0.01, 0]
        report = TOOL.check_motion(contract, poses)
        found = next(r for r in report["results"] if r["pose_id"] == "authored_bump" and r["kind"] == "fixed_anchor" and r["anchor_ids"] == ["lower_mount"])
        self.assertEqual(found["status"], "fail")
        self.assertAlmostEqual(found["residual_m"], 0.01)

    def test_missing_pose_cannot_pass(self):
        contract, poses = fixture()
        report = TOOL.check_motion(contract, poses[:1])
        self.assertEqual(report["check"]["status"], "unverified")
        self.assertEqual(report["check"]["counts"]["unverified"], 4)

    def test_missing_baseline_leaves_dependent_checks_unverified(self):
        contract, poses = fixture()
        report = TOOL.check_motion(contract, poses[1:])
        self.assertEqual(report["check"]["status"], "unverified")
        bump = [r for r in report["results"] if r["pose_id"] == "authored_bump"]
        self.assertEqual([r["status"] for r in bump], ["unverified", "pass", "unverified", "unverified"])

    def test_missing_or_unsupported_anchor_cannot_pass(self):
        for mode in ("missing", "unverified", "unknown"):
            with self.subTest(mode=mode):
                contract, poses = fixture()
                if mode == "missing":
                    del poses[1]["anchors"]["outer_ball_joint"]
                else:
                    poses[1]["anchors"]["outer_ball_joint"]["status"] = mode
                report = TOOL.check_motion(contract, poses)
                self.assertEqual(report["check"]["status"], "unverified")

    def test_degenerate_baseline_link_remains_unverified(self):
        contract, poses = fixture()
        poses[0]["anchors"]["outer_ball_joint"]["position_m"] = [0, 0, 0]
        report = TOOL.check_motion(contract, poses)
        self.assertEqual(report["check"]["status"], "unverified")
        self.assertTrue(all(r["status"] == "unverified" for r in report["results"] if r["kind"] == "rigid_link"))

    def test_failed_and_missing_checks_are_both_retained(self):
        contract, poses = fixture()
        poses[1]["anchors"]["outer_ball_joint"]["position_m"] = [0.6, 0, 0]
        del poses[1]["anchors"]["damper_lower"]
        report = TOOL.check_motion(contract, poses)
        self.assertEqual(report["check"]["status"], "fail")
        self.assertEqual(report["check"]["counts"]["fail"], 1)
        self.assertEqual(report["check"]["counts"]["unverified"], 1)

    def test_extra_pose_is_recorded_without_expanding_scope(self):
        contract, poses = fixture()
        extra = copy.deepcopy(poses[0])
        extra["pose_id"] = "unrequested"
        extra["anchors"]["outer_ball_joint"]["position_m"] = [9, 0, 0]
        report = TOOL.check_motion(contract, poses + [extra])
        self.assertEqual(report["unused_pose_ids"], ["unrequested"])
        self.assertEqual(report["check"]["counts"]["pass"], 8)

    def test_producer_pass_flags_do_not_override_positions(self):
        contract, poses = fixture()
        poses[1]["check"] = {"status": "pass"}
        poses[1]["stage"] = {"readiness": "ready"}
        poses[1]["anchors"]["outer_ball_joint"]["position_m"] = [0.6, 0, 0]
        self.assertEqual(TOOL.check_motion(contract, poses)["check"]["status"], "fail")

    def test_input_objects_are_not_mutated(self):
        contract, poses = fixture()
        before = copy.deepcopy((contract, poses))
        TOOL.check_motion(contract, poses)
        self.assertEqual((contract, poses), before)

    def test_wrong_frame_and_coordinate_system_are_rejected(self):
        for key, value in (("frame_id", "wrong_frame"), ("coordinate_system", "centimeters")):
            contract, poses = fixture()
            poses[1][key] = value
            with self.assertRaises(TOOL.MotionError):
                TOOL.check_motion(contract, poses)

    def test_duplicate_and_case_only_pose_ids_are_rejected(self):
        contract, poses = fixture()
        for value in ("neutral", "NEUTRAL", "AUTHORED_BUMP"):
            candidate = copy.deepcopy(poses)
            candidate[1]["pose_id"] = value
            with self.subTest(value=value), self.assertRaises(TOOL.MotionError):
                TOOL.check_motion(contract, candidate)

    def test_invalid_contract_fields_and_ids_are_rejected(self):
        changes = [lambda c: c.update(extra=True), lambda c: c.update(required_pose_ids=[]),
                   lambda c: c.update(baseline_pose_id="not_required"),
                   lambda c: c["constraints"][0].update(anchor_b="lower_mount"),
                   lambda c: c["constraints"][0].update(basis=""),
                   lambda c: c["constraints"][0].update(kind="universal_solver"),
                   lambda c: c["constraints"][1].update(min_length_m=1, max_length_m=0.5),
                   lambda c: c["constraints"].append(copy.deepcopy(c["constraints"][0])),
                   lambda c: c["constraints"][2].update(anchor="LOWER_MOUNT")]
        for change in changes:
            contract, poses = fixture()
            change(contract)
            with self.subTest(change=change), self.assertRaises(TOOL.MotionError):
                TOOL.check_motion(contract, poses)

    def test_booleans_nonfinite_and_bad_positions_are_rejected(self):
        for value in (True, float("nan"), float("inf"), 10**400, "1"):
            contract, poses = fixture()
            poses[0]["anchors"]["lower_mount"]["position_m"][0] = value
            with self.subTest(value=repr(value)), self.assertRaises(TOOL.MotionError):
                TOOL.check_motion(contract, poses)
        contract, poses = fixture()
        contract["constraints"][0]["tolerance_m"] = True
        with self.assertRaises(TOOL.MotionError):
            TOOL.check_motion(contract, poses)

    def test_unknown_anchor_status_never_uses_its_position(self):
        contract, poses = fixture()
        poses[1]["anchors"]["outer_ball_joint"] = {"status": "unverified", "position_m": [0.4, 0, 0], "reason": "instance unsupported"}
        self.assertEqual(TOOL.check_motion(contract, poses)["check"]["status"], "unverified")

    def test_json_duplicate_nonfinite_and_size_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "bad.json"
            for contents in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}'):
                file.write_text(contents)
                with self.subTest(contents=contents), self.assertRaises(TOOL.MotionError):
                    TOOL.read_json(file)
            file.write_bytes(b" " * (TOOL.MAX_BYTES + 1))
            with self.assertRaises(TOOL.MotionError):
                TOOL.read_json(file)

    def test_cli_hashes_actual_bytes_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.json"
            contract_path = ROOT / "assets/motion-contract.example.json"
            command = [sys.executable, str(SCRIPT), "--contract", str(contract_path),
                       "--pose", str(ROOT / "assets/motion-poses/neutral.example.json"),
                       "--pose", str(ROOT / "assets/motion-poses/bump.example.json"), "--output", str(target)]
            first = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            report = json.loads(target.read_text())
            self.assertEqual(report["provenance"]["contract_sha256"], hashlib.sha256(contract_path.read_bytes()).hexdigest())
            before = target.read_bytes()
            second = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(second.returncode, 2)
            self.assertEqual(before, target.read_bytes())

    def test_cli_missing_pose_is_unverified_and_retains_report(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.json"
            result = subprocess.run([sys.executable, str(SCRIPT), "--contract", str(ROOT / "assets/motion-contract.example.json"),
                                     "--output", str(target)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertEqual(json.loads(target.read_text())["check"]["counts"]["unverified"], 8)

    def test_exclusive_writer_refuses_dangling_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.json"
            path.symlink_to(Path(directory) / "missing.json")
            with self.assertRaises(FileExistsError):
                TOOL.write_new_json(path, {"test": True})
            self.assertTrue(path.is_symlink())
            self.assertEqual(list(Path(directory).glob(".vehicle-motion-*")), [])


if __name__ == "__main__":
    unittest.main()
