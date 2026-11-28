# Runtime and evidence helpers

Use this reference for actual execution, observation coverage, file contracts, and engine handoff. Discover the installed environment before issuing commands. The examples contain illustrative paths; resolve them to the current skill and project.

## Contents

1. Capability and execution contract
2. Blender observer
3. Landmark measurement
4. Binary-mask comparison
5. Evidence-gate validation
6. Candidate promotion and dependency delivery
7. Engine verification
8. Support boundaries

## 1. Capability and execution contract

Distinguish live-session access, a Blender executable, host Python, renderer access, image inspection, and target-engine access. A Blender executable can operate on a saved candidate without exposing the user's unsaved GUI state.

Run the observer inside Blender. Run evidence tools with Python 3.10 or newer; mask comparison additionally needs Pillow. Landmark arithmetic and gate validation use the standard library. Inspect existing dependencies before installing anything.

For the other bundled operations, read the exact specialist contract: [conditional camera fitting](reference-fitting.md) uses host NumPy/SciPy; [supplied-cell clearance](clearance.md) and the [facade study](assembly-study.md) run inside Blender; [declared dependency snapshots](dependencies.md) use host standard-library Python. Their result schemas and exit codes differ. A camera process can complete successfully while its check fails; inspect structured status in every case.

Use `--python-exit-code 1` before the Blender script argument. Blender's command-line option makes a Python exception visible in the process status; a command reporting exit zero without that safeguard can still have encountered a script exception. See [S12](sources.md).

Choose an operation ID and fresh output path per operation, or record the prior output's run ID before reuse. Require the expected operation ID, a new run ID, successful process status, and the correct structured result. Never accept an old output because it exists. Check argument and parse failures even when no JSON was written.

Keep live writes serialized. Work in candidate files for background mutation. Prefer the data API or BMesh; establish operator context explicitly. A connected add-on that requires the UI event loop is a distinct execution route.

## 2. Blender observer

```bash
blender --background "/absolute/project/candidate.blend" \
  --python-exit-code 1 \
  --python "/absolute/skill/scripts/blender_probe.py" -- \
  --output "/absolute/project/qa/probe_op014.json" \
  --operation-id "op-014" --scene-revision "candidate-014"
```

Optional arguments:

| Argument | Meaning |
|---|---|
| `--scope view-layer` or `--scope scene` | Object inventory scope; the active dependency graph still determines evaluated coverage |
| Repeated `--object NAME` | Select exact object names |
| Repeated `--id VALUE` | Select a unique custom persistent ID |
| `--id-property NAME` | Use an existing ID convention; default `persistent_id` |
| Repeated `--collection NAME` | Intersect selection with recursive active-scene collections |
| `--max-objects N`, `--max-instances N` | Explicit limits; truncation produces partial observation and nonzero exit |

The observer does not assign IDs or change geometry. It records runtime, frame, units, scope, source and evaluated transforms, world bounds, mesh counts, ordered geometry digests, material assignments, instance occurrences, issues, and coverage exclusions.

Its observation schema is `1.0.0`. Top-level `status` is `ok`, `partial`, or `error`; `run.status` states execution. `covered_observation_sha256` summarizes only the covered observation. This schema is intentionally different from the `2.0` check-evidence envelope: an observation is not a passed check.

Interpret these limits explicitly:

- Source geometry covers meshes. Evaluated conversion supports declared mesh-convertible types; read individual statuses for unsupported data.
- Bounds are world-axis-aligned extents, not local facade dimensions or proof of intersection.
- `bounds_nominal_meters` uses scene scale. Verify the physical anchor; default scene settings do not prove actual dimensions.
- Active dependency-graph mode may be `VIEWPORT`. Render-only modifiers and visibility need separate render evidence.
- Instanced occurrences have world matrices. Their evaluation identity is not a durable project identity.
- Ordered mesh digests can change after reordering or version changes without a visible shape change.
- Shader graphs, UV layers, external textures, complete animation/rig state, clearance, and engine behavior are outside the observer's certification.

Read material-slot and face-assignment records as assignments only. A material assigned correctly can still render incorrectly. Do not treat unchanged covered hashes as proof that every protected property is unchanged.

## 3. Landmark measurement

Create two actual annotation files with identical image dimensions and the same approved crop/frame identity:

```json
{
  "coordinate_space": "normalized",
  "frame_id": "front-crop-v1",
  "image_size": [1600, 1000],
  "points": [
    {"id": "roof_left", "xy": [0.25, 0.08], "visibility": "visible", "weight": 1},
    {"id": "opening_left", "xy": [0.36, 0.49], "visibility": "visible", "weight": 1}
  ]
}
```

