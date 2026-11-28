# Authored roadside detail plans

Use this helper after the building envelope, openings, road relationship and attachment positions have been authored. It validates an explicit JSON contract and selects only the meshes and material values permitted in that contract. It runs in ordinary Python without Blender or Unreal.

## Contents

1. Establish the source contract
2. Run the planner
3. Specify buildings, groups and slots
4. Correlate materials and window states
5. Declare rooted vegetation
6. Preserve identities and decisions
7. Read the output and its limits
8. Verify changes

## 1. Establish the source contract

Analyze the supplied photographs and intended player route before selecting variants. Name each building's use, facade system, maintenance history and reference constraints. Preserve the observed silhouette, opening rhythm, depth, sign hierarchy and useful quiet areas. More available assets do not authorize more decoration.

Author the mesh transforms and attachment locations in **Unreal world centimeters**. The planner performs no coordinate conversion, wall detection, ray casting, collision test or spatial scattering. Confirm imported mesh pivots and scale before using these transforms. A material variant can alter appearance; it cannot move its slot.

Copy [road-detail-contract.example.json](../assets/road-detail-contract.example.json) as a starting structure. Its building, transforms, asset paths, colors and assertions are synthetic examples. It contains no installed asset library, observed photographs or validated vegetation contact. Replace example declarations with project-specific evidence. Its chosen seed illustrates both correlated materials and an occupied window/interior pair plus hanging vegetation; it is not a style recommendation or an occupancy model.

Keep uncertainty visible. Use provenance kind observed only when a supplied source supports that statement; derived, assumed and authored remain distinct. A fixed reference permits one explicit variant and constant material parameters. An allow_variation reference permits only the supplied weighted options and ranges. Neither label certifies that the contract was faithfully transcribed from a photograph.

## 2. Run the planner

Resolve the actual skill directory and project paths, then validate:

    python3 "/absolute/skill/scripts/detail_manifest.py" validate \
      --input "/absolute/project/road-detail-contract.json"

Write a new plan:

    python3 "/absolute/skill/scripts/detail_manifest.py" plan \
      --input "/absolute/project/road-detail-contract.json" \
      --output "/absolute/project/detail-plan-001.json"

Both commands return a small JSON status summary. A failure exits with code 1 and a JSON error on stderr. No failed plan is written. The plan command refuses any existing output path, including a symlink; select a new candidate filename. Publishing uses an exclusive filesystem link to prevent a concurrent writer from being overwritten.

The input must be UTF-8 JSON of at most 8 MiB. Duplicate object keys, unknown schema fields, malformed values, nonfinite numbers and booleans masquerading as numbers are rejected. The CLI records the SHA256 of the exact input file bytes. The programmatic build_plan(contract) entry point uses canonical JSON when no source-byte hash is supplied and identifies this as input_digest_mode canonical_json.

## 3. Specify buildings, groups and slots

The top-level contract requires schema_version "1.0", project_id, coordinate_system "unreal_world_cm", integer seed from 0 through 2^53−1, operation_id and buildings.

Use stable ASCII identifiers matching a leading letter followed by up to 63 letters, digits, underscores or hyphens. Building IDs are unique within the contract; group IDs are unique within a building; slot IDs are globally unique. Duplicate IDs differing only in letter case are rejected. Keep IDs stable when changing the appearance or transform of an existing assembly.

| Level | Required fields | Optional fields |
|---|---|---|
| Building | id, name, context, groups | None |
| Building context | use, facade_system, maintenance | reference_summary |
| Group | id, context, slots | window_states |
| Slot | id, semantic_kind, reference, transform, variants | visibility, window, vegetation |
| Reference | constraint, provenance | allow_omission |
| Provenance | kind, source | None |
| Transform | location_cm, rotation_deg, scale | None |
| Mesh variant | id, weight, mesh_asset | materials, window_state_id, omit false |
| Omission variant | id, weight, omit true, reason | window_state_id |

Supported semantic kinds are facade_panel, window, interior_proxy, trim, service, signage, vegetation, street_furniture and structural_detail. Each executable result is a static_mesh actor. No light, decal, animation, spline, Blueprint or procedural geometry actor is produced.

