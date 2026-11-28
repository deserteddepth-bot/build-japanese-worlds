# Conditional reference-camera fitting

Use `scripts/camera_fit.py` to refine a camera candidate against **supplied, known 3D landmarks and their manually annotated image correspondences**, with fixed known pinhole intrinsics and a plausible camera seed. Run it outside Blender. It writes a report and candidate transform; it never opens or modifies a scene.

This is a local pose-fitting tool, not a single-image architectural reconstruction system. Do not describe its output as a uniquely recovered building, measured hidden depth, detected landmarks, calibrated lens, or verified photograph match. The reconstruction remains conditional on the geometry, correspondence identities, intrinsics, image processing, and search bounds supplied by the project.

## Contents

1. Prepare defensible correspondences
2. Run and inspect the result
3. Input schema and example
4. Projection and crop conventions
5. Numerical method and diagnostic limits
6. Output and evidence integration
7. Blender candidate conventions
8. Executed coverage and sources

## 1. Prepare defensible correspondences

Establish coarse architectural geometry from measured dimensions or an explicitly labeled hypothesis. Select identifiable intersections such as facade corners, parapet returns, sill corners, or road/building junctions. Use landmarks distributed across the target image and across genuinely different depths. Do not place every point on one facade and pretend the arrangement establishes hidden building depth.

Require at least eight fit landmarks and three held-out landmarks. Declare the split before fitting. Keep the held-out coordinates out of the optimization and candidate selection. If repeatedly adjusting geometry, intrinsics, or bounds after inspecting those residuals, create a fresh independent validation split or source view and record that the previous split was used for tuning.

Supply all coordinates in one identified, right-handed Blender world frame with Z up, using `m`, `cm`, or `mm`. The script does not establish physical scale; multiplying geometry, camera translation, bounds, and the depth floor by the same factor leaves the projection unchanged. Establish the relationship between this frame and an existing scene separately.

Supply intrinsics for the exact identified **source** image. Use an already rectified/undistorted pinhole image with the corresponding rectified camera matrix. Raw lens-distorted photographs, unknown intrinsics, skew, panoramas, orthographic views, rolling shutter, EXIF rotation, image warps, and focal estimation are unsupported. An EXIF focal length alone is not the full matrix. Do not silently substitute an assumed principal point or turn off an observed distortion to satisfy the schema.

Record actual crop and resize operations. Place annotations on the resulting target frame. A crop changes the principal point; a resize changes focal lengths and principal point coordinates. The script derives target intrinsics from the source metadata and the declared mapping. It cannot verify that the photograph was processed as claimed.

Choose a plausible seed camera and narrow, justified center/orientation bounds. A camera previously aligned by vanishing directions and coarse framing is a useful starting point. Keep alternative geometry or camera hypotheses separate. A small residual for one hypothesis does not establish that its depths or intrinsics are correct.

## 2. Run and inspect the result

Require Python 3.10 or newer, NumPy, and SciPy. Inspect installed versions first; the helper does not install packages. OpenCV is not required. Its documented PnP conventions inform the projection model; SciPy provides the executed numerical solver. The implementation was exercised with NumPy 2.3.5 and SciPy 1.17.0.

```bash
python /absolute/skill/scripts/camera_fit.py \
  --input /absolute/project/qa/camera_contract.json \
  --output /absolute/project/qa/camera_fit_op021.json \
  --operation-id op-021
```

Resolve the real paths. Choose a fresh output filename. The helper refuses an existing file, a symbolic-link output, an input/output collision, and a non-JSON output. It writes by atomic creation without replacement. No `--overwrite` flag exists. Input is limited to 5 MiB and 1,000 landmarks; duplicate JSON keys, unknown schema fields, nonfinite numbers, and malformed coordinates are rejected.

Inspect the successful process, expected operation ID, fresh run UUID, input SHA-256, scope, `run.status`, `check.status`, `candidate.status`, residuals, outlier IDs, and diagnostics. A report's existence is insufficient. No camera is applied, including when the check passes.

| Exit | Meaning |
|---|---|
| `0` | The fit/report completed; the check can still be `fail` or `unverified` |
| `2` | Invalid input, missing dependency, numerical exception, or output failure; inspect the structured summary/report |
| `3` | No converged candidate with positive fit-landmark depth |

