import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/vehicle_mass_properties.py"
SPEC = importlib.util.spec_from_file_location("vehicle_mass_properties", SCRIPT)
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def fixture():
    return {"schema_version": "1.0", "project_id": "SyntheticBoxes", "operation_id": "mass001",
            "frame_id": "VehicleFrame", "coordinate_system": TOOL.AXES,
            "components": [{"id": name, "owned_mass_ids": [name+"Mass"], "mass_kg": 3,
                            "center_m": [x, 0, 0], "principal_inertia_kg_m2": [2, 2, 2],
                            "principal_frame_xyzw": [0, 0, 0, 1],
                            "provenance": {"kind": "synthetic", "source": "Two uniform cubes",
                                           "scope": "Each cube has side 2 m and mass 3 kg; inertia 2 kg m^2."}}
                           for name, x in (("BoxA", -2), ("BoxB", 2))]}


class MassPropertiesTests(unittest.TestCase):
    def test_two_uniform_boxes_parallel_axis(self):
        result = TOOL.aggregate(fixture())
        self.assertEqual(result["mass_kg"], 6)
        self.assertEqual(result["center_m"], [0, 0, 0])
        self.assertEqual(result["inertia_tensor_about_center_kg_m2"], [[4,0,0],[0,28,0],[0,0,28]])
        self.assertEqual(result["stage"]["readiness"], "unverified")

    def test_unequal_mass_center_and_point_inertia(self):
        data = fixture()
        for e, m, x in zip(data["components"], (1,3), (0,4)):
            e.update(mass_kg=m, center_m=[x,0,0], principal_inertia_kg_m2=[0,0,0])
        result = TOOL.aggregate(data)
        self.assertEqual(result["center_m"], [3,0,0])
        self.assertEqual(result["inertia_tensor_about_center_kg_m2"], [[0,0,0],[0,12,0],[0,0,12]])

    def test_principal_axes_rotate_with_quaternion(self):
        data = fixture()
        data["components"] = data["components"][:1]
        data["components"][0].update(principal_inertia_kg_m2=[1,2,3], principal_frame_xyzw=[0,0,math.sqrt(.5),math.sqrt(.5)])
        inertia = TOOL.aggregate(data)["inertia_tensor_about_center_kg_m2"]
        self.assertAlmostEqual(inertia[0][0],2)
        self.assertAlmostEqual(inertia[1][1],1)
        self.assertAlmostEqual(inertia[2][2],3)
        self.assertAlmostEqual(inertia[0][1],0)

    def test_parallel_axis_off_diagonal_terms(self):
        data = fixture()
        for e, sign in zip(data["components"],(-1,1)):
            e.update(mass_kg=1, center_m=[sign,2*sign,3*sign], principal_inertia_kg_m2=[0,0,0])
        self.assertEqual(TOOL.aggregate(data)["inertia_tensor_about_center_kg_m2"],[[26,-4,-6],[-4,20,-12],[-6,-12,10]])

    def test_translation_invariance(self):
        base = TOOL.aggregate(fixture())
        data = fixture()
        for e in data["components"]:
            e["center_m"] = [a+b for a,b in zip(e["center_m"],(100,-20,5))]
        moved = TOOL.aggregate(data)
        self.assertEqual(moved["center_m"],[100,-20,5])
        self.assertEqual(moved["inertia_tensor_about_center_kg_m2"],base["inertia_tensor_about_center_kg_m2"])

    def test_order_does_not_change_aggregate(self):
        data = fixture()
        data["components"].reverse()
        self.assertEqual(TOOL.aggregate(data),TOOL.aggregate(fixture()))

    def test_missing_inertia_is_not_assumed_zero(self):
        data=fixture()
        data["components"][0].pop("principal_inertia_kg_m2")
        data["components"][0].pop("principal_frame_xyzw")
        result=TOOL.aggregate(data)
        self.assertEqual(result["mass_kg"],6)
        self.assertIsNone(result["inertia_tensor_about_center_kg_m2"])
        self.assertEqual(result["missing_inertia_components"],["BoxA"])

    def test_mass_owner_cannot_appear_in_two_components(self):
        data=fixture()
        data["components"][1]["owned_mass_ids"]=["boxamass"]
        with self.assertRaises(TOOL.ContractError): TOOL.aggregate(data)

    def test_invalid_numeric_and_inertia_inputs(self):
        for key,value in (("mass_kg",True),("mass_kg",0),("mass_kg",float('inf')),
                          ("principal_inertia_kg_m2",[1,1,10]),("principal_inertia_kg_m2",[-1,2,2]),
                          ("principal_frame_xyzw",[0,0,0,0]),("center_m",[0,0,float('nan')])):
            with self.subTest(key=key,value=value):
                data=fixture();data["components"][0][key]=value
                with self.assertRaises(TOOL.ContractError): TOOL.aggregate(data)

    def test_inertia_orientation_pair_required(self):
        data=fixture();data["components"][0].pop("principal_frame_xyzw")
        with self.assertRaises(TOOL.ContractError): TOOL.aggregate(data)

    def test_frame_unknown_fields_and_duplicate_ids(self):
        for operation in (lambda d:d.update(coordinate_system="Unreal_cm"),
                          lambda d:d.update(units="kg"),
                          lambda d:d["components"][1].update(id="boxa")):
            data=fixture();operation(data)
            with self.assertRaises(TOOL.ContractError): TOOL.aggregate(data)

    def test_mass_budget_separate_from_arithmetic(self):
        data=fixture();data["total_mass_range_kg"]=[8,10]
        result=TOOL.aggregate(data)
        self.assertEqual(result["run"]["status"],"completed")
        self.assertEqual(result["check"]["status"],"fail")
        data["total_mass_range_kg"]=[6,6]
        self.assertEqual(TOOL.aggregate(data)["total_mass_range_check"]["status"],"pass")

    def test_cli_hash_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'input.json';dest=Path(tmp)/'output.json'
            source.write_text(json.dumps(fixture()))
            args=[sys.executable,str(SCRIPT),'--input',str(source),'--output',str(dest)]
            run=subprocess.run(args,text=True,capture_output=True)
            self.assertEqual(run.returncode,0,run.stderr)
            result=json.loads(dest.read_text())
            self.assertEqual(result["input_sha256"],hashlib.sha256(source.read_bytes()).hexdigest())
            previous=dest.read_bytes()
            self.assertEqual(subprocess.run(args,capture_output=True).returncode,2)
            self.assertEqual(dest.read_bytes(),previous)

    def test_duplicate_json_and_symlink_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'input.json';source.write_text('{"id":1,"id":2}')
            with self.assertRaises(TOOL.ContractError): TOOL.load(source)
            link=Path(tmp)/'link.json';link.symlink_to(Path(tmp)/'missing.json')
            with self.assertRaises(TOOL.ContractError): TOOL.write_new(link,{})
            self.assertTrue(link.is_symlink())


if __name__ == '__main__':
    unittest.main()