Supply location_cm as [x, y, z], rotation_deg as [pitch, yaw, roll] in Unreal world axes, and scale as three positive components. Numerical limits are ±10^9 cm, ±360000 degrees and positive scale through 10^6. These are input safety bounds, not plausible architectural dimensions. The engine adapter may apply stricter project limits.

Variant weights must be positive and between 10^-9 and 10^6. They are relative weights; they need not sum to one. A fixed slot requires exactly one mesh variant. An omission requires both allow_variation and explicit allow_omission true, plus its own reason. A visibility annotation never creates an omission option.

Supply project assets as /Game/Folder/Asset or /Game/Folder/Asset.Asset, at most 240 characters. Segments contain only ASCII letters, digits and underscores; the object suffix, if used, must match the package basename. These paths are syntax-checked only. Missing or wrong-type assets must be caught in the actual engine preflight.

Bounds are 256 buildings, 2048 total groups, 10000 total slots, 64 variants per slot and 50000 total variants. A selected plan may contain at most 20000 material overrides. The helper deliberately requires finite authored slots instead of accepting an unrestricted district generator.

### Camera-route observations

Omitting visibility yields status unknown, basis assumption and detail_tier priority. A supplied visibility object requires status visible, unknown or not_observed, and basis supplied_camera_route_observation or assumption.

An observation requires source and scope strings that identify the retained survey/capture and its scene revision, route samples and relevant target. An assumption requires a reason. Optional max_projected_height_px, route_sample_count and visible_camera_count preserve supplied measurements; camera counts must agree with the declared status. The planner does not parse or verify survey artifacts.

Visible and unknown slots retain priority. All assumptions retain priority, including an assumed not_observed condition. Only not_observed under supplied route evidence receives background_candidate. This indicates an opportunity for further inspection; it is never an invisibility certificate, a deletion instruction or an automatic LOD reduction. Visibility changes metadata only, so adding route evidence cannot reseed appearance or remove geometry.

Use priority to schedule facade authoring and review. Compare real player-route captures before deciding which features can be simplified. The helper does not invent a performance budget or derive texture density from one sampled view.

## 4. Correlate materials and window states

Each variant can supply up to 16 material overrides. Each override requires slot_index from 0 through 63 and parent_asset. Supply scalar_parameters, vector_parameters and texture_parameters as name/value maps; omitted maps become empty maps in the output. Parameter names may contain spaces, but must be nonempty, at most 128 characters, without surrounding whitespace or control characters. Case-insensitive duplicates across the three maps and the special name None are rejected.

Scalar values are finite numbers within ±10^6. Vector values are four **linear RGBA** components in [0, 1]; convert sRGB reference colors before authoring these values. Use a separate scalar parameter for emissive intensity when the actual parent material supports it. Texture values are explicit /Game asset paths. These generic bounds do not prove physically appropriate roughness, emission or color calibration.

To sample a permitted scalar or vector range, replace the constant with:

    {
      "min": 0.55,
      "max": 0.68,
      "correlation": "group",
      "channel": "coating_age"
    }

Use four-component min/max arrays for a color range. Each minimum must not exceed its corresponding maximum. A fixed reference cannot contain a nonconstant range.

The same correlation scope and channel use the same normalized value. For example, front-facade roughness and paint tint can share group/coating_age, allowing a coherent maintenance condition across several panels. A vector range interpolates all components with that shared value. Building scope spans groups; group scope spans slots; slot scope supports explicitly permitted local differences. Give an unrelated effect a different channel so changing its parameters does not perturb existing appearance. This mechanism samples declared values only; it creates no wear masks, UV coordinates, causal runoff or captured textures.

For window/interior variation, define group.window_states. Each state has id, weight, occupancy (occupied, unoccupied or unknown), lighting (lit, unlit or unknown), and provenance. Dark glazing does not imply an unoccupied room. Keep observed fixed states when the references require them.

A participating window or interior_proxy slot supplies window with correlation group, or correlation room plus room_id. Every variant in that slot names window_state_id, and every group state must have at least one eligible variant for the slot. Slots with the same room_id within that group receive the same state; group correlation gives the whole group one state. A room spanning multiple groups is outside this schema: place its correlated slots in one group. Case-only alternate spellings of a room ID are rejected.