Argument-parser failures print normal command-line usage and may produce no JSON. Other failures write a `run.status=failed`, `check.status=blocked` report when a safe, fresh output path is available. Never accept a candidate from a failed operation.

## 3. Input schema and example

Use schema version string `"1.0"`. All fields below are required unless marked optional. Unknown fields are errors so a misspelled tolerance or frame declaration cannot be silently ignored.

| Object | Contract |
|---|---|
| `scope` | Nonempty `scene_revision`, `contract_version`, `dependency_digest`; supplied provenance, not a computed scene digest |
| `world` | Nonempty `frame_id` and `provenance`; `units` is `m`, `cm`, or `mm`; `axes` is `blender_right_handed_z_up` |
| `image` | Target `frame_id`, `size_px`; `source_frame_id`, `source_size_px`; integer `crop_xywh_px`; the exact mapping and pixel convention below |
| `intrinsics` | `frame_id` and `image_size_px` match the source; positive `fx_px`, `fy_px`; finite `cx_px`, `cy_px`; `distortion_model=none`; nonempty `provenance` |
| `landmarks` | Array of unique `id`, `world: [x,y,z]`, `image_px: [u,v]`, and `role: fit` or `holdout` |
| `pose_seed` | `camera_center_world: [x,y,z]` and proper orthonormal `world_to_cv_rotation_matrix: [[...],[...],[...]]` with determinant +1 |
| `bounds` | `camera_center_world.lower/upper` strictly enclose the seed; `rotation_delta_degrees: [dx,dy,dz]` gives positive symmetric component bounds, each at most 45 degrees |
| `solver` | Positive `robust_scale_px`, `outlier_threshold_px >= robust_scale_px`, `min_depth_world`; optional `starts` 2–25 (default 9), `seed` uint32 (default 0), `max_nfev` 20–5,000 (default 600) |
| `tolerance` | Optional complete object: nonnegative `fit_inlier_rmse_px`, `holdout_rmse_px`, `holdout_max_px`, `max_fit_outlier_fraction` in 0–0.49 |

Rotation bounds apply to components of a rotation vector around the supplied seed, not to Blender Euler angles. All camera-center coordinates and depth limits use `world.units`. Center-bound widths must lie between `1e-9` and `1000` times the diagonal extent of the fit landmarks. The positive depth floor must be at least `1e-8` times that extent. These numerical guards are not architectural standards.

Use this complete synthetic example to understand the schema. It depicts two depths with a camera at `[0,-10,4]`, looking along world +Y. Its coordinates, camera, and tolerance are illustrative and do not calibrate a real photograph.

```json
{
  "schema_version": "1.0",
  "scope": {
    "scene_revision": "synthetic-001",
    "contract_version": "camera-contract-001",
    "dependency_digest": "synthetic-geometry-001"
  },
  "world": {
    "frame_id": "district-world",
    "units": "m",
    "axes": "blender_right_handed_z_up",
    "provenance": "Synthetic known coordinates"
  },
  "image": {
    "frame_id": "source-001",
    "size_px": [1200, 800],
    "source_frame_id": "source-001",
    "source_size_px": [1200, 800],
    "crop_xywh_px": [0, 0, 1200, 800],
    "mapping": "crop_then_resize_half_pixel",
    "pixel_convention": "opencv_integer_centers"
  },
  "intrinsics": {
    "frame_id": "source-001",
    "image_size_px": [1200, 800],
    "fx_px": 800,
    "fy_px": 800,
    "cx_px": 599.5,
    "cy_px": 399.5,
    "distortion_model": "none",
    "provenance": "Synthetic known pinhole matrix"
  },
  "landmarks": [
    {"id":"a","world":[-3,0,1],"image_px":[359.5,639.5],"role":"fit"},
    {"id":"b","world":[3,0,1],"image_px":[839.5,639.5],"role":"fit"},
    {"id":"c","world":[-3,0,7],"image_px":[359.5,159.5],"role":"fit"},
    {"id":"d","world":[3,0,7],"image_px":[839.5,159.5],"role":"fit"},
    {"id":"e","world":[-3,6,1],"image_px":[449.5,549.5],"role":"fit"},
    {"id":"f","world":[3,6,1],"image_px":[749.5,549.5],"role":"fit"},
    {"id":"g","world":[-3,6,7],"image_px":[449.5,249.5],"role":"fit"},
    {"id":"h","world":[3,6,7],"image_px":[749.5,249.5],"role":"fit"},
    {"id":"i","world":[-2,10,2],"image_px":[519.5,479.5],"role":"holdout"},
    {"id":"j","world":[2,10,6],"image_px":[679.5,319.5],"role":"holdout"},
    {"id":"k","world":[1,10,2],"image_px":[639.5,479.5],"role":"holdout"}
  ],
  "pose_seed": {
    "camera_center_world": [0.2, -10.2, 4.1],
    "world_to_cv_rotation_matrix": [[1,0,0],[0,0,-1],[0,1,0]]
  },
  "bounds": {
    "camera_center_world": {"lower":[-2,-12,2], "upper":[2,-8,6]},
    "rotation_delta_degrees": [8,8,8]
  },
  "solver": {
    "robust_scale_px": 1,
    "outlier_threshold_px": 3,
    "min_depth_world": 0.1,
    "starts": 9,
    "seed": 0,
    "max_nfev": 600
  },
  "tolerance": {
    "fit_inlier_rmse_px": 1,
    "holdout_rmse_px": 1,
    "holdout_max_px": 2,
    "max_fit_outlier_fraction": 0.1
  }
}
```