The numbers illustrate the format; replace them with annotations of the actual source and render. Use `visible`, `occluded`, or `uncertain`. Reference-visible points define the required correspondences. A missing or unusable candidate correspondence prevents a pass. Positive reference weights affect the aggregate; justify them before fitting.

```bash
python3 "/absolute/skill/scripts/evidence_tools.py" landmarks \
  --reference "/absolute/project/qa/reference_landmarks.json" \
  --candidate "/absolute/project/qa/candidate_landmarks.json" \
  --context "/absolute/project/qa/context.json" \
  --check-id "front_projection" --max-rmse 0.01 \
  --output "/absolute/project/qa/front_projection.json"
```

Select the tolerance from the project before running the comparison. The illustrative value above is not a default quality standard.

The tool calculates weighted root-mean-square Euclidean residual in normalized x/y coordinates, median and maximum residual, per-point offsets, and pixel offsets. It does not fit a camera, locate landmarks, rectify perspective, establish metric scale, or verify the annotations.

With no tolerance, the computed result remains `unverified`. A low average does not excuse a conspicuous individual misplaced opening; review the per-point record and image.

## 4. Binary-mask comparison

Supply explicit foreground masks as grayscale or 1-bit images. Match dimensions, approved crop, and foreground semantics. RGB beauty renders are not segmentation masks.

```bash
python3 "/absolute/skill/scripts/evidence_tools.py" masks \
  --reference "/absolute/project/qa/reference_mask.png" \
  --candidate "/absolute/project/qa/candidate_mask.png" \
  --context "/absolute/project/qa/context.json" \
  --check-id "front_silhouette" --min-iou 0.95 \
  --output "/absolute/project/qa/front_silhouette.json"
```

The tool thresholds grayscale values above `--threshold` (default 127), then measures intersection divided by union. Set `--ignore` to an approved same-size mask whose foreground excludes pixels. The example threshold is task-specific, not a universal requirement.

It reports foreground areas, valid pixels, intersection, union, bounding boxes, and IoU. Empty foreground union or zero valid comparison pixels yields `unverified`, not a perfect match. One nonempty mask against one empty mask has IoU zero.

Approve ignore regions before choosing a candidate. Good silhouette overlap does not prove internal openings, construction depth, material response, or continuous road clearance.

## 5. Evidence-gate validation

The metric commands emit `schema_version: "2.0"` with `run`, `scope`, `check`, `inputs`, `evidence`, and `limitations`. They hash consumed files. The optional context file contains either the scope object directly or a `scope` key:

```json
{
  "scene_revision": "candidate-014",
  "contract_version": "contract-3",
  "dependency_digest": "actual_digest_of_relevant_inputs"
}
```

Compute and retain a real dependency digest from the declared inputs. The tool copies context metadata; it does not observe the project to authenticate it. Without context, utility measurements still run, but they cannot satisfy a scoped project gate.

Define required checks before evaluation:

```json
{
  "schema_version": "2.0",
  "stage_id": "front_projection_review",
  "scope": {
    "scene_revision": "candidate-014",
    "contract_version": "contract-3",
    "dependency_digest": "actual_digest_of_relevant_inputs"
  },
  "required_checks": [
    {
      "id": "front_projection",
      "method_id": "normalized_landmark_error",
      "tolerance": {"max_rmse": 0.01},
      "allow_not_applicable": false
    },
    {
      "id": "front_silhouette",
      "method_id": "binary_silhouette_iou",
      "tolerance": {"min_iou": 0.95},
      "allow_not_applicable": false
    }
  ]
}
```

This example checks projection only. A spatial stage also needs its actual route, contact, protected-state, and other requirements. Do not omit difficult checks to create readiness.

```bash
python3 "/absolute/skill/scripts/evidence_tools.py" gate \
  --contract "/absolute/project/qa/projection_gate.json" \
  --reports "/absolute/project/qa/front_projection.json" \
            "/absolute/project/qa/front_silhouette.json" \
  --output "/absolute/project/qa/projection_readiness.json"
```

The gate rejects missing or duplicate required reports, unsuccessful or incomplete checks, changed scope, changed artifacts, missing evidence, and mismatched methods or tolerances. It checks retained artifact SHA-256 values. It does not recompute every metric or authenticate subjective judgments.

