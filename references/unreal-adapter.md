# Bounded Unreal detail adapter

Use `scripts/unreal_detail_apply.py` to instantiate an already planned detail manifest in the current Unreal Editor level. It places supplied static meshes, creates candidate material instances, and assigns the requested parameter values. Window proxies and vegetation are supplied meshes selected by the manifest. The adapter does not construct buildings, generate foliage, import assets, author material graphs, or infer physical assemblies.

This revision was checked against Epic's Python API documentation and exercised with standard-library validation and a fake Unreal API. **It has not been run in a real Unreal Editor in this development environment.** The fake suite checks control flow and failure reporting; it does not establish Unreal compatibility, shader behavior, saved-project integrity, or visual quality. Collect real Editor evidence for the target project before relying on application results.

## Contents

- [Input and bounds](#input-and-bounds)
- [Prepare the project assets](#prepare-the-project-assets)
- [Run the three modes](#run-the-three-modes)
- [What live preflight checks](#what-live-preflight-checks)
- [Application and evidence](#application-and-evidence)
- [Failure recovery](#failure-recovery)
- [Testing and API sources](#testing-and-api-sources)

## Input and bounds

Consume the JSON produced by `scripts/detail_manifest.py plan`. Another producer can supply the same consumed schema. The adapter validates its inputs independently: a producer's `run.status`, `check.status`, visibility claims, and readiness flags cannot authorize or replace an Editor check. Unknown top-level reporting fields are retained only in the manifest digest; they do not drive operations. Unknown actor or material-operation fields are rejected. Metadata is JSON data and is never executed.

The required top-level fields are `schema_version: "1.0"`, `project_id`, `coordinate_system: "unreal_world_cm"`, `input_sha256`, `seed`, `operation_id`, and `actors`. The source hash is a declared provenance field. The adapter also computes a separate hash of the actual manifest file bytes; it cannot reconstruct or verify an unavailable upstream source file.

Each actor has exactly these fields:

```json
{
  "id": "detail_0123456789abcdef01234567",
  "slot_id": "Window007",
  "kind": "static_mesh",
  "mesh_asset": "/Game/Kit/SM_Window",
  "location_cm": [120, -50, 300],
  "rotation_deg": [0, 90, 0],
  "scale": [1, 1, 1],
  "materials": [
    {
      "slot_index": 0,
      "parent_asset": "/Game/Kit/M_Facade",
      "scalar_parameters": {"Weather Amount": 0.35},
      "vector_parameters": {"Tint": [0.4, 0.3, 0.25, 1.0]},
      "texture_parameters": {"Base Color": "/Game/Kit/T_Plaster"}
    }
  ],
  "metadata": {
    "detail_tier": "priority",
    "building_id": "BuildingA",
    "group_id": "Windows",
    "variation_id": "WindowClosed",
    "provenance": {"kind": "authored", "source": "Approved project reference"}
  }
}
```

These example asset paths are placeholders, not bundled assets. `materials: []` preserves the supplied mesh's default materials on the new actor. A nonempty binding creates a separate new material instance even if its parameter dictionaries are empty. The script never edits a mesh's material slots.

| Field | Accepted bounds |
|---|---|
| Project, operation, slot, building, group, variation IDs | Start with an ASCII letter; then letters, digits, `_` or `-`; at most 64 characters |
| Actor IDs | Same syntax, at most 128 characters; generated planner IDs are accepted |
| Seed | Integer from 0 to `2^53 - 1`; no booleans |
| Location | Three finite world coordinates, each within ±`1e9` centimeters |
| Rotation | Three finite degrees in `[pitch, yaw, roll]` order, each within ±360000 |
| Scale | Three finite positive values, each at most `1e6`; no negative or zero scale |
| Materials | At most 64 bindings per actor, unique slot indices 0–63; live slot count must also match |
| Parameters | At most 64 per type per binding; scalar magnitude at most `1e6`; vector is four linear RGBA components in 0–1 |
| Parameter names | Exact existing spelling, at most 128 characters; spaces allowed; no padding, controls, `None`, or case-insensitive duplicates across types |
| Paths | `/Game/.../Asset` or `/Game/.../Asset.Asset`; matching package/object basename; ASCII alphanumeric/underscore segments; at most 240 characters |
| Candidate namespace | Explicit new `/Game/...` folder; at most 120 characters; generated object paths must still fit the 240-character limit |
| Manifest size | At most 32 MiB, 10000 actors, and 20000 generated material instances |
| Metadata | `detail_tier` is `priority` or `background_candidate`; provenance kind is `observed`, `derived`, `assumed`, or `authored`, with a nonempty source |

IDs and parameter names are checked for case-insensitive collisions where they represent the same kind of Unreal identity. No axis conversion, origin conversion, unit inference, surface attachment, collision adjustment, or random sampling occurs here. The manifest must already contain the intended world transforms. Numerical bounds prevent unsupported values; they are not plausibility checks.

## Prepare the project assets

Enable the **Python Editor Script Plugin** and **Editor Scripting Utilities** in the target project before running the script, and restart the Editor if its plugin workflow requires it. The adapter itself does not enable plugins or change settings. Epic documents Python as an Editor scripting environment and describes the Output Log and `py` console invocation in [Scripting the Unreal Editor Using Python](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python).

Provide already imported `/Game` assets with their final paths. A referenced mesh must load as `StaticMesh`; a parent must load as `Material` or `MaterialInstanceConstant`. Redirected asset paths are rejected. Correct the manifest to use the real destination path instead of relying on a redirector.

Use a Surface-domain parent with **Use Material Attributes disabled**. This deliberately limits the adapter to flat global parameters. Material layers, parameter collections, static-switch overrides, runtime material instances, Blueprint construction scripts, virtual textures, cube/volume textures, and generic property changes are outside this implementation. A parent instance may inherit from a supported flat base material. No runtime asset creation class is taken from the JSON.

Create the required exposed scalar, vector, and texture parameters in the parent beforehand. Names such as `Weather Amount`, `Tint`, `Base Color`, `Occupancy`, or `CurtainVariant` have no built-in meaning to this script. Their visible effects must already be implemented in the supplied parent. A window state can select a different proxy mesh or parameter values through the planner; the adapter does not synthesize an interior. Supplied foliage meshes become ordinary static-mesh actors, not Foliage Mode instances, PCG output, or HISM components.

For a texture override, the parent parameter must already have a non-null ordinary `Texture2D` default. Both the default and the supplied texture must have virtual texture streaming disabled. The supplied texture's sRGB and compression settings must match the default's settings. This is a narrow compatibility check. It cannot prove channel packing, normal orientation, map scale, correct source imagery, or material suitability. Prepare these data conventions before preflight; the script does not alter any texture import settings. The relevant properties are documented in Epic's [Texture2D API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Texture2D?application_version=5.7).

Use a standalone non-partitioned review map with the intended existing level current and no streaming sublevels. World Partition and multiple observed loaded levels are rejected. The adapter checks loaded actors and levels; it does not enumerate actors in unopened maps or unloaded sublevels. Keep operation IDs unique across the wider project when maps may later be combined. The script never creates, opens, switches, or saves a level.

## Run the three modes

Use real absolute local paths on the computer running Unreal. The examples below use Windows-style paths for the Editor and generic absolute paths for host validation. Create a fresh report filename for each invocation; existing reports are never overwritten.

### 1. Validate without Unreal

```bash
python3 "/absolute/skill/scripts/unreal_detail_apply.py" \
  --manifest "/absolute/project/detail-manifest.json" \
  --namespace "/Game/DetailCandidates/DetailReview001" \
  --validate-only \
  --report "/absolute/project/qa/unreal-contract-001.json"
```

This runs with Python's standard library. It validates the consumed schema and generates the deterministic actor/material plan. It neither imports `unreal` nor checks whether any referenced assets exist. A successful result is `contract_valid`, with `engine.status: not_run` and stage readiness `unverified`.

### 2. Inspect the target level and run live preflight

In the Editor's Output Log **Python** mode, obtain the exact current level path:

```python
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).get_current_level().get_path_name()
```

Use that exact path as `--expected-level`. In the Output Log **Cmd** mode, execute this single line after the project and intended level have finished loading:

```text
py "C:/WorldTools/build-japanese-worlds/scripts/unreal_detail_apply.py" --manifest "C:/WorldWork/detail-manifest.json" --namespace "/Game/DetailCandidates/DetailReview001" --expected-level "/Game/Maps/DetailReview.DetailReview:PersistentLevel" --dry-run --report "C:/WorldWork/qa/unreal-preflight-001.json"
```

Epic documents `py "path/to/script.py"` and supplying arguments after a script filename in the Editor console. Do not place this invocation into a startup `ExecCmd` argument: Epic cautions that the Editor environment or startup level may not yet be ready. Use the already loaded Editor for this adapter.

Inspect the generated plan and live report. A usable engine preflight has `status: preflight_pass` and `engine.evidence_kind: real_editor`. A test report marked `mock_contract` is not an engine preflight. No scene or asset writes occur during the adapter's preflight; loading referenced assets into memory is part of its inspection.

### 3. Apply the candidate

After checking the intended manifest, namespace, target level, and preflight result, run:

```text
py "C:/WorldTools/build-japanese-worlds/scripts/unreal_detail_apply.py" --manifest "C:/WorldWork/detail-manifest.json" --namespace "/Game/DetailCandidates/DetailReview001" --expected-level "/Game/Maps/DetailReview.DetailReview:PersistentLevel" --apply --preflight-report "C:/WorldWork/qa/unreal-preflight-001.json" --report "C:/WorldWork/qa/unreal-apply-001.json"
```

Apply rereads the manifest and reruns every live preflight check. It compares the new observations with the prior report's binding, including manifest bytes, plan, current level, engine version, project Content path, material parameter inventories, mesh slot counts, and texture settings. A supplied JSON `pass` is never sufficient. The binding is not a cryptographic certification of asset contents; it does not fingerprint all mesh data, shader graphs, or texture pixels. Fresh project evidence remains necessary for appearance and dependency-sensitive acceptance.

## What live preflight checks

The version guard accepts Unreal major version 5, minor 4 or later, then requires every API used by the adapter. This is a capability gate, not a claim of testing every accepted version. The implementation was source-checked against the 5.7 documentation. Missing methods, unsupported editor state, or unavailable properties block application without weakening the checks.

Preflight checks the exact current persistent level and rejects Play/Simulate In Editor, World Partition, and multiple observed loaded levels. It rejects a candidate namespace already represented in the Content Browser, containing registered assets, colliding with an asset, or existing on disk. It checks current loaded actors for the operation tag and for a matching project/actor identity. Previously created candidates are not silently reused.

Every supplied mesh, parent, and texture is loaded and type-checked before the first mutation. Every material binding is checked against the mesh's actual static-material count. Every requested parameter must appear exactly once with exact spelling in the corresponding scalar/vector/texture inventory, be unambiguous across those types, and have a resolvable parameter source. Texture defaults and flags receive the checks described above. The documented methods are in [MaterialEditingLibrary](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary?application_version=5.7), [StaticMesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMesh?application_version=5.7), and [EditorAssetLibrary](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorAssetLibrary?application_version=5.7).

The checks do not assess texture licensing, geometry dimensions, visibility, supported walking space, collision, Nanite suitability, Lumen response, loading/streaming performance, or photorealism. The planner's background classification is metadata and does not bypass any Editor checks.

## Application and evidence

Application creates only new `MaterialInstanceConstant` assets under the supplied unused namespace and new native `StaticMeshActor` objects in the current level. It modifies only those new objects. It neither changes supplied parents/textures/meshes nor saves any material or level. Asset and actor creation use Epic's [AssetTools](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetTools?application_version=5.7) and [EditorActorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorActorSubsystem?application_version=5.7) APIs.

Each new material binding gets a name derived from the stable actor ID, slot, project ID, and complete material specification. A sanitized readable prefix is followed by a stable SHA-256 suffix; different original IDs that sanitize alike still receive different suffixes. Manifest traversal order does not supply identity or randomness. Actors carry `BJW.Operation.<id>`, `BJW.Project.<id>`, `BJW.Actor.<id>`, slot, tier, building, group, and variation tags. Engine-generated UObject names are recorded for recovery; the tags provide logical identity. The full input metadata remains in the report's plan.

Parameter setters must return success and getters must return the requested values. Actor mesh assignments, materials, tags, level, world location, scale, and quaternion rotation are read back. Location tolerance is 0.01 cm absolute; scalar/vector/scale and quaternion component comparisons use `1e-6` relative and `1e-5` absolute tolerance. Rotation is passed with named `pitch`, `yaw`, and `roll` arguments because Unreal's positional `Rotator` constructor uses a different order; see [Rotator](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Rotator?application_version=5.7).

The sidecar `<report>.journal.jsonl` is created exclusively and appended with flushed, filesystem-synced intention and result records. It records candidate asset paths before creation and actor paths immediately after a successful spawn. The report retains confirmed objects and any error. An attempted action can have an unknown outcome if the Editor crashes before its result is journaled.

| Status | Meaning |
|---|---|
| `contract_valid` | Host schema and planned names passed; engine was not checked |
| `preflight_pass` | The declared API/asset checks passed; inspect `evidence_kind` to distinguish a real Editor from tests |
| `applied_unreviewed` | New candidates were created and requested property readback passed; visual review and saving remain |
| `blocked` | No adapter mutation was attempted; an input, preflight, evidence, or output-path requirement failed |
| `partial_failure` | A mutation was attempted; inspect the report and journal for partial changes |
| `preparing` / `applying` without a finish | The process did not complete normally; current Editor state is unknown until inspected |
| `result_unavailable` in console output | The runner could not retain a complete result, for example after an I/O failure; inspect evidence and Editor state before retrying |

Exit code 0 means the requested mode completed, 2 means blocked or a runner/output error, and 3 means a reported failure after a mutation attempt. Inspect the status as well as the exit code; an unavailable result cannot establish that the scene is unchanged. No mode sets stage readiness to ready. A successful apply still needs normal scene review, source/material inspection, relevant collision and route checks, and an intentional Editor save of the accepted new assets and level. Reopen and recheck the saved result when persistence matters. The adapter may change selection through the documented actor-spawn behavior; it does not treat selection as scene identity.

## Failure recovery

Read the final report and journal before retrying. A preflight failure usually needs a corrected manifest, real asset, exact parameter name, compatible parent, new unused namespace, or the correct current review level. Run a new dry-run and keep its separate report after a relevant correction.

After `partial_failure`, inspect the exact candidate paths and spawned actor paths in the journal. A material may exist without complete parameter overrides. A spawned actor may exist before its tags, mesh, or materials were assigned. A failed setter does not undo prior successful setters. A missing result after an intention record requires checking the Editor itself.

The script performs no automatic delete, rollback, broad undo, or retry against existing candidates. Retain useful partial work or remove only verified candidate objects through normal project operations. Resolve any partial actors with the same logical identity before applying that identity again. Use a new operation ID and unused candidate namespace for a replacement run after resolving the earlier state. Do not treat a different namespace as proof that leftover actors have been handled.

Unsaved material instances and actors can be lost on Editor exit; the JSON journal alone cannot restore their rendered state. Save deliberately after reviewing them. For a crash or abnormal termination, treat `applying`, an incomplete report, or a trailing journal intention as inconclusive rather than success. The adapter provides an audit trail, not an atomic transaction system.

## Testing and API sources

Run the portable suite from any host with Python 3.9 or later:

```bash
python3 -m unittest discover -s "/absolute/skill/tests" -p "test_unreal_detail_apply.py" -v
```

The suite runs the actual standard-library CLI and checks schema rejection, deterministic names, read-only fake preflight, namespace and actor conflicts, fake material/texture requirements, stale or forged prior evidence, fake application readback, retained partial failures, and preserved evidence files. Its injected engine is always labelled `mock_contract`. These tests cannot prove that the real Unreal bindings, parent assets, shader compilation, save behavior, or target project behave the same way.

In addition to the linked API pages, context checks use [UnrealEditorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/UnrealEditorSubsystem?application_version=5.7), [LevelEditorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem?application_version=5.7), [WorldSettings](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WorldSettings?application_version=5.7), [EditorLevelUtils](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorLevelUtils?application_version=5.7), and [Paths](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Paths?application_version=5.7). Recheck the installed target Editor's exposed APIs when a capability fails. Do not invent a fallback API or relax a preflight just to obtain a pass.