Omit `tolerance` to measure without an acceptance claim. A completed run then remains `check.status=unverified`, even with negligible residuals. Solver convergence tolerances and the outlier threshold do not replace project acceptance limits.

## 4. Projection and crop conventions

Use the OpenCV convention: camera X right, Y down, Z forward. For world landmark `X`, camera center `C`, world-to-camera rotation `R`, and intrinsics `K`:

```text
X_camera = R @ (X - C)
u = fx * X_camera.x / X_camera.z + cx
v = fy * X_camera.y / X_camera.z + cy
t = -R @ C
```

The image origin is the center of its top-left pixel, `(0,0)`; coordinates increase right and down. Subpixel annotations may occupy the image rectangle `[-0.5,W-0.5] × [-0.5,H-0.5]`. Do not mix normalized image coordinates with pixels. The helper has no skew term or distortion coefficients. OpenCV documents this projection and the distinction between world-to-camera pose and camera position in [C1].

For a source crop `[left, top, crop_width, crop_height]` followed by a half-pixel resize to `[W,H]`, define `sx=W/crop_width`, `sy=H/crop_height`. Apply:

```text
u_target = (u_source - left + 0.5) * sx - 0.5
v_target = (v_source - top  + 0.5) * sy - 0.5
fx_target = fx_source * sx
fy_target = fy_source * sy
cx_target = (cx_source - left + 0.5) * sx - 0.5
cy_target = (cy_source - top  + 0.5) * sy - 0.5
```

This is the helper's declared pixel-center mapping, not a claim that every image editor resizes identically. If an external pipeline uses another convention, convert its image coordinates/intrinsics or reproduce the declared mapping before using this tool. For no resize use `sx=sy=1`; for no crop use the full source rectangle. Give any changed crop or resolution a distinct target frame ID. Intrinsics remain tied to the original source ID and dimensions.

## 5. Numerical method and diagnostic limits

The implementation uses SciPy `least_squares(method="trf", jac="3-point")` with finite box bounds. Optimize a six-parameter local pose: a rotation-vector perturbation left-multiplied onto the seed rotation and a camera-center offset normalized by landmark extent. SciPy's rotation implementation handles the rotation-vector conversion [C2, C3]. The supplied seed and deterministic interior random starts are ranked by their **fit-only** objective.

Apply `soft_l1` to the X and Y pixel residual components, using `robust_scale_px` as its soft transition. Add an unrobustified positive-depth penalty for trial steps. Clamp the trial projection denominator only to keep evaluation finite; accept no result unless its actual depths satisfy the declared floor. Report raw Euclidean image residuals separately. A final outlier is any point whose Euclidean residual exceeds `outlier_threshold_px`; no point is silently deleted or refitted after this classification. Held-out points are evaluated only after selecting the candidate. SciPy documents the bounded local optimizer and loss behavior in [C2].

