# Game soft-body vehicle design and verification

Use this guide whenever the user requests a deformable car, crash damage, a soft-body chassis or damaged mechanical behavior. Treat this as a core vehicle requirement when the selected profile is `game_soft_body`. Establish the solver and representation while planning the package; adding it after a finished monolithic body and rig can invalidate topology, joints, material segmentation and collision.

The skill supplies planning, observation, mass aggregation, sampled motion checks and evidence validation. It does not include a complete deformable-vehicle solver, a JBeam generator or a verified Unreal damage implementation. A deformation guide, Blender soft-body demonstration or complete evidence ledger cannot substitute for actual target-runtime results.

## Contents

1. [Specify the required deformation](#1-specify-the-required-deformation)
2. [Select the actual solver](#2-select-the-actual-solver)
3. [Separate representations and ownership](#3-separate-representations-and-ownership)
4. [Model masses, mounts and structure](#4-model-masses-mounts-and-structure)
5. [Bind rendering and collision deliberately](#5-bind-rendering-and-collision-deliberately)
6. [Prove a small runtime mechanism](#6-prove-a-small-runtime-mechanism)
7. [Test impacts, stability and reset](#7-test-impacts-stability-and-reset)
8. [Gate the actual result](#8-gate-the-actual-result)
9. [Primary documentation](#9-primary-documentation)

## 1. Specify the required deformation

Write observable requirements for the game. Distinguish recoverable deflection, lasting dents or crush, tearing/breaking attachments, detached parts, suspension damage, wheel misalignment and loss or alteration of driving capability. Specify which effects must feed back into collision or handling and which are intentionally cosmetic. A visual dent, a broken rigid bumper and a deforming load-bearing structure establish different capabilities.

Name the relevant assemblies and states. The body shell may retain a permanent crease while a rigid engine/gearbox assembly moves through damaged mounts. A door can bend, unlatch and detach as separate events. Glass and lamp damage may use different graphical and collision representations. Keep the response proportional to the intended game style; do not make every component uniformly flexible to signal that the car is soft-body.

Set the required camera, interaction and performance scope. Include the post-impact view and exposed engine/cabin regions when damage can reveal them. Missing inner panels, unsupported engine parts or a hollow cabin can become obvious only after a closure moves or an outer panel separates.

## 2. Select the actual solver

Record the target engine and version, solver/plugin and version, license/access, supported authoring route, runtime platform and evidence of the required capabilities. Read matching documentation and inspect the available project APIs. Selection remains unresolved until a representative test demonstrates the consequential mechanism. Useful geometry work can continue with explicit interfaces, but do not freeze an incompatible export or claim a working soft-body car.

| Route | What the documented system establishes | What the vehicle project must still prove |
|---|---|---|
| Conventional Unreal Chaos Vehicles | Vehicle behavior around a skeletal representation, wheel configuration and a physics asset. [S1] | Any persistent body deformation, deforming collision, breakable powertrain mounts and damaged handling beyond the chosen system's actual implementation |
| Chaos Modular Vehicles | Geometry Collection/Cluster Union composition with modular simulation and runtime part construction/destruction. [S2] | The requested continuous deformation or persistent metal-like crush; rigid breakaway composition alone is insufficient evidence |
| Chaos Flesh | Tetrahedral soft-body simulation, low-resolution runtime geometry, render deformation and documented solver interactions; developed primarily for muscle deformation. [S3] | Suitable persistent damage, structural failure, contact/coupling and performance for this specific car and impact behavior |
| BeamNG JBeam target | A vehicle-oriented node/beam representation with separate graphical meshes and configurable deformation/breakage. [S4–S7] | A correctly authored, stable vehicle with correct mass, structure, bindings, systems and tested crash behavior; a Blender mesh is not the JBeam structure |
| Another or custom game solver | Only the capabilities demonstrated by its actual API, documentation and prototype | Material response, plasticity/damage rules, contacts, coupling, persistent topology/state, reset and target-hardware cost |

Do not assume that JBeam can be dropped into Unreal or that a skeletal car becomes fully deformable when Chaos Vehicles is enabled. The target formats, units, structures and solver ownership differ. For an Unreal project seeking BeamNG-like behavior, use BeamNG as a researched architectural example while proving the actual Unreal implementation independently.

Flesh's overview documents generated tetrahedral volumes from closed source surfaces, particle properties, constraints, substepping and rendering transfer. It also describes one-way environmental collision controls and other rigid-body contacts. Those statements do not establish the two-way feedback or permanent metal damage required by a vehicle brief. Test the selected collision path, constraint update order and damage law; do not infer them from the word soft-body. [S3]

## 3. Separate representations and ownership

Maintain a mapping across the following layers. A resource can participate in more than one layer, but its role and update direction must remain explicit.

| Layer | Required design record |
|---|---|
| Render surfaces | Visible panel boundaries, inner surfaces, trim, glass, engine/cabin detail, material regions and expected deformation quality |
| Deformable structure | Solver nodes/elements/cages, connections, rest state, material or game response parameters and failure rules |
| Rigid assemblies | Engine, gearbox, differential or other chosen rigid approximations, their local frames, mass/CG/inertia and attachment interfaces |
| Collision/contact | Ground/world, vehicle/vehicle, self-contact and relevant internal interactions; collision updates after deformation or separation |
| Joint and mount network | Allowed motion, stiffness/damping where implemented, limits, break criteria, attachment ownership and post-break state |
| Visual binding | How render vertices/parts follow solver structure or rigid transforms, supported topology changes and exceptional rigid regions |
| Vehicle controls | Who computes torque, steering, braking, suspension response and resulting forces/transforms before and after damage |

Assign one owner for each force, transform and physical mass. Two systems must not independently apply suspension travel or the same force to the same representation. Define whether the driving system consumes deformed hardpoints, a damaged wheel state or an intentionally simplified proxy. If damage remains cosmetic, record that boundary in the requested outcome.

Keep the intact editable source and a clearly separated simulation/export representation. Visual subdivision and dense internal detailing should not automatically become thousands of simulation elements. Conversely, a visually smooth panel may need an appropriate simulation structure even when it has few visible seams. Derive both resolutions from tested behavior and camera requirements.

## 4. Model masses, mounts and structure

Treat the full engine model as a coherent assembly with documented internal/external geometry and interfaces. Its game representation can remain a mostly rigid aggregate if that matches the chosen simulation. The mounts connect that aggregate to deformable or rigid chassis regions; the engine should not dissolve into a rubber-like part of the fender. Include gearbox and other heavy assemblies using their actual arrangement or an explicit surrogate.

Use disjoint mass ownership. If an aggregate engine mass includes crankshaft, heads and accessories, do not add those masses again merely because their meshes are separate. Track fuel, occupants, cargo, batteries and variant equipment only as required by the project. Label measured, source-backed, estimated and authored gameplay values separately.

Use [mass-properties.md](mass-properties.md) for the supplied aggregation helper. It computes from declared component data; it cannot infer real mass, principal inertia or load paths from pictures. Missing inertia data must not be silently replaced with a complete-looking tensor. Verify the target's actual configured/calculated mass, CG and inertia independently, including unit and frame conversion.

Define the structural hierarchy and attachment intent from the selected car. Preserve a coherent passenger/cabin volume, crushable regions and outer skins where that suits the requested game model, but do not assign real structural strength without evidence. Treat mesh/material color as appearance; it does not determine a solver's constitutive or failure behavior.

BeamNG distinguishes node masses from beam connections and provides separate parameters for stiffness, damping, permanent deformation and breaking. Its documentation warns that incompatible node masses and stiffness/damping can cause unstable behavior. Use this separation as a design lesson; do not copy example constants between cars, unit systems or solvers. [S4, S5]

Choose mount locations and local frames before detailing brackets. Define how relative movement, limits and failure should work. Verify a mount failure changes only the intended connectivity and that the resulting rigid assembly remains represented in rendering and collision. Record how hoses, wiring and exhaust attachments behave across that motion or failure.

## 5. Bind rendering and collision deliberately

Inspect binding at intact, moderately deformed and severe-but-supported states. Look for unmapped vertices, inappropriate cross-panel influence, spikes, stretched seams, inverted surfaces, floating trim, disappearing glass and normals/tangents that no longer describe the deformed surface. Preserve required inner geometry and avoid using opacity or darkness to conceal broken binding.

BeamNG flexbodies map rendered vertices to node groups; its documentation explains failures caused by unsuitable node arrangements, collinear groups, duplicate positions and unrelated outliers. This illustrates why rendering topology and simulation topology need a deliberate correspondence. It is not a universal binding algorithm for Unreal or another solver. [S6]

Check collision independently of appearance. A visibly dented fender can retain an unchanged collision shape; a detached panel can remain attached in collision or keep influencing the intact body. Define the required response and test contact against it. Document deliberate approximations, including collision that remains coarse after damage, instead of claiming the rendered deformation is automatically physical.

BeamNG's nodes and triangles handle different collision roles, while its beams are connections. Its vehicle axes also differ from an X-forward Unreal frame. Read the target-specific convention rather than translating only the visible meshes and assuming the structure follows. [S5, S7]

Provide supported topology/break boundaries before authoring detachment. Keep the renderer, collision, mass, joint and controller state synchronized when a connection breaks. Ensure a detached part is no longer double-counted in its former parent and does not continue receiving a parent transform that should have ended.

## 6. Prove a small runtime mechanism

Before preparing the entire car, make a candidate that exposes the difficult interaction: a representative deformable body region, one rigid powertrain proxy with explicit mounts, one moving wheel/suspension interface, a render surface and the required collision. Use source-backed or clearly synthetic dimensions and parameters; a synthetic pilot tests the method, not the final car.

Demonstrate the intended elastic recovery separately from permanent damage. Demonstrate a configured attachment failure separately from general deformation. Verify that the rendered surface and contact representation follow the required state, that the rigid proxy retains its intended shape, and that its mount response follows the selected model.

Record the exact solver build, settings, timestep/substeps, initial conditions, geometry/configuration hashes, motion/collision inputs, expected behavior and observed result. Retain both debug views and actual game-camera captures. A cached animation can prove visual playback; it does not prove the runtime responds correctly to a different collision.

Inspect quiet rest behavior before impact. Do not hide spontaneous oscillation, explosions or initial penetration by damping away all meaningful response. Diagnose geometry, connectivity, mass/stiffness relationships, constraint contradictions, timestep and collision configuration separately. Change one coherent cause group, then repeat the relevant test.

## 7. Test impacts, stability and reset

Choose scenarios from the game and intended implementation. Relevant coverage can include frontal and offset contacts, side contacts, wheel/curb interactions, combined suspension travel, a configured breakaway part, powertrain mount response and repeated impacts. Assign obstacle shapes, speeds, directions, initial states and acceptance conditions before evaluating. Do not invent one universal crash speed or deformation amount for every car.

Inspect post-impact driving or the explicitly intended loss of function. Check wheel alignment, ground contact, steering/braking authority, detached-component filtering, body penetration, cabin/engine exposure and any data passed between the deformation and driving solvers. A successful impact that leaves the next frame or reset broken is incomplete.

Compare representative timestep/substep and performance conditions within the target game's supported range. Record CPU/GPU cost, solver cost, relevant spikes and the number of active/damaged vehicles. Determine whether detail can be reduced without changing the required physical response or visual reading. Runtime proof requires the actual engine and hardware conditions, not a Blender viewport or a host-side mock.

Verify reset, respawn, save/reload and reimport behavior required by the game. Restore the correct rest geometry and constraints, clear obsolete damage state, and retain intended authored settings. Reopen the saved target project to verify binding and asset dependencies persist. Keep the pre-impact and accepted source versions available.

## 8. Gate the actual result

Use the `game_soft_body` profile in [quality-gates.md](quality-gates.md). Its executable ledger requires early solver selection and deformation design, later actual binding evidence, observed target mass properties, runtime damage/stability evidence and persistence. The record checker verifies declared file freshness and numeric criteria; it cannot authenticate a producer or judge a crash video.

The [Blender audit](blender-audit.md) can observe declared geometry/anchors. The [motion checker](motion-constraints.md) can test supplied sampled distance/range constraints. Neither establishes a deformable car, plasticity, solver stability, continuous collision clearance or engine coupling. Do not turn their scoped pass into a soft-body completion claim.

If a selected system cannot demonstrate a required behavior, revise the representation or solver choice and preserve the useful asset work. If runtime access is missing, finish the model, mappings and candidate configuration that can be verified, then keep required runtime stages unverified. Report exactly which behavior is observed, approximated, authored or still unresolved.

## 9. Primary documentation

Checked 2026-11-28. The production procedure above is authored guidance. Sources establish the stated systems' documented mechanisms, not a completed implementation of this skill.

- **S1:** Epic, [How to Set up Vehicles](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-set-up-vehicles-in-unreal-engine).
- **S2:** Epic, [Chaos Modular Vehicles Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-modular-vehicles-overview).
- **S3:** Epic, [Chaos Flesh Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-flesh-overview).
- **S4:** BeamNG, [Introduction to JBeam](https://documentation.beamng.com/modding/vehicle/intro_jbeam/).
- **S5:** BeamNG, [Beams](https://documentation.beamng.com/modding/vehicle/sections/beams/).
- **S6:** BeamNG, [Flexbodies](https://documentation.beamng.com/modding/vehicle/sections/flexbodies/).
- **S7:** BeamNG, [Nodes](https://documentation.beamng.com/modding/vehicle/sections/nodes/).
- **S8:** BeamNG, [JBeam Debug Tools](https://documentation.beamng.com/modding/vehicle/intro_jbeam/debugtools/). Use actual structure, deformation and break-group views when BeamNG is the target.
