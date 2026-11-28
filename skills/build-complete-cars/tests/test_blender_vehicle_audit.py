"""Run in fresh Blender --background --factory-startup; never in a working GUI scene."""
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import unittest

try:
    import bpy
    from mathutils import Matrix
except ModuleNotFoundError:
    raise unittest.SkipTest("requires Blender Python")

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("vehicle_audit", ROOT / "scripts/blender_vehicle_audit.py")
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


def contract():
    return {"schema_version": "1.0", "operation_id": "audit-test", "pose_id": "rest", "frame_id": "vehicle",
            "coordinate_system": TOOL.COORDINATES, "meters_per_blender_unit": 1,
            "scale_basis": "Synthetic fixture with a two-meter cube", "area_epsilon_m2": 1e-12,
            "frame": {"persistent_id": "frame"},
            "anchors": [{"id": "hub", "selector": {"persistent_id": "hub"}}],
            "components": [{"id": "body", "selector": {"persistent_id": "body"}, "topology_intent": "closed_shell"}]}


def empty(name, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj["vehicle_id"] = name
    return obj


class VehicleAuditTests(unittest.TestCase):
    def setUp(self):
        if not bpy.app.background:
            raise RuntimeError("fixtures may only run in a disposable background Blender process")
        if bpy.context.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        self.frame = empty("frame")
        self.hub = empty("hub", (2, 1, .5))
        bpy.ops.mesh.primitive_cube_add(size=2)
        self.body = bpy.context.object
        self.body.name = "body"
        self.body["vehicle_id"] = "body"
        bpy.context.scene.frame_set(7, subframe=.25)
        bpy.context.view_layer.update()

    def result(self, doc=None):
        return TOOL.audit(doc or contract())

    def replace_body(self, vertices, faces, edges=()):
        mesh = bpy.data.meshes.new("fixture-mesh")
        mesh.from_pydata(vertices, edges, faces)
        mesh.update()
        self.body.data = mesh
        bpy.context.view_layer.update()

    def test_cube_observation_and_anchor_schema(self):
        report = self.result()
        self.assertEqual(report["anchors"]["hub"]["position_m"], [2, 1, .5])
        body = report["components"]["body"]
        self.assertEqual(body["bounds_frame_m"]["size"], [2, 2, 2])
        self.assertEqual(body["check"]["status"], "pass")
        self.assertEqual(body["topology"]["triangles"], 12)
        self.assertEqual(report["check"]["status"], "unverified")

    def test_rigid_rotated_frame_changes_coordinates_not_world(self):
        self.frame.location = (10, 0, 0)
        self.frame.rotation_euler.z = math.pi / 2
        self.hub.location = (10, 2, .5)
        self.body.location = (10, 2, 0)
        bpy.context.view_layer.update()
        report = self.result()
        self.assertAlmostEqual(report["anchors"]["hub"]["position_m"][0], 2, places=5)
        self.assertAlmostEqual(report["anchors"]["hub"]["position_m"][1], 0, places=5)
        self.assertEqual(report["anchors"]["hub"]["world_position_m"], [10, 2, .5])

    def test_explicit_metric_scale_is_not_inferred_from_scene_units(self):
        bpy.context.scene.unit_settings.scale_length = .01
        doc = contract()
        doc["meters_per_blender_unit"] = .1
        report = self.result(doc)
        self.assertAlmostEqual(report["components"]["body"]["bounds_frame_m"]["size"][0], .2)
        self.assertAlmostEqual(report["anchors"]["hub"]["position_m"][0], .2)
        self.assertFalse(report["metric"]["physical_scale_verified"])

    def test_evaluated_constraint_anchor_and_parent_transform(self):
        target = empty("target", (5, -2, 1))
        constraint = self.hub.constraints.new("COPY_LOCATION")
        constraint.target = target
        bpy.context.view_layer.update()
        self.assertEqual(self.result()["anchors"]["hub"]["position_m"], [5, -2, 1])

    def test_missing_and_duplicate_anchor_ids_remain_unverified(self):
        self.hub["vehicle_id"] = "different"
        report = self.result()
        self.assertEqual(report["anchors"]["hub"]["status"], "unverified")
        self.assertNotIn("position_m", report["anchors"]["hub"])
        self.hub["vehicle_id"] = "hub"
        duplicate = empty("duplicate")
        duplicate["vehicle_id"] = "hub"
        bpy.context.view_layer.update()
        self.assertEqual(self.result()["anchors"]["hub"]["status"], "unverified")

    def test_anchor_requires_empty_and_resolves_names(self):
        doc = contract()
        doc["anchors"][0]["selector"] = {"object_name": "body"}
        self.assertEqual(self.result(doc)["anchors"]["hub"]["status"], "unverified")
        doc["anchors"][0]["selector"] = {"object_name": "hub"}
        self.assertEqual(self.result(doc)["anchors"]["hub"]["status"], "observed")

    def test_scaled_or_reflected_frame_is_rejected(self):
        for scale in ((2, 2, 2), (-1, 1, 1), (1, 2, 1)):
            self.frame.scale = scale
            bpy.context.view_layer.update()
            with self.assertRaises(TOOL.AuditError):
                self.result()

    def test_sheared_frame_is_rejected(self):
        matrix = Matrix.Identity(4)
        matrix[0][1] = .3
        with self.assertRaises(TOOL.AuditError):
            TOOL.rigid_frame(matrix)

    def test_mesh_cannot_be_vehicle_frame(self):
        doc = contract()
        doc["frame"] = {"persistent_id": "body"}
        with self.assertRaises(TOOL.AuditError):
            self.result(doc)

    def test_signed_scale_and_world_reflection_are_recorded(self):
        self.body.scale = (-2, 1, .5)
        bpy.context.view_layer.update()
        body = self.result()["components"]["body"]
        self.assertEqual(body["transform"]["local_scale_signed"], [-2, 1, .5])
        self.assertLess(body["transform"]["evaluated_world_determinant"], 0)
        self.assertEqual(body["bounds_frame_m"]["size"], [4, 2, 1])

    def test_evaluated_modifier_is_measured(self):
        modifier = self.body.modifiers.new("subdivision", "SUBSURF")
        modifier.levels = 1
        bpy.context.view_layer.update()
        body = self.result()["components"]["body"]
        self.assertGreater(body["topology"]["vertices"], len(self.body.data.vertices))
        self.assertLess(body["bounds_frame_m"]["size"][0], 2)

    def test_open_boundary_is_checked_against_requested_intent(self):
        self.replace_body([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [(0,1,2,3)])
        self.assertEqual(self.result()["components"]["body"]["check"]["status"], "fail")
        doc = contract()
        doc["components"][0]["topology_intent"] = "open_surface"
        self.assertEqual(self.result(doc)["components"]["body"]["check"]["status"], "pass")
        doc["components"][0]["topology_intent"] = "diagnostic"
        self.assertEqual(self.result(doc)["components"]["body"]["check"]["status"], "unverified")

    def test_nonmanifold_edge_is_reported(self):
        self.replace_body([(0,0,0),(1,0,0),(0,1,0),(0,0,1),(0,-1,0)], [(0,1,2),(1,0,3),(0,1,4)])
        body = self.result()["components"]["body"]
        self.assertEqual(body["topology"]["edges_with_more_than_two_faces"], 1)
        self.assertEqual(body["check"]["status"], "fail")

    def test_equal_winding_of_adjacent_faces_is_reported(self):
        self.replace_body([(0,0,0),(1,0,0),(0,1,0),(0,0,1)], [(0,1,2),(0,1,3)])
        self.assertEqual(self.result()["components"]["body"]["topology"]["two_face_edges_with_equal_winding"], 1)

    def test_degenerate_triangle_and_wire_data_are_reported(self):
        self.replace_body([(0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,0,0)], [(0,1,2)], [(3,4)])
        body = self.result()["components"]["body"]
        self.assertEqual(body["topology"]["triangles_at_or_below_area_epsilon"], 1)
        self.assertEqual(body["topology"]["wire_edges"], 1)
        self.assertEqual(body["topology"]["vertices_without_faces"], 2)

    def test_empty_or_disabled_mesh_is_unverified(self):
        self.replace_body([], [])
        self.assertEqual(self.result()["components"]["body"]["status"], "unverified")
        self.body.hide_viewport = True
        bpy.context.view_layer.update()
        self.assertEqual(self.result()["components"]["body"]["status"], "unverified")

    def test_render_hidden_mesh_is_observed_with_explicit_flag(self):
        self.body.hide_render = True
        report = self.result()["components"]["body"]
        self.assertEqual(report["status"], "observed")
        self.assertTrue(report["identity"]["hide_render"])

    def test_instance_related_mesh_is_not_silently_counted_as_occurrence(self):
        library = bpy.data.collections.new("audit-instance-fixture")
        library.objects.link(self.body)
        instancer = empty("instancer")
        instancer.instance_type = "COLLECTION"
        instancer.instance_collection = library
        bpy.context.view_layer.update()
        result = self.result()["components"]["body"]
        self.assertEqual(result["status"], "unverified")
        self.assertIn("instance", result["reason"])

    def test_source_pose_selection_and_temp_meshes_are_preserved(self):
        before_vertices = [tuple(v.co) for v in self.body.data.vertices]
        before_matrix = TOOL.rows(self.body.matrix_world)
        before_counts = (len(bpy.data.objects), len(bpy.data.meshes))
        before_pose = (bpy.context.scene.frame_current, bpy.context.scene.frame_subframe)
        before_selection = [obj.name for obj in bpy.context.selected_objects]
        before_active = bpy.context.view_layer.objects.active
        first = self.result()
        for _ in range(3):
            report = self.result()
            self.assertEqual(first["observation_sha256"], report["observation_sha256"])
        self.assertEqual(before_vertices, [tuple(v.co) for v in self.body.data.vertices])
        self.assertEqual(before_matrix, TOOL.rows(self.body.matrix_world))
        self.assertEqual(before_counts, (len(bpy.data.objects), len(bpy.data.meshes)))
        self.assertEqual(before_pose, (bpy.context.scene.frame_current, bpy.context.scene.frame_subframe))
        self.assertEqual(before_selection, [obj.name for obj in bpy.context.selected_objects])
        self.assertEqual(before_active, bpy.context.view_layer.objects.active)

    def test_edit_mode_is_blocked_without_mode_change(self):
        bpy.context.view_layer.objects.active = self.body
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            with self.assertRaises(TOOL.AuditError):
                self.result()
            self.assertEqual(bpy.context.mode, "EDIT_MESH")
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")

    def test_strict_contract_rejects_ambiguous_values(self):
        changes = [("meters_per_blender_unit", True), ("meters_per_blender_unit", 0),
                   ("area_epsilon_m2", float("nan")), ("coordinate_system", "guessed"),
                   ("pose_id", "unsupported.pose"), ("frame_id", "a" * 97)]
        for key, value in changes:
            doc = contract()
            doc[key] = value
            with self.assertRaises(TOOL.AuditError):
                TOOL.validate_contract(doc)
        doc = contract()
        doc["anchors"].append(copy.deepcopy(doc["anchors"][0]))
        with self.assertRaises(TOOL.AuditError): TOOL.validate_contract(doc)
        doc = contract()
        doc["trust_all"] = True
        with self.assertRaises(TOOL.AuditError): TOOL.validate_contract(doc)

    def test_actual_cli_report_uses_input_bytes_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            source, output = Path(temp)/"input.json", Path(temp)/"output.json"
            source.write_text(json.dumps(contract()))
            TOOL.main(["--input", str(source), "--output", str(output)])
            report = json.loads(output.read_text())
            self.assertEqual(report["input_sha256"], hashlib.sha256(source.read_bytes()).hexdigest())
            before = output.read_bytes()
            with self.assertRaises(TOOL.AuditError):
                TOOL.main(["--input", str(source), "--output", str(output)])
            self.assertEqual(output.read_bytes(), before)

    def test_duplicate_json_keys_and_symlink_destination_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)/"input.json"
            source.write_text('{"schema_version":"1.0","schema_version":"2.0"}')
            with self.assertRaises(TOOL.AuditError): TOOL.load_contract(source)
            output = Path(temp)/"output.json"
            output.symlink_to(Path(temp)/"missing.json")
            with self.assertRaises(TOOL.AuditError): TOOL.write_new_json(output, {"test": True})
            self.assertTrue(output.is_symlink())


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Use a fresh background Blender process for these destructive test fixtures")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(VehicleAuditTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise RuntimeError("vehicle audit fixture failure")