Reject fit inputs whose centered 3D smallest/largest singular-value ratio is below `0.01`. This deliberately excludes planar and nearly planar landmark configurations. It does not mean that all planar pose problems are unsolvable: specialized planar solvers and multiple-solution handling exist, but this helper does not implement them. OpenCV describes planar IPPE and multi-solution PnP APIs in [C1]. Obtain measured landmarks on another depth plane or use a separately verified planar-pose workflow.

Require fit annotations to span at least 10% of both image dimensions and a normalized-image second/first singular-value ratio of at least `0.05`. Require held-out points to span 5% of both dimensions. Reject duplicate or nearly duplicate 3D and 2D points across both splits. Recheck the fit distribution after classifying outliers; at least eight inliers must remain with supported 3D/image distribution. These are conservative support screens, not calibrated guarantees of identifiability.

Inspect these diagnostics before using a candidate:

- **Cheirality:** every fit and held-out point must be farther than `min_depth_world` in front of the camera. Negative-depth points invalidate the candidate.
- **Boundary contact:** a parameter within `1e-5` of its allowed range relative to range width requires review. A constrained optimum at a boundary can mean the plausible range excludes a better solution.
- **Local conditioning:** finite-difference the inlier image residuals, normalize Jacobian columns, and report singular values. Rank below six at relative threshold `1e-8` requires review. This is a local numerical sensitivity screen, not pose covariance or confidence.
- **Multiple starts:** require at least two converged starts for a passing check. Record all attempts. Report a distinct alternative when its cost is within 1% plus `1e-6` of the best and it differs by more than 0.1 degree or `0.001` times landmark extent in center position. Such a finding requires review; failing to find an alternative does not prove uniqueness.
- **Holdouts and outliers:** inspect all held-out residuals without removing the inconvenient points. Inspect raw fit RMSE alongside inlier RMSE and excluded IDs. A low inlier error can coexist with many incorrect annotations.

`candidate.status` is `rejected` for invalid geometry/cheirality, `review_required` for unresolved numerical warnings, or `fitted` within the declared support. With tolerances, invalidity or residual-limit failure gives `check.status=fail`; unresolved warnings give `unverified`; only a supported candidate satisfying every declared limit gives `pass`. This pass is conditional and narrowly scoped.

## 6. Output and evidence integration

The camera report has schema version `1.0`, distinct from the general evidence helper's schema `2.0`.

| Field | Meaning |
|---|---|
| `run` | Fresh UUID, requested operation ID, tool/version, execution status, installed numerical dependency versions |
| `scope`, `inputs` | Supplied scope and exact contract-file path/SHA-256 |
| `contract` | World, image, intrinsics, seed, bounds, and solver declarations retained after successful validation |
| `check` | Check identity/method, status, tolerances, raw fit/inlier/held-out statistics, outlier IDs, reason, failed tolerance names |
| `candidate` | Camera center, world-to-CV rotation/translation, local rotation delta, target K, frame IDs/units, Blender candidate, `automatically_applied=false` |
| `landmarks` | Observed/projected pixels, signed residuals, Euclidean error, depth, physical-projection flag, threshold flag; fit-only soft-L1 influence weights per axis |
| `diagnostics` | Every solver start, selected start, image/3D spread, depth, bound contact, differential condition, alternative solutions, invalid/review reasons |
| `issues`, `limitations` | Execution errors and explicit scope boundaries |

For a point failing the positive-depth floor, `projection_is_physical=false` and its projection/residual are null. A held-out summary containing any such point has null error statistics plus `invalid_projection_count`; the point is not silently removed to produce a favorable average.

Adapt only this camera check into an evidence-2.0 record when the surrounding project uses `evidence_tools.py`. Read the actual current evidence schema in `runtime.md`. Use this mapping:

1. Require successful execution and the exact expected operation/scope/input hash. Retain the complete report as an evidence artifact and compute its SHA-256 after writing.
2. Create `schema_version="2.0"`; copy the report's `run`, `scope`, `check`, and `inputs`. Use a distinct project check ID if the gate contract requires one. Retain `check.method.id="bounded_soft_l1_landmark_pose"` and its version.
3. Set `evidence` to a report artifact containing its absolute path, SHA-256, and role such as `conditional_camera_fit_report`; copy `limitations`. Do not omit an unverified/failing result or change its status while adapting.
4. Pass that record through the existing gate validator with the explicit project gate contract. A passing camera residual check does not establish architectural fidelity, protected-state preservation, hidden geometry, render quality, clearance, materials, or stage readiness.

