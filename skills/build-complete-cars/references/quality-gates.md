# Vehicle quality gates and evidence

Use this guide to turn a vehicle brief into a sequence of reviewable decisions. These are proposed production procedures, not proof that the package can reconstruct any car or certify a real vehicle. Read the exact contract of each installed helper before using its reports.

## Contents

1. [Define what complete means](#1-define-what-complete-means)
2. [Keep a decision graph](#2-keep-a-decision-graph)
3. [Coordinate agents](#3-coordinate-parallel-agents-without-competing-scene-writes)
4. [Use gates](#4-use-gates-with-scoped-evidence)
5. [Observe and diagnose](#5-observe-before-diagnosing)
6. [Preserve work](#6-preserve-work-through-failures)
7. [Run the evidence helper](#7-run-the-evidence-helper)

## 1. Define what complete means

Record the make or fictional family, model, generation, model year, body style, trim, market, driving side, powertrain, drivetrain, suspension family, wheel/tire specification and modification state. An unidentified feature remains unknown. Do not silently combine a pre-facelift exterior, another engine variant and an unrelated dashboard because each has a convenient photograph.

Choose the requested outcome explicitly:

| Outcome | Required evidence | What it does not establish |
|---|---|---|
| Reference-led visual model | Comparable views, dimensions, credible assemblies and materials for the requested viewpoints | Exact hidden structure, moving-system clearance, handling or real engineering performance |
| Articulated representation | Declared pivots/links and inspected movement over the required states | A physically simulated suspension or powertrain |
| Engine-ready asset | Actual import, materials, rig, collision and persistence checked in the target | Working driving behavior unless separately implemented and tested |
| Driveable implementation | Actual controller, wheel contact, drivetrain, suspension and handling tests under recorded conditions | Real-road or structural engineering validation |
| Game soft-body vehicle | Selected solver, deformation/binding/collision design, rigid masses and mounts, measured runtime damage and stability tests | Real crash certification or untested impacts, speeds and solver settings |

For the game_soft_body profile, read [soft-body-game.md](soft-body-game.md) before finalizing topology and mounting interfaces. Choose the actual solver and required deformation behavior early. Preserve the distinction between visual damage, breakable rigid parts, recoverable deformation and persistent structural damage.

An engine mesh can be visually detailed while its torque model remains absent. A rendered brake disc can be correct while the game brakes are misconfigured. Track those deliverables separately. For a static display request, vehicle dynamics can be explicitly inapplicable; for a driveable-car request, an unavailable engine leaves runtime acceptance unverified.

Define viewing obligations before spending detail: exterior chase cameras, cabin camera, cinematic close-ups, open hood, open doors, underside, workshop disassembly or damage states. Hidden parts can use simpler representations when their shadows, reflections, occlusion, articulation and later visibility still satisfy the brief. Do not delete an engine, room-like cabin or wheel housing merely because one current camera hides it.

## 2. Keep a decision graph

Store a compact vehicle contract containing authoritative dimensions, coordinate conventions, component identities, attachment frames, degrees of freedom, sources, assumptions and acceptance views. Use project IDs independent of Blender names. List dependencies explicitly enough to determine what a revision invalidates.

Examples: wheelbase affects axle centers, arch placement, underbody packaging and the camera-fit solution; wheel diameter affects arch clearance, ride height and target-engine wheel settings; dashboard placement affects the windscreen relationship, steering column and driver envelope; a door hinge affects the door shell, attached trim and sweep checks. The dependency is a reason to refresh relevant evidence, not a reason to rebuild every resource.

Keep construction history and procedural randomness stable. Do not reseed upholstery, paint wear or tire variants after an unrelated mesh edit. Preserve approved manual exceptions. Name which measurements describe nominal unloaded parts and which describe the loaded ride state.

Every consequential unsupported choice receives an assumption record: alternatives considered, reason for the selected hypothesis, confidence, dependencies and the most useful missing evidence. Continue with an editable assumption when it is sufficient for the requested visual outcome. Never relabel a plausible hidden system as verified reconstruction.

## 3. Coordinate parallel agents without competing scene writes

Use a lead to own the contract and one writer to own each canonical Blender state. Parallel specialists can research references, propose body surfaces, develop a mechanical or cabin candidate, author materials, and review images. They may write separate candidate files or disjoint explicitly assigned code resources; they must not mutate the same live scene concurrently.

Assign each task the base revision, allowed component IDs and properties, protected resources, input/source hashes, expected candidate artifacts and relevant gates. For a wheel task, include the accepted hub position, axle frame, rim/tire envelope, wheel housing, brake package and allowed steering/travel states. A specialist should not move the axle to make a wheel fit without proposing the contract change.

Require a proposal packet with the actual changed resources, parameter changes, tests performed, retained renders, unresolved issues and invalidated evidence. The canonical writer checks the base still matches before integrating. If the user changed an affected part, preserve that work and resolve the conflict explicitly.

Give an independent reviewer the original references, chosen tolerance/rubric and actual candidate images. Withhold the builder's preferred verdict. For a consequential comparison, shuffle candidate labels, permit ties and allow insufficient evidence. Multiple agents agreeing is not a measurement.

## 4. Use gates with scoped evidence

The following gates are a dependency structure, not a requirement to produce a long document for every small revision. A local material correction can reuse unchanged geometry evidence. A new vehicle needs the decisions on which later work depends.

| Gate | Required decision and evidence | Reject or retain uncertainty when |
|---|---|---|
| V0: Baseline and scope | Actual file/state, tool versions, scale convention, requested outcome, protected objects, source permissions and soft-body solver choice when required | Live and saved states are confused, input assets are missing or scope is unresolved |
| V1: Identity and references | Compatible vehicle identity, source ledger, camera/crop assumptions, metric anchors, comparison and held-out views | Different trims or perspectives are combined without explanation; one image is treated as exact depth evidence |
| V2: Package and hardpoints | Axle/wheel positions, body envelope, cabin/bulkhead/engine bay, relevant drivetrain paths and moving envelopes; deformable/rigid partition and mount design when required | Major volumes cannot coexist, route-to-wheel connectivity is incoherent, dimensions have no provenance |
| V3: Primary surfaces | Accepted silhouettes and proportions plus broad moving reflection checks, curvature transitions and panel boundaries | Detail hides an incorrect greenhouse, shoulder, fender volume or highlight defect |
| V4: Assemblies | Relevant body closures, glass/trim, cabin, engine bay, underside, brakes, steering and suspension with visible attachment and termination | Components float, penetrate unrelated systems, end without connections or belong to a different configuration |
| V5: Appearance | Source-backed materials, physical feature scale, consistent channels, neutral and intended-lighting views | Paint, glass, rubber or fabric look correct only under one concealing setup |
| V6: Articulation | Required steering, wheel spin, suspension and opening states, combined-state inspection and protected-state checks | A component moves on the wrong axis, rigid parts distort, links detach or an unchecked sweep is claimed clear |
| V7: Target delivery | Actual import and target-view/material/rig/collision/mass tests; actual driving and soft-body damage/stability tests when requested | A successful export file is presented as a working vehicle or engine behavior is inferred from Blender |
| V8: Closeout | Reopened candidate, resolved dependencies, editable sources, export manifest, evidence and remaining limits | Required files, material dependencies or accepted changes cannot be reproduced |

Set tolerances and the review rubric before comparing candidates. Derive them from reliable measurements, reference uncertainty, output resolution, expected camera range and the purpose of the asset. Avoid invented universal percentages, triangle counts or photorealism scores. A gate can pass for a named view/state and remain unverified elsewhere.

### Conditional requirements for condition and progression

When wrecks, repairs, restorations or upgrades are requested, add the relevant requirements below to the project contract. Use [vehicle-condition-progression.md](vehicle-condition-progression.md), [vehicle-material-research.md](vehicle-material-research.md) and [condition-runtime.md](condition-runtime.md). The existing helper minimums do not automatically enforce these project-specific requirements: add explicit `extra.` checks with actual dependencies, artifacts and acceptance criteria.

| Gate scope | Additional acceptance requirement |
|---|---|
| V0–V2 | Record source condition, target stages/branches, installed part identities, permitted transition scopes and compatible interfaces. Separate authored completion from observed damage and specify the real runtime representation when required. |
| V3–V4 | Inspect damaged/repaired geometry, panel returns, exposed inner structure, mounts and receiving interfaces. Show that missing or displaced parts reveal coherent geometry. Include dependent service connections and removed-part disposition. |
| V5 | Bind each consequential material to substrate/coating/process evidence, actual maps and metric scale. Retain comparable before/after/intermediate views and protected-region checks. Prove that a local repair preserves unaffected spatial marks and material instances. |
| V6 | Exercise relevant loose, repaired and upgraded assemblies through required poses. Inspect attachment authority, clearances, persistent mark anchoring and deformation bindings. An authored pose cannot establish a physical loose-panel simulation. |
| V7 | Exercise actual target transitions, variant compatibility, instance isolation, collision/mass/function changes and required runtime damage reconciliation. Check motion, texture streaming and visual stability from the gameplay views. |
| V8 | Reopen sources and, where gameplay is requested, load a fresh saved session. Confirm part/variant identity, persistent history and protected overrides; test interrupted transition/retry behavior where implemented. |

Bind the condition catalog, source snapshot, transition plan, mapping/mask manifest and actual runtime state to the affected evidence. A plan's declared parent digest does not observe the live scene. A passing operation-scope check does not establish that a label such as corrosion-treated or engine-running is physically correct. Retain that distinction in records and reporting.

Use three distinct status layers: operation execution, criterion outcome and stage readiness. A completed script can yield a failed criterion. A passing geometric criterion cannot establish appearance. A required missing, stale, unsupported or blocked check prevents that stage becoming ready.

Bind retained evidence to a specific scene/candidate revision, contract revision, affected input hashes, method/version, tolerance or rubric, state and output artifacts. Use local file hashes only for the dependencies they actually cover. A saved-file hash does not describe unsaved GUI edits, external procedural dependencies or every runtime property.

## 5. Observe before diagnosing

Use [blender-audit.md](blender-audit.md) for the bundled observer and [motion-constraints.md](motion-constraints.md) for its sampled anchor constraints. Their successful execution cannot establish unsupported collision, appearance or solver behavior.

Read the actual Blender scene before issuing edits: object/collection inventory, units and conversion, object and parent matrices, modifiers, evaluated geometry, visibility, material/image dependencies, armatures, bone rest transforms, pose state, actions and constraints. Discover the available API in the installed version instead of inventing operators.

Blender's dependency graph exposes evaluated geometry and object instances; inspection must use the corresponding evaluated/world transforms and release temporary meshes. A source-mesh vertex count alone misses modifiers and posed geometry. A list of datablocks alone misses repeated occurrences. The observer must state its scope and return unknown for unsupported representations. [P1]

Distinguish a background Blender process reading a saved file from a connection to the current interactive session. Take a candidate baseline before a mutation, apply one coherent change and inspect the result. Use explicit object references and stable IDs instead of relying on selection, active-object state or default names.

Choose observations that distinguish causes. Inspect silhouette and a neutral clay view for wrong shape; a moving strip reflection for broad surface defects; normal/tangent diagnostics for shading; a joint-axis view for rotation errors; a full-travel contact view for mechanical interference. Do not repeatedly change roughness to conceal bad body curvature or change wheel radius to hide an incorrectly converted rig.

## 6. Preserve work through failures

Treat modeling scripts as potentially partial. A Python exception, timeout or failed render can leave some objects created and others unconfigured. Record intended changes and confirmed results; inspect the actual scene before retrying. An automatic rerun should use stable IDs and deliberate target-setting behavior, not create duplicate vehicles.

Use separate candidates for substantial work, verify protected state and reopen saved output when persistence matters. Keep the previous accepted version until the candidate satisfies the relevant gates. Avoid broad delete, unconditional scene reset, application of all modifiers or global material replacement as a recovery shortcut.

Stop refinement when required evidence passes and no concrete unresolved defect justifies another iteration. After repeated failed fixes, revisit the shape hypothesis, source compatibility or diagnosis. Report the largest unresolved limitations plainly rather than accumulating invisible detail.

## 7. Run the evidence helper

Use `scripts/vehicle_evidence_gate.py` for a bounded ledger check. It runs in ordinary Python 3.9 or later and needs no Blender or game engine. The project planning template is [vehicle-contract.example.json](../assets/vehicle-contract.example.json). It inventories complete exterior, cabin, full selected engine/powertrain, underbody, articulation, mass ownership and game deformation decisions. Its unresolved fields are not supplied facts. The helper validates its hash and five identity/profile fields; it does not validate every mechanical planning field.

The [gate example](../assets/gate-contract.example.json) is structurally valid for game_soft_body through V0. Its scene/reference hashes and paths are placeholders and its evidence list is empty. It must block until replaced by an actual project and records; do not create fictional pass records to make an example succeed.

List the mandatory minimum checks for a selected profile and stage:

```bash
python3 /absolute/skill/scripts/vehicle_evidence_gate.py requirements \
  --profile game_soft_body --through V8
```

Evaluate an actual ledger with a fresh output filename:

```bash
python3 /absolute/skill/scripts/vehicle_evidence_gate.py evaluate \
  --contract /absolute/project/qa/gate-contract.json \
  --root /absolute/project \
  --output /absolute/project/qa/gate-result-001.json
```

Profiles are `visual_complete`, `articulated`, `game_rigid` and `game_soft_body`; stages run V0 through V8. Earlier-stage checks remain required at later stages. The fixed minimum cannot be removed from the contract. Every listed check is required, including additional IDs prefixed `extra.`. Add project-specific criteria instead of treating the minimum categories as an exhaustive specification. Changing the profile cannot bypass requirements while the separately hashed planning contract still declares another deliverable profile.

### Gate contract

The gate has exactly these top-level fields: `schema_version: "1.0"`, `project_id`, `vehicle_id`, `profile`, `through`, `scene_revision`, `contract_revision`, `scene`, `vehicle_contract`, `dependencies`, `checks`, and `evidence`. Identifiers start with an ASCII letter, then letters/digits/underscore/dot/hyphen, at most 128 characters. Revision strings are project identities, not automatic file-version discovery.

`scene` and `vehicle_contract` contain relative `path` and actual lowercase `sha256`. Each dependency adds a unique `id`. The scene, contract and dependencies must have distinct paths. Paths resolve from the explicit project root, regardless of the gate file location. Use normalized relative POSIX paths. Absolute paths, traversal, backslashes and symlink components are unsupported. The scene is hashed as saved bytes; unsaved Blender and engine state are not observed.

Each check contains `id`, `record_kind`, `scope`, `criterion`, `dependency_ids`, and `artifact_roles`. The requirements command returns permitted record kinds and minimum artifact roles for each mandatory ID. `blender_observation`, `engine_observation`, `visual_review`, `authored_review`, and `calculation` remain distinct. Engine-required checks reject authored or Blender evidence labels. Labels are declarations; the helper cannot authenticate that an engine actually ran.

Each evidence reference contains `check_id`, `path`, and `sha256`, pointing to a separate JSON record. Evidence records must use distinct paths and cannot replace source files. Missing records block the gate. File identity is based on exact bytes; editing a JSON file without changing its meaning still changes its byte hash.

### Evidence records and criteria

Every record contains exactly `schema_version`, `check_id`, `project_id`, `vehicle_id`, `scene_revision`, `contract_revision`, `scene_sha256`, `vehicle_contract_sha256`, `rule_sha256`, `dependency_hashes`, `record_kind`, `producer`, `run_id`, `observed_at_utc`, `scope`, `result`, `artifacts`, and `limitations`.

The identity/revision/hash/scope fields must match the active gate. `rule_sha256` is the helper's `digest(rule)` of the whole check definition using canonical JSON; changing its tolerance, scope, artifact requirements or dependency selection invalidates the old record. `dependency_hashes` must exactly map that rule's dependency IDs to their current declared hashes. `producer` contains nonempty `name` and `version`. The timestamp requires an explicit UTC offset. Freshness is established by content bindings, not by a timestamp alone.

`result` has `status` and `reason`. Only `pass` can satisfy a record; `fail`, `unknown`, `unsupported`, and `blocked` prevent it. `artifacts` is a nonempty list of unique `role`, `path`, `sha256` entries; each required role must be present. `limitations` is a nonempty list describing the evidence's actual boundaries. Image/video roles are declared artifact purposes; the helper hashes files but does not decode their content or prove they were reviewed. Retain and inspect the actual images separately.

A review criterion contains `mode: "review"` and a concrete `acceptance` statement. The helper checks the recorded assessment and bindings; it cannot repeat the visual judgment. A numeric criterion contains `mode: "numeric_range"`, `acceptance`, `artifact_role`, `pointer`, `unit`, `min`, and `max`. It requires an observation/calculation kind and reads the number from that hashed JSON artifact using the supplied JSON Pointer. It rejects missing, boolean, nonfinite or out-of-range values even if a producer asserted pass. Units are declared labels; the helper performs no unit conversion.

Do not promote an observer's broad unverified scope into a full-scene pass. A supported narrow measurement may satisfy a correspondingly narrow numeric criterion; unsupported topology, collisions, appearance and continuous movement need their own evidence. The motion helper tests only its supplied sampled constraints. The [mass-properties helper](mass-properties.md) aggregates supplied data; target mass/CG/inertia and deformation checks still require runtime evidence.

### Results and limits

A successful ledger yields `gate.status: records_complete` and `check.status: pass` for `declared_evidence_ledger`. **It always leaves `stage.readiness: unverified`.** Inspect the actual evidence and satisfy the broader project gates before accepting a model. A malicious or mistaken producer can still label fictional observations as real; file hashes establish identity and freshness, not truth.

Exit code 0 means records complete; 2 means the valid ledger is blocked; 1 means invalid input, output conflict or execution failure. Outputs are written exclusively and never overwrite existing evidence, including dangling symlinks. File hashing checks size/mtime/identity before and after reads and again before completion, but this is not a transaction or guarantee against every concurrent filesystem change.

Bounds are 8 MiB per JSON file, nesting depth 32, 128 dependencies/checks/records, 32 artifacts per evidence record, 4 GiB per hashed file and 16 GiB of unique hashed file reads. Duplicate JSON keys, nonfinite numbers, unsupported fields and unsupported paths are rejected. There is no generic script evaluation, network fetching or scene mutation.

Run the portable suite:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s /absolute/skill/tests -p test_vehicle_evidence_gate.py -v
```

The synthetic fixtures exercise ledger behavior. Their observation labels do not represent Blender or engine execution, and their complete records do not certify a real car.

## Sources

- **P1:** Blender [Dependency Graph API](https://docs.blender.org/api/4.3/bpy.types.Depsgraph.html) and [Object API](https://docs.blender.org/api/current/bpy.types.Object.html). Evaluated data, instances and temporary-mesh lifetime; match the installed Blender version.
- The gate names, coordination method and acceptance procedures above are authored workflow recommendations. They are not OEM standards or automated guarantees.
