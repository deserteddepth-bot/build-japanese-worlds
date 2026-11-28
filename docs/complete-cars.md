# Complete Car Modeling

Matterwright's [`build-complete-cars`](../skills/build-complete-cars/SKILL.md) skill guides an AI assistant through building, refining and inspecting a complete vehicle in Blender. It works from photographs, dimensions, diagrams or an existing scene, with explicit handling of missing information and fictional designs. The package contains modeling instructions, technical guides, six focused Python helpers and synthetic examples. Actual vehicle geometry is constructed and reviewed within the project.

Choose the intended result at the start: `visual_complete`, `articulated`, `game_rigid` or `game_soft_body`. Each profile changes the evidence needed for acceptance, including required views, moving assemblies and destination-runtime behavior.

## What complete means

The workflow covers the body, glazing, lights, trim, opening panels, wheels, tires, brakes, steering, suspension, powertrain, cabin, supporting structure and installed services. Hidden components receive a declared representation when they matter for attachment, shadows, mass, movement or later damage. Detail follows the requested inspection views and use of the asset.

The [engine and drivetrain guide](../skills/build-complete-cars/references/engine-and-drivetrain.md) treats a full engine as both a mechanical core and an installed assembly. Its inventory includes the block and head, crankshaft, rods, pistons, valve and timing mechanisms, lubrication, cooling, intake and exhaust, fuel and ignition, electrical equipment, accessories and mounts, as applicable. Transmission, final drive, shafts and driven hubs form a connected power path. Electric and hybrid layouts follow their actual architecture. Unknown internal dimensions remain editable assumptions; cutaways and disassembly require the corresponding internal geometry.

The [mechanical guide](../skills/build-complete-cars/references/mechanical-systems.md) establishes component interfaces and movement relationships. The [body guide](../skills/build-complete-cars/references/body-surfaces.md) addresses silhouette, curvature, topology, panel transitions and revealing reflection checks. The [cabin guide](../skills/build-complete-cars/references/cabin-and-closures.md) covers floor and firewall, seats and mounts, controls, dashboard, trim, hinges, seals and receiving surfaces. Doors, hood and hatch are reviewed in their required open and closed states.

[Material guidance](../skills/build-complete-cars/references/materials-and-lookdev.md) covers paint, coated and bare metal, plastic, rubber, glazing, lamps and upholstery. Texture scale, grain direction, seams, wear and lighting are checked at the intended viewing distance. Neutral, cockpit, through-glass, night and damage views expose different problems.

## From references to an inspected assembly

Begin by resolving vehicle identity, year, trim, market, steering side and mechanical layout. The [reference workflow](../skills/build-complete-cars/references/reference-reconstruction.md) separates observed, documented, derived and assumed information. Establish credible dimensions and reserve wheel travel, cabin, powertrain and closure space before adding fine detail.

Components receive stable identities, local frames, attachment rules, material ownership and mass ownership. Accepted geometry and unrelated edits are preserved. Changes to a major dimension trigger review of its dependent assemblies and evidence.

The [quality gates](../skills/build-complete-cars/references/quality-gates.md) progress from identity and packaging through surfaces, complete assemblies, appearance, articulation, target behavior and reopened delivery. Actual images and observations accompany numerical reports. A successful helper run supports only its documented check.

## Researched materials and persistent progression

The [material research guide](../skills/build-complete-cars/references/vehicle-material-research.md) connects a part's identity to substrate, manufactured finish, coating layers, failure mechanism, acquired texture maps and actual rendered evidence. Painted steel, aluminum, plastic, rubber, glazing and concealed surfaces receive their own researched treatment. Stable masks and metric feature scale preserve appearance through edits and movement.

The [condition progression guide](../skills/build-complete-cars/references/vehicle-condition-progression.md) develops the same vehicle through wrecked, stabilized, mechanically repaired, panel-repaired, refinished and optionally upgraded configurations. Geometry, soil, coating, corrosion, attachment, function and equipment remain separate. A hanging fender has a receiving assembly, surviving mounts, exposed backside, movement authority and relevant collision. Replacing it creates a new part identity while preserving unaffected vehicle history.

The [shared runtime guide](../skills/build-complete-cars/references/condition-runtime.md) covers per-instance material state, persistent versus transient effects, mesh/attachment/function bindings, candidate application, save/load, reimport and actual target verification. These guides do not supply a finished repair system. See the [suite analysis](materials-and-progression.md) for the implementation boundaries and worked examples.

## Six focused helpers