If applying a candidate to a scene, treat it as a separate scoped operation. Preserve the comparison camera/crop baseline and verify the actual saved camera projection afterward. This report's input dependency digest is supplied, not a recomputed scene observation.

## 7. Blender candidate conventions

The report gives a Blender `matrix_world` in the supplied world frame and units. Its derivation is:

```text
R_blender_camera_to_world = transpose(R_world_to_cv) @ diag(1,-1,-1)
matrix_world[:3,:3] = R_blender_camera_to_world
matrix_world[:3,3] = C
```

Blender's camera points along its local negative Z with local Y up. The CV-to-Blender sign change preserves a proper rotation. Do not use the CV `t` vector as the Blender camera location. Do not scale this transform independently of the geometry or parent it under an unknown scaled transform.

To derive a seed from an existing rigid, unscaled Blender camera matrix `M`, use `C=M[:3,3]` and `R_world_to_cv=diag(1,-1,-1) @ transpose(M[:3,:3])`. Resolve constraints and parent transforms to the actual evaluated world matrix first; a matrix containing scale or shear is not an admissible rotation.

The optional Blender settings reproduce the target pinhole K using perspective mode, horizontal sensor fit, a **conventional** 36 mm sensor width, lens shift, full output resolution, and pixel aspect `aspect_y/aspect_x=fx/fy`. The 36 mm width and resulting `lens_mm` are an equivalent projection choice, not an estimate of the real sensor or physical lens. No sensor height inference is made.

Convert Blender `world_to_camera_view` coordinates with:

```text
u = W * ndc.x - 0.5
v = H * (1 - ndc.y) - 0.5
```

The half-pixel terms align the image-boundary NDC convention with integer pixel centers. Blender documents NDC origin, depth sign, and inclusion of camera shift and sensor properties in [C4]. Keep render percentage at 100, border/crop-to-border disabled, and use the reported pixel aspect. `settings=null` with an explanatory status means the equivalent lens or pixel aspect lies outside the supported Blender property range; the CV candidate remains available for separate review.

Apply these settings only through the project's ordinary candidate workflow. Verify `world_to_camera_view` or an independently projected render in the installed Blender version. Camera constraints, parenting, lens distortion compositing, render crops, and changing image dimensions can invalidate the projection. The helper does not inspect those scene dependencies.

Set scene-appropriate clipping distances separately. The NDC round-trip does not test clipping, occlusion, rendered visibility, or the appearance of scene geometry.

## 8. Executed coverage and sources

The initial implementation was executed on deterministic synthetic fixtures: exact recovery with 28 fit/12 held-out points, noise plus two gross fit outliers, a wrong held-out annotation, an incorrect supplied focal matrix, full-frame and cropped/nonuniform resize mappings, meter/centimeter frames, negative-depth cases, planar/collinear/clustered/repeated points, invalid frames/crops/rotation/units/nonfinite values, and output collision/symlink protection. Exact held-out maximum residual was below `3e-11` px in that fixture; noisy held-out RMSE was about `0.34` px with both injected outliers reported.

The Blender 4.3.2 background test projected 120 points across full-frame, crop/resize, and centimeter cases using `bpy_extras.object_utils.world_to_camera_view`. Maximum disagreement with the candidate's projection was below `0.00008` px. This verifies these executed numerical conventions; it does not establish arbitrary-scene compatibility or real-photograph accuracy. Keep actual project evidence separate from these implementation fixtures.

Use primary documentation when extending the method:

- **[C1] OpenCV PnP projection, pose conventions, planar methods, multiple solutions, and refinement:** <https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html>
- **[C2] SciPy bounded nonlinear least squares and robust losses:** <https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html>
- **[C3] SciPy rotation-vector conversion:** <https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_rotvec.html>
- **[C4] Blender world-to-camera NDC projection:** <https://docs.blender.org/api/current/bpy_extras.object_utils.html#bpy_extras.object_utils.world_to_camera_view>
- **[C5] Blender camera properties and sensor/shift behavior:** <https://docs.blender.org/manual/en/latest/render/cameras.html>

Do not replace the bounded local fit with a new custom optimization or calibration scheme without a concrete requirement, primary-source review, and corresponding executed tests.