An optional `dependency_snapshot` path in the contract enables recomputation of the declared dependency DAG before acceptance. Resolve a relative path against the contract directory. See [dependencies.md](dependencies.md) for the schema and coverage. Missing or changed relevant inputs keep the stage not ready even when an old successful report and its direct artifacts remain unchanged. Without this field, the gate does not recursively discover dependencies inside arbitrary contexts. Inspect `dependency_check` in the result.

External geometric or visual check adapters may use the same envelope. Record the actual method/version, rubric, measurement, evidence, scope, and reason. Never convert an observer's `ok` into a quality `pass` without applying a real criterion.

Exit behavior:

| Exit | Meaning |
|---|---|
| 0 | Declared check passes or declared gate is ready |
| 1 | Execution/input failure; inspect the structured error |
| 2 | Check fails or gate is not ready; argument-parser errors can also return 2 |
| 3 | Metric is unverified or blocked |

Use both exit status and fresh JSON. Inputs are not overwritten by a colliding output path. Report files are written atomically. Capture argument failures even when parsing prevented structured output.

## 6. Candidate promotion and dependency delivery

Maintain operation states, base revision, relevant fingerprints, allowed object/field changes, candidate paths, and required checks. Prefer idempotent parameter updates. The package does not implement a promotion or locking service.

Before mutation, snapshot the relevant live state and external dependencies. After execution, inspect partial failures, reopen the candidate when needed, and verify actual output. Before promotion, compare the accepted base with the expected revision and covered relevant state. Do not overwrite newer user edits.

Track sources and derivatives with hashes, creation parameters, tool versions, mapping frames, and dependency links. Include images, masks, fonts, linked collections, and caches needed for the requested output. A resolution change should invalidate its derivative files while preserving physical coverage.

When transferability matters, reopen a packaged copy from a different directory without relying on original asset paths. Verify both file resolution and rendered appearance. Respect asset reuse terms.

## 7. Engine verification

Discover the actual engine version and exporter/importer route. Registered export operators do not establish a working import or correct material transfer.

For Unreal finishing, use [unreal-worldbuilding.md](unreal-worldbuilding.md) for import ownership, physical materials, night lighting, vegetation and route review. Use [urban-detail.md](urban-detail.md) for the architectural decisions. The [sampled road survey](road-visibility.md) can inform effort allocation, while [detail-manifest.md](detail-manifest.md) plans permitted variants in supplied slots. The separate [Unreal adapter](unreal-adapter.md) creates candidates from existing assets only after its declared preflight; it does not implement the entire engine workflow.

Start with a small diagnostic asset: a known physical dimension, an asymmetric normal feature, representative roughness regions, an instance, and suitable collision. Verify actual units, axes, tangent conventions, texture channels, mapping, instance placement, and route behavior in the destination.

Retain editable Blender sources; export evaluated copies as required. Bake needed channels or recreate materials when procedural nodes cannot transfer. Check bake targets, projection/cage, island padding, and mip behavior. Do not silently flip normal-map channels twice.

Test the representative architectural fragment in the target lighting before finalizing large-scale expansion. For Lumen, inspect actual Surface Cache or distance-field coverage when relevant; thin or overly aggregated architecture can require different assembly/export choices. Verify the installed configuration rather than applying one blanket geometry rule. See sources S10–S11.

Record hardware, resolution, internal resolution, quality settings, camera path/speed, frame-time distribution, streaming state, and observed artifacts. Separate geometry, material, texture, reflection, shadow, and lighting costs. A still render cannot prove temporal behavior or performance.

## 8. Support boundaries

The observer was exercised on controlled Blender 4.3.2 fixtures with transforms, a modifier, instances, filtering, truncation, error handling, repeated observations, and preservation checks. The evidence tool was exercised on controlled numeric/mask inputs and stale, missing, duplicate, or changed evidence. The dependency helper was exercised on branch-specific invalidation, selected JSON fields, missing/invalid inputs, and gate recomputation. The camera, clearance, and assembly guides describe their separately executed coverage.

The new sampled-route suite passed 18 tests in Blender 4.3.2. The detail planner passed 26 host-Python tests, and the Unreal adapter passed 24 host/mock tests plus a planner-to-adapter schema check. The latter tests did not run Unreal, inspect shaders or establish target-project compatibility. Their runnable suites and narrower contracts are included in the corresponding guides.

Those tests establish bounded helper behavior, including clearance of supported supplied volumes and conditional camera projection. They do not establish a finished reconstruction, full scene immutability, complete route coverage, photorealism, or engine quality. Inspect runtime compatibility in each new environment and advance claims only with actual project evidence.
