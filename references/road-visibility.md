# Detail allocation from a road camera

## Contents

1. Establish the camera contract
2. Survey ordinary Blender meshes
3. Interpret the observations
4. Allocate detail without damaging the scene
5. Validate the tool and the actual project

## 1. Establish the camera contract

Use the intended player's camera route, not a convenient modeling viewport, to allocate expensive architectural work. Record lane/path, camera height and orientation, field of view, aspect ratio, output size, expected speed, look freedom, and meaningful encounters. Include approach, closest passage, receding view, bends, entrances, stops, and alternate cameras permitted by the brief. A single front view does not describe an entire drive.

Keep a fixed inspection route for comparable revisions. Increase sample density where parallax, occlusion, curvature or a new opening changes what is visible. Choose sampling from a concrete risk; no fixed distance interval establishes complete coverage. Check the final moving camera in Unreal even when Blender observations are available.

Establish physical scale and the relationship between the Blender and Unreal coordinate frames. Do not infer meters from pixel ratios or silently assume the two applications share axis and unit conventions. The helper below uses an explicitly supplied number of meters per Blender unit and camera positions in that metric Blender world frame. It never converts them to Unreal transforms.

Distinguish direct player visibility from indirect contribution. An unseen wall can cast a shadow, block sky light, appear in wet-road or window reflections, or prevent an illuminated room from leaking through the building. Retain the geometry required for those effects. Simplify expensive invisible ornament only after the intended engine behavior is inspected.

## 2. Survey ordinary Blender meshes

Use `scripts/blender_route_visibility.py` to obtain bounded evidence from the current saved scene or the Blender process in which it runs. It reads the active dependency graph and does not modify the scene, select objects, change a camera, save a file, create LODs, or delete hidden geometry.

Start with `assets/route-visibility.example.json`. Replace the authored camera samples, physical scale basis, and object names with actual project values. Keep target IDs semantic and stable, for example `block-a/building-03/street-facade`. Supply separate facade or assembly objects when their priorities differ. A city merged into one object cannot yield a useful per-facade allocation from this helper.

```bash
blender --background "/absolute/project/candidate.blend" \
  --python-exit-code 1 \
  --python "/absolute/skill/scripts/blender_route_visibility.py" -- \
  --input "/absolute/project/qa/route-contract.json" \
  --output "/absolute/project/qa/route-observation-001.json"
```

Use a new output path. Existing files and output symlinks are refused; the input is never overwritten. Keep `--python-exit-code 1` before `--python`.

### Input fields

| Field | Contract |
|---|---|
| `schema_version` | `"1.0"` |
| `operation_id`, `route_id`, `frame_id` | Nonempty identifiers recording this observation and coordinate context |
| `meters_per_blender_unit`, `scale_basis` | Explicit positive conversion and its observed or authored basis |
| `cameras` | One or more supplied pinhole camera samples; no lens distortion, lens shift or orthographic camera support |
| Each camera | `id`, `position_m`, `target_m`, `up`, vertical `fov_y_deg`, width/height `aspect`, integer `height_px` |
| `targets` | Entries containing `id` and a nonempty list of exact `object_names` |
| `surface_samples_per_object` | Optional 2–128 triangle-center samples; default 32 is a computational setting, not a completeness guarantee |
| `near_m` | Optional near-plane distance; default 0.01 m |
| `ray_epsilon_m` | Optional endpoint tolerance; default 0.002 m, not a physical clearance margin |

The camera looks from `position_m` toward `target_m`; `up` defines its vertical orientation. Calibrate these values from actual game-camera requirements. Do not insert generic values and describe the resulting survey as a verified player route. Duplicate IDs, malformed fields, nonfinite numbers, degenerate camera frames, and unreasonable workload sizes are rejected.

### What is measured

For each supported object, the script evaluates its mesh and transform, computes world bounds, and samples evaluated triangle centers. For each camera it projects the bounds and casts first-hit rays toward sample points inside the frustum. It records hits on the target's named objects, per-camera observations, and a target geometry hash.