| Helper | What it checks |
|---|---|
| [`camera_fit.py`](../skills/build-complete-cars/scripts/camera_fit.py) | Fits a seeded camera pose using supplied pinhole intrinsics, noncoplanar 3D/2D correspondences and held-out points. It requires known inputs; it does not calibrate an arbitrary photograph or discover landmarks. See [camera fitting](../skills/build-complete-cars/references/camera-fitting.md). |
| [`blender_vehicle_audit.py`](../skills/build-complete-cars/scripts/blender_vehicle_audit.py) | Observes declared anchors and evaluated supported meshes in the current Blender pose, including bounds and selected topology diagnostics. It does not advance animation or certify collision. See [Blender audit](../skills/build-complete-cars/references/blender-audit.md). |
| [`vehicle_motion_check.py`](../skills/build-complete-cars/scripts/vehicle_motion_check.py) | Checks declared link lengths, sliding ranges and frame-relative anchors across supplied pose samples. It does not solve a linkage or prove continuous clearance. See [motion constraints](../skills/build-complete-cars/references/motion-constraints.md). |
| [`vehicle_mass_properties.py`](../skills/build-complete-cars/scripts/vehicle_mass_properties.py) | Aggregates supplied disjoint masses, centers and optional inertias. Missing inertia stays incomplete; the report does not configure a physics engine. See [mass properties](../skills/build-complete-cars/references/mass-properties.md). |
| [`vehicle_evidence_gate.py`](../skills/build-complete-cars/scripts/vehicle_evidence_gate.py) | Checks required records, revisions, dependency bindings, artifact hashes and supported numerical criteria. `records_complete` describes those records, without authenticating their producers or judging the asset's visual and physical truth. |
| [`condition_progression.py`](../skills/build-complete-cars/scripts/condition_progression.py) | Validates declared source/parent snapshots, narrow condition operations, part/event history, branch isolation and declared variant/interface compatibility. It produces proposed snapshots and unverified obligations, without observing or changing a scene. See the [contract](../skills/build-complete-cars/references/condition-progression-contract.md). |

## Soft-body preparation and game handoff

The [soft-body guide](../skills/build-complete-cars/references/soft-body-game.md) starts with the intended solver and damage behavior. It separates visible meshes, physical structure, collision, attachments and render bindings. Engine and gearbox assemblies retain their intended substantially rigid behavior while panels, structural regions and mounts receive appropriate deformation or breakage roles.

Preparation includes mass ownership, rest state, mounting interfaces, detachment, exposed inner surfaces and planned impact checks. [Handoff guidance](../skills/build-complete-cars/references/rigging-and-handoff.md) covers articulation, export and destination inspection. The package supplies neither a complete crash solver nor an automatic JBeam generator. A working soft-body vehicle still requires observed stability, deformation, collision, binding and damage behavior in the selected runtime. No live Unreal Engine or BeamNG validation is claimed here.

## Validation and repeatable commands

The package's validation separates host calculations from actual Blender execution:

| Suite | Passed checks | Scope |
|---|---:|---|
| [Evidence gate](../skills/build-complete-cars/tests/test_vehicle_evidence_gate.py) | 26 unit tests | Record requirements, freshness, artifact bindings and failure handling |
| [Mass properties](../skills/build-complete-cars/tests/test_vehicle_mass_properties.py) | 14 unit tests | Synthetic mass and inertia cases, ownership and input/output handling |
| [Motion constraints](../skills/build-complete-cars/tests/test_vehicle_motion_check.py) | 23 unit tests | Synthetic sampled constraints, missing observations and preservation checks |
| [Condition progression](../skills/build-complete-cars/tests/test_condition_progression.py) | 18 unit tests | Scoped operations, stale snapshots, branches, replacement history, compatibility, dependency invalidation and exclusive output |
| [Blender audit](../skills/build-complete-cars/tests/test_blender_vehicle_audit.py) | 23 unit tests in Blender 4.3.2 | Actual Blender observations of disposable synthetic fixtures |
| [Camera fitting](../skills/build-complete-cars/tests/test_camera_fit.py) | 19 regression scenarios | Synthetic projection, outliers, invalid inputs and output preservation |

These results establish helper behavior within the tested scope. The Blender fixtures exercise real Blender, but are not a reconstructed car. Synthetic camera and mechanical inputs do not establish real photographic accuracy, vehicle dynamics or game integration.

The host commands below were checked on Linux with Python 3.12.14. The camera dependencies are listed in [requirements.txt](../skills/build-complete-cars/requirements.txt). From the repository root, run:

```bash
cd skills/build-complete-cars
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_vehicle_evidence_gate.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_vehicle_mass_properties.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_vehicle_motion_check.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_condition_progression.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/condition_progression.py validate --input assets/condition-progression.example.json
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_camera_fit.py
PYTHONDONTWRITEBYTECODE=1 blender --background --factory-startup --python-exit-code 1 \
  --python tests/test_blender_vehicle_audit.py
```

The camera runner requires NumPy and SciPy and must be run directly. The Blender suite requires the `blender` executable and a fresh background process because its fixtures create and remove scene objects. Ordinary host-Python discovery skips that suite.
