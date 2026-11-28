# Vehicle articulation and engine handoff

Use this guide after the vehicle package and relevant assemblies are coherent. A representation can be visually complete, articulated, imported or driveable; record which of those states has actually been established. This guide supplies no complete rig, exporter or physics controller by itself.

For game soft-body work, [soft-body-game.md](soft-body-game.md) is a required companion. Select the deformation solver and define its coupling to rigid assemblies before freezing the export rig.

## Contents

1. [Choose the representation](#1-choose-the-target-representation)
2. [Frames and pivots](#2-establish-frames-centers-and-pivots)
3. [Movement ownership](#3-assign-movement-ownership)
4. [State coverage](#4-build-a-state-coverage-matrix)
5. [Diagnostic import](#5-prove-the-import-with-one-diagnostic-candidate)
6. [Vehicle system verification](#6-verify-the-actual-vehicle-system)
7. [Appearance and performance](#7-inspect-appearance-and-performance-in-motion)

## 1. Choose the target representation

For a static display, separate logical assemblies can remain ordinary meshes with useful pivots and material assignments. For opening panels or other prescribed motion, define the required hierarchy or armature and retain the articulation contract. For a game vehicle, select the actual target system before designing its export hierarchy.

Epic's conventional Chaos Vehicles workflow uses a skeletal mesh together with a physics asset, animation and vehicle Blueprints, wheel configuration and engine-torque data. The visible mesh of an engine does not create those behaviors. Record the exact engine version, plugins, movement component, animation route and expected input system. [P2]

Chaos Modular Vehicles is a separate route based on Geometry Collection components and a Cluster Union with simulation modules; it supports construction/destruction-oriented composition. Do not apply a conventional skeletal-vehicle recipe to it without a deliberate conversion. Use the project's existing system unless the user asks to change it. [P3]

A physical solver or handling system can use a simpler internal representation than the rendered vehicle. Record that mapping explicitly. Model detail, animation complexity and simulation complexity are independent budgets.

## 2. Establish frames, centers and pivots

Define the vehicle frame and its unit conversion once. Name front/rear and left/right from the vehicle occupant's perspective. Use an asymmetric axis fixture so a flipped or rotated import cannot appear correct merely because the body is almost symmetric.

Unreal uses a left-handed, Z-up coordinate system with positive X forward and positive Y right. Its vehicle art guide specifies X-forward/Z-up root and wheel joint frames, centered wheel joints and rigid wheel skinning; its conventional setup rotates wheels about Y and steering about Z. These are target-space requirements, not a command to blindly draw Blender bones along a particular screen axis. [P4, P5]

Blender bones have a local Y direction from head to tail, with roll controlling the remaining orientation. Inspect local matrices and the exported result instead of equating the visible bone stick with Unreal's wheel axis. [P6] Keep wheel center, axle/spin direction, steering axis and suspension travel definition as separate data even when a simplified rig aligns some of them.

Each moving assembly needs a pivot or constraint frame, parent, allowed degrees of freedom, limits and a source or explicit authored assumption. Examples include hood and door hinges, steering column, wheel/hub rotation, suspension links, shock ends and wiper pivots. Test the actual sweep; a hinge placed on a convincing seam can still make a panel cut through its neighboring bodywork.

Set a deliberate rest and ride state before skinning or animation. Blender documents that applying armature object transforms does not update pose locations, animation curves or constraints. Avoid treating a late global apply-transform command as a harmless export repair. Make a candidate and check dependent data when changing an established frame. [P7]

## 3. Assign movement ownership

Specify which system drives each degree of freedom. Do not let a Blender constraint, baked animation and engine wheel controller all independently apply the same steering or suspension transform.

Rigid parts should retain their shape through movement. Bind rigid wheel geometry coherently, keep body/cabin parts with their intended body assembly, and separate moving closures from adjacent trim. For flexible hoses, boots or belts, define an appropriate representation and inspect deformation rather than applying soft weights to every nearby part. Record an intentional simplification when an unseen flexible connection is omitted.

Distinguish a spinning hub/disc/wheel from steering and suspension members. A visual linkage must remain attached to its declared pivots through its range. Aiming a rod at a target only establishes orientation; it can conceal changing length, incompatible pivots or a disconnected end. Check endpoint agreement and rigid-link lengths where those quantities are part of the chosen mechanism.

Epic's double-wishbone example explicitly separates simulated wheel bones from visible linkage-driven wheel placement. It demonstrates animation techniques for reconciling a simplified wheel movement representation with visible suspension. Treat this as a useful architecture example, not a measurement of the user's car or a general kinematic/force solver. Some current instructional pages retain older node/class terminology; verify the available node and API in the installed plugin. [P8]

## 4. Build a state coverage matrix

Name the relevant states and combinations before inspecting motion. Include nominal ride, permitted compression and rebound, steering center and both locks, wheel spin, and relevant open-panel positions. Include opposing wheel travel or body articulation where the chosen vehicle representation requires it. A centered wheel that clears at rest can interfere during combined steering and travel.

For each state retain a transform record and a diagnostic capture exposing the mechanism. Inspect tire-to-arch and tire-to-body clearance, wheel-to-brake compatibility, link endpoints, shock travel representation, driveshaft/shaft connections, flexible routes and open-panel intersections. Tie each check to the correct component pair and expected allowed contact. Do not mark all mesh overlaps as errors: tires meet the road, trim may overlap at a designed joint, and skinning representations can have intentional shared boundaries.

Discrete samples reveal defects at those samples; they do not prove an entire continuous sweep clear. Add samples around closest approaches or use a suitable verified swept/continuous method for consequential clearance claims. A bounding-box separation can establish a conservative non-overlap for the represented bounds; overlapping bounds alone do not prove mesh penetration. Surface intersections alone can also miss full containment. State the method's limits.

Use [motion-constraints.md](motion-constraints.md) for the bundled sampled anchor-distance checks. They can identify violations of declared rigid lengths, telescoping ranges and fixed anchors, but do not solve a suspension or establish collision-free sweeps.

Run spin and steering separately first, then combine them with travel. Inspect body-follow behavior, cockpit parts, door attachments and lights through the same transformations. Return to the nominal state and verify that the canonical rest state and unrelated resources have not drifted.

## 5. Prove the import with one diagnostic candidate

Keep the accepted Blender source editable. Export an explicit candidate collection or hierarchy, record the exporter and importer versions/settings, and retain the source-to-target map of component IDs, bones, material slots and assets. Do not export unrelated scene contents or silently rename accepted rig identities.

Use a small representative candidate containing the body root, the required wheel configuration, an asymmetric orientation marker, one relevant rigid attachment, and a material/normal test. Inspect measured size, wheel centers, axes, rest pose, material slots, normals/tangents and collision in the destination. A reimport into Blender can detect a local round-trip defect but cannot establish Unreal behavior.

Epic documents FBX 2020.2 for its FBX pipeline. Import controls can change reference pose, units, axis conversion, normals and materials. Record the actual selections and avoid applying the same conversion twice. Do not assume another importer, Interchange or a newer default exposes identical options. [P9, P10]

Test one scoped source edit and reimport it into a candidate. Confirm that accepted material overrides, rig assignments, collision and project-side adjustments survive according to the ownership contract. If an importer replaces them, adapt that contract and process deliberately before importing the entire finished vehicle.

## 6. Verify the actual vehicle system

Inspect physics shapes instead of accepting an automatic asset as correct. Compare the chosen collision and wheel-contact representations with the visual mesh at rest and in motion. The wheel model's appearance, its nominal radius and the configured contact radius must agree to the required visual tolerance. A physics-shape problem must not be hidden by arbitrarily rescaling the body.

For conventional Chaos, verify the wheel-to-bone and wheel-class mapping, affected steering/driven/braked wheels, suspension bounds and actual input response. Engine, transmission and differential settings need source-backed or explicitly authored gameplay values. Do not derive mass, inertia, grip or a torque curve from the decorative engine mesh. The basic setup guide supplies the system structure, while exact values and behavior require project-specific tests. [P2]

Use the installed wheel API and settings to identify the actual trace/sweep representation. The API exposes wheel radius, suspension axis and travel limits, offsets, and trace/sweep choices; old art guides' simplified descriptions must not replace that observation. [P11]

Inspect the target's mass ownership, center of mass and inertia using the declared basis and [mass-properties.md](mass-properties.md). Avoid counting detailed engine internals again when their mass is already owned by an aggregate powertrain component. An aggregate calculation is preparation; observed target settings and behavior remain required.

Run a controlled scene covering rest on level ground, acceleration, braking, straight travel, left/right turning, relevant bumps and the required speed range. Capture visible movement and diagnostic contact/force information. Test reset/reload behavior and changes in timestep or performance conditions where relevant to the project. This establishes behavior for recorded conditions, not real automotive engineering validation.

Epic documents vehicle debug views for center of mass, origins, wheel contact, suspension limits/rays and forces, plus vehicle timing counters. Use a small relevant subset, record temporary overrides and restore them before final acceptance. [P12]

## 7. Inspect appearance and performance in motion

Verify body highlights, wheel spin, tire/contact reading, transparent glass, lit gauges, lamps, cabin visibility and any animated closures from the actual game cameras. Examine temporal shimmer, wheel aliasing, motion blur, reflection changes, disappearing interior pieces and unexpected culling. A still render cannot establish those behaviors.

Choose mesh, material, texture and animation budgets from the target cameras and measured cost. Preserve recognizable silhouette, wheel openings, readable cabin regions and required animated bones through simplification. Test the actual LOD transitions and material assignments. Recheck the installed renderer's support for skeletal geometry, transparency and special material features instead of repeating version-independent claims about Nanite or ray tracing.

Reopen the saved target project and check accepted assets/assignments before delivery. Report Blender preparation, actual import, articulation and driving evidence separately. If the target is unavailable, deliver the verified source and manifest while keeping required engine stages unverified.

## Sources

Sources checked 2026-11-28. Select documentation matching the installed version; current URL defaults can change.

- **P2:** Epic, [How to Set up Vehicles](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-set-up-vehicles-in-unreal-engine).
- **P3:** Epic, [Chaos Modular Vehicles Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-modular-vehicles-overview).
- **P4:** Epic, [Coordinate System and Spaces](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine).
- **P5:** Epic, [Vehicle Art Setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/vehicle-art-setup-in-unreal-engine).
- **P6:** Blender, [Bone Structure](https://docs.blender.org/manual/en/latest/animation/armatures/bones/structure.html).
- **P7:** Blender 4.3, [Apply Object Transforms](https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/apply.html).
- **P8:** Epic, [Double Wishbone Suspension Vehicle](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-build-a-double-wishbone-suspension-vehicle-in-unreal-engine).
- **P9:** Epic, [FBX Skeletal Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine).
- **P10:** Epic, [FBX Import Options Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-import-options-reference-in-unreal-engine).
- **P11:** Epic, [UChaosVehicleWheel](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/ChaosVehicles/UChaosVehicleWheel?application_version=5.8).
- **P12:** Epic, [Vehicle Debug Commands](https://dev.epicgames.com/documentation/en-us/unreal-engine/vehicle-debug-commands-in-unreal-engine).