`max_projected_height_px` is the largest projected bound of any member object in the target. It includes potentially occluded views and becomes a conservative full-height estimate when the bounds cross the near plane. It is not measured silhouette coverage, a count of visible pixels, or the union of all member silhouettes. Use it to rank potential visual importance; inspect the actual image before deciding a modeling or texture budget.

## 3. Interpret the observations

| Result | Meaning and next action |
|---|---|
| `visible` | At least one supplied camera ray hit supported target geometry. Keep the target in the detailed review scope. |
| `not_observed` | No supplied ray hit it. Review camera sampling, thin features, occlusion and indirect effects; do not infer global invisibility. |
| `unknown` | At least one target object was missing, hidden, unsupported or unevaluable. Preserve priority until coverage is resolved, even if other member objects were observed. |

Unrealized instances and instancer/source targets with ambiguous occurrence identity are deliberately unsupported. Use explicitly evaluated ordinary mesh copies in an isolated survey candidate when necessary, retaining the relationship to source instances. Curves, non-mesh objects and render-only geometry are not certified.

Rays treat glass and cutout vegetation as opaque geometry. They do not resolve transmission, alpha masks, two-sided shading, displacement, atmospheric obscuration or reflections. A window-interior or foliage detail may therefore remain important even when this survey does not observe it.

The report records a fresh operation/run identity, the input's byte hash, Blender version, active scene/view layer/frame, explicit scale, and target geometry hashes. The target hashes do not cover every occluder, shader or unsaved scene dependency. Recompute after relevant changes and bind the report to the project's broader dependency/evidence record.

`run.status=completed` means the survey executed. Its overall `check.status` remains `unverified` because it does not certify full-route or Unreal visibility. Do not reinterpret that as a failed script or change it to pass merely to advance a project gate.

## 4. Allocate detail without damaging the scene

Use observations with the reference brief to assign representative hero encounters, normal roadside frontage and background candidates. Keep the classification editable and preserve exceptions where silhouette, reflections, illuminated interiors or a distinctive reference feature demand attention.

For a close readable facade, inspect actual reveals, profiles, sills, panel seams, balcony depths, soffits, attached services, grounded vegetation and window-interior relationships. For middle distance, preserve manufactured rhythm, construction depth, grouped material history and clear large features. For distant content, keep silhouette, massing, major openings, large color regions and correct lighting participation. These are production choices requiring image review, not thresholds hard-coded by the survey.

Pass relevant observations to `detail_manifest.py` through its explicit per-slot visibility fields, retaining source and scope. The supplied-slot planner records priority conservatively; it does not add architectural assets, calculate collision, or automatically reduce detail from a visibility score. Read `detail-manifest.md` for its actual contract.

Place repeated architectural details only at appropriate hosts or attachment anchors. Preserve required road clearance and reference-fixed elements. Add variation through the mechanisms in `urban-detail.md`, then inspect the same route with neutral and intended materials. Keep the source scene editable and use `unreal-worldbuilding.md` for destination review.

## 5. Validate the tool and the actual project

Run the bundled synthetic geometry checks in a fresh disposable background process:

```bash
blender --background --factory-startup --python-exit-code 1 \
  --python "/absolute/skill/tests/test_route_visibility_blender.py"
```

The tests exercise analytic projection, occlusion, alternate camera samples, unit scaling, modifier evaluation, unsupported instances, missing/hidden targets, read-only observation and exclusive output. They do not establish that a user's route was sampled adequately or that the project looks realistic.

For the actual project, inspect reference-matched and route images, record missed visible features, and verify simplified geometry in Unreal under final lighting and movement. Preserve required scope as unverified when the destination engine or relevant views cannot be observed.

Primary implementation references: [Scene ray casting](https://docs.blender.org/api/current/bpy.types.Scene.html#bpy.types.Scene.ray_cast), [evaluated dependency graph examples](https://docs.blender.org/api/current/bpy.types.Depsgraph.html), and [temporary evaluated mesh lifetime](https://docs.blender.org/api/current/bpy.types.Object.html#bpy.types.Object.to_mesh).
