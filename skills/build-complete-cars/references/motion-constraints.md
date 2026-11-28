# Bounded checks of sampled hardpoint motion

Use `scripts/vehicle_motion_check.py` to check explicit point relationships in supplied pose reports. It runs with Python's standard library and never edits Blender, a rig, an asset or an engine project. Its checks are useful for detecting a stretched supposedly rigid link, an out-of-range authored damper length, or an unexpectedly moving mount.

It is **not** a suspension solver, engine-mechanism solver, collision detector, continuous-sweep validator or soft-body simulator. A correct distance does not prove the correct steering axis, component orientation, handedness, joint freedom, wheel contact, force behavior or complete mechanism. A small valid fixture is not a tested car.

## Contents

1. Author the contract
2. Supply observed or explicitly synthetic poses
3. Run the checker
4. Read the report
5. Integrate it into the vehicle workflow
6. Repeat the executable tests

## 1. Author the contract

Use [motion-contract.example.json](../assets/motion-contract.example.json) as a structural example. Every number in that fixture is deliberately authored for an arithmetic demonstration. It is not a measured suspension layout, real damper specification or engineering recommendation.

The exact required top-level fields are:

| Field | Meaning |
|---|---|
| `schema_version` | Exactly `"1.0"` |
| `operation_id` | Stable ID of this requested check |
| `frame_id` | Identity of the shared rigid vehicle comparison frame |
| `coordinate_system` | Exactly `"right_handed_x_forward_y_left_z_up_m"` |
| `baseline_pose_id` | Reference pose, also present in `required_pose_ids` |
| `required_pose_ids` | Explicit sample IDs required for this check |
| `scope` | Nonempty description of the actual pose/assembly scope and assumptions |
| `constraints` | Explicit relationship checks described below |

Unknown contract fields are rejected. Use ASCII IDs beginning with a letter followed by letters, digits, underscores or hyphens, up to 96 characters. Case-only duplicates or inconsistent spellings are rejected. Keep frame and point identities stable across poses; the checker does not match points by nearby position.

Each constraint requires `id`, `kind`, `tolerance_m`, and `basis`. `basis` identifies why the constraint/range/tolerance is appropriate, with source or authored assumption. The tool checks that this explanation exists; it does not verify its truth. Tolerances are absolute metres, finite and from 0 through 10. They are explicit project choices, not a universal acceptance standard.

### Rigid link

```json
{
  "id": "lower_arm_length",
  "kind": "rigid_link",
  "anchor_a": "lower_mount",
  "anchor_b": "outer_ball_joint",
  "tolerance_m": 0.0001,
  "basis": "Authored fixture tolerance; replace with the required project basis."
}
```

The reference length is the Euclidean distance between those anchors in the declared baseline pose. At each required pose the residual is `abs(observed_length - baseline_length)`. A residual no greater than the tolerance passes. The two anchor IDs must differ. A baseline length at or below `1e-12` m is degenerate and remains unverified.

This checks one distance, not whether an entire control arm is rigid or attached correctly. A rotating, wrongly oriented, mirrored or even disconnected visual assembly can retain that distance. Pair this result with actual geometry and articulation inspection.

### Telescoping link

```json
{
  "id": "damper_length",
  "kind": "telescoping_link",
  "anchor_a": "damper_top",
  "anchor_b": "damper_lower",
  "min_length_m": 0.35,
  "max_length_m": 0.65,
  "tolerance_m": 0.0001,
  "basis": "Synthetic interval only; not a real component travel limit."
}
```

This tests the distance against an explicitly authored interval. The residual is the amount below its minimum or above its maximum, otherwise zero. The allowed bounds are finite metres between 0 and 10000, with positive maximum and minimum no greater than maximum. The tolerance permits that much overshoot at either end.

A passing interval says nothing about coil contact, rod insertion, shaft bending, CV-joint angles, physical stops or force response. A baseline is not needed for the numerical interval itself, but the contract still records its shared baseline for other checks and evidence consistency.

### Fixed frame-relative anchor

```json
{
  "id": "mount_fixed",
  "kind": "fixed_anchor",
  "anchor": "lower_mount",
  "tolerance_m": 0.0001,
  "basis": "This authored mount should remain fixed relative to the comparison frame."
}
```

The residual is the Euclidean displacement from the anchor's baseline position. Supply positions relative to the same declared rigid frame. This can remove deliberate whole-car translation/rotation from an articulation comparison when the pose extractor uses that frame correctly. It does not authorize treating a genuinely deforming chassis point as fixed. Use another appropriate test when the intended behavior includes local frame deformation.

Bounds are 1–256 required poses, 1–4096 constraints, and at most 200000 constraint/pose results. Reject an overly broad check or split it into explicit scoped operations. Do not obtain a pass by silently dropping required samples.

## 2. Supply observed or explicitly synthetic poses

The [Blender audit guide](blender-audit.md) describes current-pose anchor observation. The motion checker consumes these required fields:

```json
{
  "schema_version": "1.0",
  "pose_id": "neutral",
  "frame_id": "authored_vehicle_frame",
  "coordinate_system": "right_handed_x_forward_y_left_z_up_m",
  "anchors": {
    "lower_mount": {"status": "observed", "position_m": [0, 0, 0]},
    "outer_ball_joint": {"status": "unverified", "reason": "Required object unavailable"}
  }
}
```

