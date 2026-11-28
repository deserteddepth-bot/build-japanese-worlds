"""Run with Blender --background --factory-startup --python-exit-code 1 --python this_file."""
import copy
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import unittest

import bpy

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("route_visibility", ROOT / "scripts/blender_route_visibility.py")
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def contract():
    return {"schema_version": "1.0", "operation_id": "test-operation", "route_id": "test-route",
            "frame_id": "authored-test-frame", "meters_per_blender_unit": 1,
            "scale_basis": "Synthetic fixture: the cube is two meters wide",
            "cameras": [{"id": "front", "position_m": [0, -10, 0], "target_m": [0, 0, 0],
                         "up": [0, 0, 1], "fov_y_deg": 60, "aspect": 16/9, "height_px": 1080}],
            "targets": [{"id": "building/front", "object_names": ["Target"]}]}


class RouteSurveyTests(unittest.TestCase):
    def setUp(self):
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        for collection in list(bpy.data.collections):
            if collection.name.startswith("Fixture"):
                bpy.data.collections.remove(collection)
        bpy.ops.mesh.primitive_cube_add(size=2)
        self.cube = bpy.context.object
        self.cube.name = "Target"
        bpy.context.view_layer.update()

    def target(self, data=None):
        return TOOL.survey(data or contract())["targets"][0]

    def test_visible_cube_and_analytic_projection(self):
        result = self.target()
        self.assertEqual(result["status"], "visible")
        self.assertGreater(result["cameras"][0]["target_hits"], 0)
        expected = 1080/(9*math.tan(math.radians(30)))
        self.assertAlmostEqual(result["max_projected_height_px"], expected, places=3)

    def test_solid_occluder_does_not_certify_invisibility(self):
        bpy.ops.mesh.primitive_cube_add(size=2, location=(0, -5, 0))
        bpy.context.object.scale = (3, .2, 3)
        bpy.context.view_layer.update()
        report = TOOL.survey(contract())
        self.assertEqual(report["targets"][0]["status"], "not_observed")
        self.assertEqual(report["targets"][0]["direct_detail_priority"], "review")
        self.assertEqual(report["check"]["status"], "unverified")

    def test_target_behind_camera(self):
        self.cube.location.y = -20
        bpy.context.view_layer.update()
        result = self.target()
        self.assertEqual(result["status"], "not_observed")
        self.assertEqual(result["max_projected_height_px"], 0)

    def test_target_outside_frustum(self):
        self.cube.location.x = 100
        bpy.context.view_layer.update()
        self.assertEqual(self.target()["status"], "not_observed")

    def test_second_route_sample_reveals_target(self):
        data = contract()
        data["cameras"][0]["target_m"] = [0, -20, 0]
        other = copy.deepcopy(contract()["cameras"][0])
        other["id"] = "return"
        data["cameras"].append(other)
        result = self.target(data)
        self.assertEqual(result["visible_camera_count"], 1)
        self.assertEqual(result["route_sample_count"], 2)

    def test_explicit_metric_scale(self):
        normal = self.target()["max_projected_height_px"]
        self.cube.scale = (100, 100, 100)
        bpy.context.view_layer.update()
        data = contract()
        data["meters_per_blender_unit"] = .01
        result = self.target(data)
        self.assertEqual(result["status"], "visible")
        self.assertAlmostEqual(result["max_projected_height_px"], normal, places=3)

    def test_missing_target_is_unknown(self):
        data = contract()
        data["targets"][0]["object_names"] = ["Missing"]
        result = self.target(data)
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["direct_detail_priority"], "priority")

    def test_mixed_supported_and_missing_stays_unknown(self):
        data = contract()
        data["targets"][0]["object_names"].append("Missing")
        result = self.target(data)
        self.assertGreater(result["visible_camera_count"], 0)
        self.assertEqual(result["status"], "unknown")

    def test_hidden_mesh_is_unknown(self):
        self.cube.hide_set(True)
        self.assertEqual(self.target()["status"], "unknown")

    def test_instance_target_is_not_silently_supported(self):
        collection = bpy.data.collections.new("FixtureInstances")
        collection.objects.link(self.cube)
        instance = bpy.data.objects.new("FixtureInstancer", None)
        instance.instance_type = "COLLECTION"
        instance.instance_collection = collection
        bpy.context.scene.collection.objects.link(instance)
        bpy.context.view_layer.update()
        self.assertEqual(self.target()["status"], "unknown")

    def test_evaluated_modifier_geometry(self):
        before = self.target()["geometry"][0]
        modifier = self.cube.modifiers.new("FixtureBevel", "BEVEL")
        modifier.width = .1
        modifier.segments = 2
        bpy.context.view_layer.update()
        after = self.target()["geometry"][0]
        self.assertGreater(after["vertices"], before["vertices"])
        self.assertNotEqual(after["sha256"], before["sha256"])

    def test_near_plane_crossing_is_explicit(self):
        data = contract()
        data["cameras"][0]["position_m"] = [0, 0, 0]
        data["cameras"][0]["target_m"] = [0, 1, 0]
        result = self.target(data)
        self.assertTrue(result["cameras"][0]["near_plane_crossing"])

    def test_read_only_scene_and_temp_mesh_cleanup(self):
        counts = (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.materials))
        matrix = self.cube.matrix_world.copy()
        mesh = self.cube.data
        self.target()
        self.assertEqual(counts, (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.materials)))
        self.assertEqual(self.cube.matrix_world, matrix)
        self.assertEqual(self.cube.data, mesh)

    def test_duplicate_ids_rejected(self):
        for key in ("cameras", "targets"):
            data = contract()
            data[key].append(copy.deepcopy(data[key][0]))
            with self.assertRaises(ValueError):
                TOOL.validate_contract(data)

    def test_nonfinite_boolean_and_degenerate_camera_rejected(self):
        for value in (float("nan"), float("inf"), True, 0):
            data = contract()
            data["meters_per_blender_unit"] = value
            with self.assertRaises(ValueError):
                TOOL.validate_contract(data)
        data = contract()
        data["cameras"][0]["up"] = [0, 1, 0]
        with self.assertRaises(ValueError):
            TOOL.validate_contract(data)

    def test_unknown_contract_fields_rejected(self):
        data = contract()
        data["silently_delete_unseen"] = True
        with self.assertRaises(ValueError):
            TOOL.validate_contract(data)

    def test_exclusive_output_and_cli_input_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/"input.json"
            output = Path(directory)/"output.json"
            source.write_text(json.dumps(contract()))
            TOOL.main(["--input", str(source), "--output", str(output)])
            report = json.loads(output.read_text())
            self.assertEqual(len(report["input_sha256"]), 64)
            self.assertEqual(report["run"]["status"], "completed")
            previous = output.read_bytes()
            with self.assertRaises(ValueError):
                TOOL.main(["--input", str(source), "--output", str(output)])
            self.assertEqual(output.read_bytes(), previous)

    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=TOOL._unique_object)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run this synthetic fixture suite only in a fresh background Blender process")
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(RouteSurveyTests))
    if not result.wasSuccessful():
        raise RuntimeError("Route visibility fixture suite failed")
