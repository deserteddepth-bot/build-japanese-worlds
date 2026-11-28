# Current-pose Blender vehicle audit

Use `scripts/blender_vehicle_audit.py` to observe explicitly identified hardpoint Empties and ordinary mesh components in the current Blender pose. It records evaluated anchor locations, geometry bounds, selected topology diagnostics and limited provenance. It never changes the timeline, moves objects, creates anchors, assigns IDs, repairs topology or saves the scene.

The implementation passed **23 tests in Blender 4.3.2** using disposable fixtures. This establishes the tested observation behavior, not a reconstructed car, collision clearance, good reflections, a working engine, soft-body stability or a successful game import.

## Contents

1. Prepare the frame and contract
2. Run a current-pose observation
3. Read anchors and mesh results
4. Understand topology intent
5. Bind the report to later checks
6. Scope, failures and tests

## 1. Prepare the frame and contract

Begin in Object Mode in the intended scene and view layer. Observe the current file and unsaved changes before choosing whether to run in a live session or on a saved file. A background process opening a `.blend` observes that saved file; it does not see later unsaved GUI edits.

Provide one explicit vehicle-frame Empty whose local axes mean **X forward, Y left, Z up**. The script checks that its evaluated world matrix is rigid, orthonormal, right-handed and unit scale within a numerical tolerance of `1e-6`. It cannot establish that the author's chosen X axis physically points toward the vehicle's nose. Translation and rotation are allowed; frame reflection, scale and shear are rejected. Metric conversion is separate from the frame matrix.

Provide explicit anchor Empties at the intended hardpoints. They may follow constraints or a parent, because the helper reads their evaluated locations. It does not infer a hub from a tire's bounds, interpret bone names, discover suspension joints, or treat a mesh origin as a measured mounting point. Author or review those attachments before calling the observation evidence of a mechanical interface.

Use [blender-audit.example.json](../assets/blender-audit.example.json) as an illustrative shape, replacing its IDs and scale assumption with the actual project. None of its object IDs identify bundled geometry.

The top-level contract requires these exact fields:

| Field | Meaning |
|---|---|
| `schema_version` | Exactly `"1.0"` |
| `operation_id`, `pose_id`, `frame_id` | Stable author-supplied labels, starting with an ASCII letter, followed by at most 95 ASCII letters, digits, `_`, or `-`; anchor/component IDs use the same syntax |
| `coordinate_system` | Exactly `"right_handed_x_forward_y_left_z_up_m"` |
| `meters_per_blender_unit` | Explicit finite positive conversion, supported range `1e-9` through `1e6` |
| `scale_basis` | Nonempty text describing the actual measured or authored scale basis |
| `frame` | Exactly one `object_name` or `persistent_id` selector |
| `anchors` | Up to 512 `{id, selector}` declarations |
| `components` | Up to 256 `{id, selector, topology_intent}` declarations |
| `area_epsilon_m2` | Explicit finite nonnegative triangle-area threshold, supported range 0 through 1 square meter; choose an appropriate numerical threshold for the project |

Optional `id_property` selects the persistent string property, defaulting to `vehicle_id`. A selector contains exactly one exact object name or persistent string ID. It must resolve uniquely in the current view layer. Duplicate requested observation IDs differing only in letter case are rejected; persistent-property matching itself is exact. Keep identities stable through local revisions.

At least one anchor or component is required. Unknown contract fields, duplicate JSON keys, invalid numbers and boolean substitutes for numbers are rejected. Input files are limited to 4 MiB. The tool does not silently use Blender's scene unit label as physical calibration: it records `scene.unit_settings.scale_length` and uses the explicit conversion you supplied. `physical_scale_verified` remains false.

## 2. Run a current-pose observation

On a saved candidate, resolve real absolute paths and run:

```bash
blender --background "/absolute/project/car-candidate.blend" \
  --python-exit-code 1 \
  --python "/absolute/skill/scripts/blender_vehicle_audit.py" -- \
  --input "/absolute/project/qa/audit-rest-contract.json" \
  --output "/absolute/project/qa/audit-rest-001.json"
```

Keep `--python-exit-code 1` before `--python` so a Python failure becomes a failed process. Every output filename must be new. The writer refuses existing files and symlinks and publishes a completed JSON through an exclusive filesystem link. If the destination filesystem does not support the required link operation, preserve the failure and use a supported output location; do not weaken overwrite protection.

For a live Blender session, use its approved Python execution surface to call the same `main([...])` function or `audit(contract)` entry point. Use the current requested pose already established through normal project operations. This helper deliberately does not select frames or step a simulation. One `pose_id` is a caller label for one observed state, not proof that a full articulation occurred.

The CLI prints a compact summary. Exit success means the observation and report write completed. Always inspect `coverage`, individual result statuses and `topology_failures`; completed execution can contain missing objects or failed declared topology checks. The overall `check.status` stays `unverified` because this report does not establish complete vehicle readiness.

## 3. Read anchors and mesh results

The output preserves `schema_version`, `operation_id`, `pose_id`, `frame_id`, `coordinate_system`, input digest and digest mode. It records the file path, dirty flag, current scene/view layer, current frame/subframe, Blender version, explicit metric basis and evaluated frame matrix.

The anchor map has the shared snapshot form:

```json
"anchors": {
  "hub-fl": {
    "status": "observed",
    "position_m": [1.3, 0.76, 0.31],
    "world_position_m": [1.3, 0.76, 0.31],
    "identity": {"name": "Hub_FL", "type": "EMPTY"}
  }
}
```