Additional top-level and anchor metadata from an audit is accepted but never executed or treated as authority. Only status `observed` with an explicit finite three-component `position_m` contributes to a check. Other statuses, even when they carry a plausible position, remain unverified. An absent required anchor also remains unverified. Coordinates are bounded to ±`1e6` m; that is an input limit, not a plausible car dimension.

A pose may contain extra uncontracted anchors. Extra pose files are recorded under `unused_pose_ids` and do not expand the accepted sample domain. Duplicate supplied pose IDs, inconsistent case-only IDs, wrong schema/coordinate systems or mismatching frame IDs block input processing. An observation's own `pass` flag cannot override a failed numerical result.

The supplied [neutral](../assets/motion-poses/neutral.example.json) and [bump](../assets/motion-poses/bump.example.json) fixtures use the same data shape but explicitly identify their positions as synthetic. Their `observed` field means usable fixture data, not a scene measurement. Preserve this distinction in every claim and downstream gate. The checker can validate supplied numbers; it cannot prove where they originated.

A missing required pose report produces unverified coverage. Passing a nonexistent filesystem path is an input error instead. If a required pose has not been observed, omit its file while retaining its ID in the contract; do not invent positions to make the gate pass.

## 3. Run the checker

Resolve actual local paths and choose a new output file:

```bash
python3 "/absolute/skill/scripts/vehicle_motion_check.py" \
  --contract "/absolute/project/motion-contract.json" \
  --pose "/absolute/project/qa/neutral-audit.json" \
  --pose "/absolute/project/qa/left-steer-bump-audit.json" \
  --output "/absolute/project/qa/motion-check-001.json"
```

Repeat `--pose` for each supplied sample. The CLI allows at most 256 pose files, each input at most 16 MiB. Inputs are UTF-8 JSON; duplicate keys, nonfinite values, malformed structures, boolean numerical values and invalid field bounds are rejected. Metadata must remain finite JSON data. The programmatic entry point is `check_motion(contract, poses)` and performs the same consumed-schema checks.

The tool computes SHA256 hashes of the actual contract and pose file bytes. Programmatic calls without explicit provenance identify canonical JSON digests instead. These hashes identify the data consumed, not the current Blender scene or an unobserved source revision.

Publication writes a complete temporary file, flushes it, and uses an exclusive filesystem link to create the result. An existing file or even a dangling symlink is refused. No earlier report is overwritten. A filesystem that cannot perform the exclusive publication blocks the operation rather than silently using an unsafe overwrite.

## 4. Read the report

The report retains the tool/version, operation, frame, coordinate system, baseline, required/supplied/unused sample IDs, authored scope, input provenance, complete contracted relationships, per-pose results and limitations. Every numerical result names its anchors, expected length/interval or position where applicable, measured value, residual, tolerance and authored basis. Missing evidence names the reason.

`run.status: completed` means the requested calculations completed. `check.status` means:

| Status | Meaning |
|---|---|
| `pass` | Every declared relationship has usable supplied evidence and satisfies its numerical criterion at every required sample |
| `fail` | At least one observed relationship exceeds its tolerance; missing checks remain recorded too |
| `unverified` | No observed failure, but at least one required relationship lacks usable evidence or a nondegenerate baseline |

The scope is always `declared_sampled_hardpoint_constraints`. Overall `stage.readiness` remains `unverified`, including after a passing check. A fail dominates the aggregate status, but both failure and missing-evidence counts are retained. Review the complete result list rather than only the aggregate.

Exit codes are 0 for scoped pass, 1 for an observed numerical failure, 3 for unverified required coverage, and 2 for blocked input/output processing. A completed fail or unverified check retains its JSON report. Input/output failures print a structured error to stderr and do not publish a normal completed report.

## 5. Integrate it into the vehicle workflow

Observe a known baseline with stable named anchors and explicit scale/frame. Deliberately pose the actual assembly using the project's verified authoring or solver method, then capture each required state separately. The observer and this checker do not change the timeline or generate poses.

Apply the smallest relevant constraint set: rigid member lengths, declared telescoping distances, or mounts that should remain stationary in the comparison frame. Inspect the actual meshes and joints as well. A pair of empty objects can satisfy this tool while the visible suspension mesh is disconnected, so visual attachment and topology remain separate checks.

Retain scene revision, actual evaluated pose, relevant rig settings, frame identity, scale basis and source hashes alongside the records. Reobserve after upstream geometry, frame, mapping, anchor ownership or rig changes. A matching text label does not establish compatible frame semantics or fresh scene state.

Before accepting a whole mechanism, perform the additional required geometric, visual, kinematic and destination-physics checks. Unsampled travel/steering combinations, collision volumes, rotation limits, deformation and stability remain outside this helper. Follow [mechanical-systems.md](mechanical-systems.md) and [engine-and-drivetrain.md](engine-and-drivetrain.md) for those decisions.

## 6. Repeat the executable tests

The standard-library suite runs without Blender or a game engine:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 "/absolute/skill/tests/test_vehicle_motion_check.py" -v
```

The suite passed 23 tests in the development host. It checks a synthetic rotating link, positive and negative length/range/frame cases, missing baseline/poses/anchors, unsupported observations, degenerate geometry, unchanged inputs, input strictness, actual-byte hashes and overwrite refusal.

An integration check also used the actual Blender 4.3.2 observer on authored Empty anchors in translated/rotated rigid frames, including a separate centimeter-to-meter observation. The supplied example relationships passed, and deliberately moving one endpoint failed the relevant link check. These were synthetic observation-to-checker fixtures, not a solved suspension or a real vehicle. Testing the checker does not establish target-car motion or simulation behavior.