Supply matching glazing, curtain, interior proxy meshes or material overrides for those states. State selection does not add real lights or infer whether an interior is occupied. Different window groups can have distinct authored distributions instead of making every window an independent random light.

## 5. Declare rooted vegetation

Every vegetation slot requires a vegetation object even when it permits an omission variant. Supply root_anchor with id, location_cm, support_kind (planter, soil_bed or wall_attachment), support_id and pivot_is_root true. Its world location must exactly equal the slot location. This declares that the selected mesh has its origin at its root; the planner cannot inspect or repair the mesh pivot.

Supply growth_form hanging, climbing or upright, and growth_direction as an authored unit vector in world axes. Hanging growth requires a negative Z component. The planner records this intended direction; it does not rotate the mesh to follow it or simulate growth. Author the mesh and transform accordingly, then inspect the result.

Supply allowed_region_id and at least one exclusion_region_id in exclusion_region_ids. Supply assertions containing root_supported, placement_allowed and exclusions_clear all explicitly true, plus source and scope describing what was checked. If the root, allowed placement or exclusion status is unresolved, resolve it in the scene before authorizing this slot. The helper checks that those declarations exist; it performs no geometric region containment, road clearance, contact, support or foliage intersection test.

Include the actual road envelope, openings, signs, drains and player space in the relevant exclusion review. Keep foliage density and reach tied to the reference and supported planter volume. Do not use hanging greenery to conceal incomplete facade construction.

## 6. Preserve identities and decisions

Actor IDs are detail_ followed by 24 lowercase hexadecimal characters derived from project, building, group and slot IDs. They do not include seed, operation ID, variant or transform, so editing the same slot retains its identity. Changing its stable identity intentionally creates a different managed actor identity.

Appearance uses SHA256-derived per-purpose values. Mesh selection, shared material channels and window states have separate purposes; no shared sequential random generator is used. Reordering collections or inserting an unrelated slot, group, building or parameter leaves existing decisions unchanged. Adding a new variant can replace an old winner only when that new variant wins the weighted choice; it does not reshuffle the relative choices between existing variants.

Changing a seed, identity, chosen weight, range or state distribution can change the corresponding result. Changing a group ID also changes that group's correlated material and window values. Record these edits deliberately. The source digest changes whenever source bytes change, even if the scene decisions remain identical.

Retain the decisions array. Every supplied slot has a planned or omitted record, its stable actor_id, slot_id, reference_constraint, reason and metadata. An omitted slot remains reviewable and must never silently disappear from audit records.

## 7. Read the output and its limits

The output schema_version is "1.0". It contains project_id, coordinate_system, input_sha256, input_digest_mode, seed, operation_id, run, check, actors, decisions, summary and limitations. run.status completed reports successful planning. check.status pass applies only to the supported contract structure, value bounds and required declarations.

Each actor contains id, slot_id, kind static_mesh, mesh_asset, location_cm, rotation_deg, scale, materials and metadata. Every material contains slot_index, parent_asset and all three parameter maps, with ranges already resolved to numerical values. Metadata includes detail_tier, building_id, group_id, variation_id, provenance, semantic_kind and visibility; optional window_state and vegetation retain their declarations. Vegetation metadata explicitly marks verification author_assertion_only.

Feed the result to the separate [Unreal detail adapter](unreal-adapter.md) only after resolving project assets and engine access. Its preflight must inspect assets and parameters; it must not treat a planner pass as engine validation. Preserve the contract and its byte hash with that engine record.

A planner pass establishes no built geometry, verified scene contact, physical collision clearance, photographic accuracy, construction quality, lighting response, performance or engine persistence. Those need actual scene work and evidence. Do not relabel synthetic helper tests as target-engine or visual-quality tests.

## 8. Verify changes

Run the portable tests from any directory:

    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
      -s "/absolute/skill/tests" -p "test_detail_manifest.py" -v

The tests exercise explicit contracts, deterministic insertion/order behavior, authored transforms, material correlation, shared window states, fixed references, omission records, visibility uncertainty, vegetation requirements, strict JSON and overwrite refusal. They use temporary files and ordinary Python only. Engine application and rendered quality require separate testing.