The example omits some identity fields for readability and its dimensions are synthetic. `position_m` is relative to the declared vehicle frame. `world_position_m` uses Blender's world frame after nominal metric conversion. A missing, ambiguous, disabled or unsupported anchor gets `status: "unverified"` and a reason, without a position. Later checks must never substitute zero for a missing point.

Mesh components must be ordinary `MESH` objects. The helper obtains the evaluated object and a temporary mesh, then releases the temporary mesh in a `finally` block. Blender documents that evaluated access includes modifiers and that `to_mesh()` results are temporary object-owned data. [B1, B2] Bounds come from actual evaluated vertices rather than source bounds or an unevaluated control cage.

Each supported component records world and vehicle-frame axis-aligned metric bounds, vertex/edge/polygon/triangle counts, an ordered evaluated position/topology hash, identity, and transform diagnostics. Signed local scale remains the object's authored `scale`; evaluated world column lengths, determinant and a shear flag are reported separately. A reflected world transform is detectable from the determinant. The script does not invent a unique signed world-scale decomposition when rotations, parenting or shear make that interpretation ambiguous.

Meshes hidden from rendering can still be useful collision or packaging resources, so `hide_render` is recorded rather than rejected. View-layer hiding is also recorded. Objects disabled with `hide_viewport` or absent from the active view layer are unverified. Instance-related sources and instancers are outside occurrence coverage and are conservatively unverified; the helper does not collapse several occurrences into one vehicle part.

## 4. Understand topology intent

Choose intent per resource. A visual panel can be an intentional open surface. A specifically requested closed collision proxy may need a closed shell. A diagnostic observation need not impose either expectation.

| Intent | What the implemented check requires |
|---|---|
| `closed_shell` | No boundary or wire edges; no edge with more than two incident faces; consistent traversal at two-face edges; every vertex referenced by a face; no repeated face vertices; no triangulated area at or below the supplied epsilon; at least one polygon |
| `open_surface` | The same bounded checks, while allowing boundary edges |
| `diagnostic` | Records these diagnostics without issuing a topology pass |

The helper uses polygon edge incidence and a temporary triangulation, whose API is documented by Blender. [B3] These checks do **not** prove vertex-manifoldness, outward orientation, absence of duplicate overlapping shells, self-intersection, watertight volume, uniform thickness, mesh-to-mesh containment, collision, curvature continuity or appropriate soft-body elements. A two-component shell touching at one vertex can pass the implemented edge tests while being unsuitable for a particular solver.

The triangle-area epsilon is an explicit numerical criterion for this observation. It is not a universal minimum automotive feature size. A topology pass under this guide is never a substitute for a solver's mesh prerequisites or the visual review in [body-surfaces.md](body-surfaces.md).

## 5. Bind the report to later checks

Keep the contract and the completed report as immutable evidence. The CLI hashes the actual input bytes. `audit(contract)` without an explicit source hash uses canonical JSON and says so. When calling the Python function with a supplied input hash, the caller is responsible for binding that hash to the source bytes; the function does not reopen them.

The evaluated geometry hash covers ordered vehicle-frame vertex positions, edges and polygon boundaries. It does not include UVs, shading normals, materials, texture contents, rig state or a complete scene. `observation_sha256` combines the reported frame, metric, anchors and components for repeatable comparison, excluding the timestamp. Neither digest is a certificate of an unchanged project or a saved-file byte hash.

For kinematic checks, collect independently identified current-pose reports for the required states and use the separate motion contract helper. Missing or unsupported anchors remain unverified. A distance match between supplied points can support that specific linkage observation; it cannot establish that the modeled suspension physically moves along the complete intended path.

For visual gates, retain actual renders alongside the report. A frame label, bounds match, or closed-shell check cannot establish correct car proportions, paint reflections, an acceptable interior or useful damage behavior. Bind evidence to the actual source revision and its relevant dependencies through the project's evidence records.

## 6. Scope, failures and tests

A malformed contract, invalid frame, wrong mode or unavailable Blender API stops the operation. Missing or unsupported declared anchors/components are reported individually as unverified; an empty evaluated mesh is also unverified. Processing is limited to one million evaluated vertices per component and four million across supported components. Limits produce unverified component coverage, not a partial mesh represented as complete. The helper does not observe other poses, render-only subdivision, an unopened file, or another application.

Run its disposable fixture suite only in a fresh background process:

```bash
blender --background --factory-startup --python-exit-code 1 \
  --python "/absolute/skill/tests/test_blender_vehicle_audit.py"
```

The 23 tests cover metric/frame coordinates, evaluated constraints and modifiers, scaled/sheared/reflected frame rejection, signed component scale, missing/duplicate selectors, unsupported instances, topology intents and defects, source pose/selection preservation, temporary-mesh cleanup, strict input, real CLI report generation and overwrite refusal. They create and remove fixture objects in their own background process. Host-Python test discovery skips this suite because it requires Blender.

## API sources

- **B1:** [Blender 4.3 dependency graph examples](https://docs.blender.org/api/4.3/bpy.types.Depsgraph.html).
- **B2:** [Blender 4.3 Object API](https://docs.blender.org/api/4.3/bpy.types.Object.html), `to_mesh()` and `to_mesh_clear()`.
- **B3:** [Blender Mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html), `calc_loop_triangles()`.

Source mechanisms were checked against official indexed documentation and the installed Blender runtime. The actual fixture execution used Blender 4.3.2; another installed version must be checked before relying on identical API behavior.
