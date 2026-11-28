---
name: build-complete-cars
description: Build, refine and verify complete car assets in Blender from photographs, dimensions, diagrams or existing scenes. Use for reference reconstruction, body surfaces, wheels and tires, full engine and drivetrain models, suspension, steering, brakes, interiors, opening panels, researched materials, wrecks, repair and upgrade progression, articulation, collision, mass properties and soft-body game preparation. Includes mechanical and material research, condition-transition planning, actual Blender observations, conditional camera fitting, sampled linkage checks and evidence gates. Supports explicit fictional completion and optional Unreal or node-beam handoff; does not certify engineering or supply an automatic crash solver.
---

# Complete Car Modeling

Build a coherent vehicle with its required internal systems and movement relationships. Treat references, dimensions, assemblies, surface quality and target-runtime behavior as separate evidence sources. Use the tools for their documented numerical or observation scopes. A successful script, attractive still or complete checklist cannot establish the whole asset's correctness.

This package provides operating instructions, source-backed reasoning, bounded helpers and synthetic examples. It contains no finished car kit, OEM CAD library, captured material library, automatic full-car generator or verified end-to-end soft-body integration. Construct actual project geometry and inspect actual output. Keep unknown information editable rather than claiming it was recovered from a photograph.

## Read the relevant guides

| Current decision | Read |
|---|---|
| Diagnose a failed modeling attempt | [Research and failure modes](references/research-and-failure-modes.md) |
| Resolve vehicle identity, references and camera ambiguity | [Reference reconstruction](references/reference-reconstruction.md) |
| Fit a seeded camera to known 3D/2D correspondences | [Conditional camera fitting](references/camera-fitting.md), then `scripts/camera_fit.py` |
| Choose architecture, package components and connect mechanisms | [Mechanical systems](references/mechanical-systems.md) |
| Build the full engine and installed powertrain | [Engine and drivetrain](references/engine-and-drivetrain.md) |
| Refine silhouette, curvature, topology and panels | [Body surfaces](references/body-surfaces.md) |
| Build cabin, controls, seats and opening closures | [Cabin and closures](references/cabin-and-closures.md) |
| Observe actual declared Blender components and hardpoints | [Blender audit](references/blender-audit.md), then `scripts/blender_vehicle_audit.py` |
| Check link lengths, sliding distances and fixed anchors across poses | [Motion constraints](references/motion-constraints.md), then `scripts/vehicle_motion_check.py` |
| Account for disjoint mass, centers and supplied inertias | [Mass properties](references/mass-properties.md), then `scripts/vehicle_mass_properties.py` |
| Match paint, rubber, metal, glass, upholstery and lighting | [Materials and look development](references/materials-and-lookdev.md) |
| Research a part's substrate, coating, wear and texture acquisition | [Vehicle material research](references/vehicle-material-research.md) |
| Build a wreck, repair history, restoration stages or equipment upgrades | [Vehicle condition progression](references/vehicle-condition-progression.md) |
| Validate declared condition transitions and branch compatibility | [Condition progression contract](references/condition-progression-contract.md), then `scripts/condition_progression.py` |
| Bind persistent condition to actual meshes, materials and runtime state | [Condition runtime](references/condition-runtime.md) |
| Prepare articulation, game assets and Unreal handoff | [Rigging and handoff](references/rigging-and-handoff.md) |
| Prepare deformation, structural representation and damage | [Soft-body game setup](references/soft-body-game.md) |
| Check a stage's evidence completeness and freshness | [Quality gates](references/quality-gates.md), then `scripts/vehicle_evidence_gate.py` |
| Coordinate agents, preserve work and manage scoped edits | [Agent operations](references/agent-operations.md) |

All guides are local to this package. Primary technical sources are linked beside applicable claims. Read the matching documentation and vehicle source before relying on version-specific behavior or configuration.

## 1. Establish vehicle identity and completeness

Resolve whether this is an exact reconstruction, a coherent fictional car, a modification or a narrow repair. Identify manufacturer/model/generation, year, body style, market, trim, steering side, powertrain, suspension and wheel/tire package where relevant. Preserve conflicting or unknown fields explicitly. Do useful research and editable work before requesting missing information that materially changes the result.

For a complete-car request, inventory body/apertures, glazing/lamps/trim, closures and receiving structure, wheels/tires/brakes, steering/suspension, engine or drive units, transmission/driven-axle paths, cabin/controls/seats, structural floor/frame/subframes, thermal/energy/electrical services and underside systems. Give each applicable system a representation and acceptance criterion. An invisible part can remain essential for damage, attachment, mass or later inspection.

Default a requested full engine to an explicit mechanical-core and installed-systems inventory. Include relevant rotating/reciprocating and valve/timing mechanisms, lubrication, cooling, induction/exhaust, fuel/ignition/electrical, accessories and mounts. Resolve representation against opening, cutaway, disassembly and damage requirements. Do not silently substitute a generic block beneath a cover. Mark legitimate inapplicable systems from the actual powertrain architecture.

Choose the deliverable profile: `visual_complete`, `articulated`, `game_rigid` or `game_soft_body`. Use `game_soft_body` when vehicle deformation is requested. Record the actual engine/solver/version/platform, target views, motion, damage behavior and performance requirements. If the solver is unresolved, prepare a source-backed decision and keep solver-specific readiness open. Do not let a default plugin choose the physical meaning of the asset.

Use [vehicle-contract.example.json](assets/vehicle-contract.example.json) as an illustrative project structure, replacing synthetic declarations. The gate template is separate and must bind actual project files and evidence. Neither template is measured vehicle data.

For wrecks, restoration or upgrades, establish the required states and branches before detailing. Record which parts remain, are repaired, are replaced or leave the installed assembly. Use the separate [condition example](assets/condition-progression.example.json) for declared transition planning; it supplies authored labels, not measured condition or working assets. Preserve the current project's accepted appearance and mechanical state as the baseline.

## 2. Observe and preserve the real project

Inspect Blender access, version, file, scene, view layer, frame/pose, units, renderer, material dependencies and accessible unsaved state. Inspect destination access separately. A background process sees a saved file, not necessarily a live user's unsaved scene.

Keep accepted geometry, stable IDs and the authoritative coordinate frame. For a new asset, define a metric right-handed vehicle frame with +X forward, +Y left and +Z up, from a seated forward-facing occupant. Record origin, ground datum and scaling basis. Adapt an existing valid frame explicitly instead of silently rotating the project. Convert engine units/handedness at the boundary and verify with asymmetric geometry.

Use the Blender audit when its declared coverage fits. Read its contract before execution. It observes current-pose anchors and evaluated supported meshes; it does not advance animation, solve mechanisms, observe every dependency or certify collision. Preserve execution status, exact input identity and limitations.

For substantial changes, save a scoped candidate and retain the accepted source. Never clear an existing scene or apply all modifiers as an unexamined shortcut. A failed operation can leave partial changes; inspect before retrying. Follow agent-operations.md.

## 3. Resolve references and the metric package

Create a source ledger linking each consequential claim to an image region, matching specification, diagram, measurement or authored decision. Distinguish observed, documented, derived and assumed values. Treat a schematic as connectivity evidence unless its scale is established. Keep year/trim/market/modification identity consistent across exterior, engine and cabin sources.

Establish credible anchors for wheelbase, front/rear track, wheel/tire dimensions, body dimensions and principal hardpoints. Separate nominal tire dimensions, rim size, hub location, wheel offset and body width. Reserve cabin, engine/transmission, energy-storage, wheel-motion and closure envelopes before surface detail.

Compare camera and coarse-shape hypotheses. Account for intrinsics, distortion, cropping and viewpoint. Do not convert pixel ratios across different depths directly into meters. Use independent reference views and preserve the uncertainty of unseen geometry. Research may support a coherent completion without uniquely establishing its exact hidden shape.

Use the camera fitter only with its required known pinhole intrinsics, supplied noncoplanar correspondences, held-out points and plausible seed. It does not calibrate unknown photographs or detect landmarks. Otherwise use a separately verified alignment/calibration method and record assumptions. Preserve the comparison camera and crop once accepted; changes create a new baseline.

## 4. Build assembly and dependency graphs

Give components stable identities, hosts, local frames, mating interfaces, movement rules, material owners, mass owners and source provenance. Store connection type separately from Blender parenting. Distinguish render surfaces, control cages, collision resources, visual rigs, physical structures and their bindings.

Resolve actual power and service paths. Connect engine/drive units, transmission/final drive and driven hubs according to the chosen architecture. Link thermal, intake/exhaust, energy/fuel and electrical systems to intended endpoints. Preserve intentional asymmetry. FWD, mechanical AWD, electric AWD, hybrid, mid-engine and steer-by-wire layouts cannot come from one universal mirrored template.

For deformation, establish receiving structural regions and mounts early: floor, sills/rails, bulkheads, pillars, subframes, suspension pickups and powertrain supports. Keep visual structural plausibility separate from engineering validation. Retain necessary mass and physical roles for hidden simplified parts.

Record downstream dependencies. Moving wheel centers can affect body surfaces, suspension, shafts, floor, cabin, physics and reference alignment. A local material adjustment should not rebuild or reseed those assemblies.

## 5. Prove construction before repetition

Build and inspect appropriate specimens before expanding an unproven car: a body region crossing a significant curvature/panel boundary, a mounted wheel/brake/suspension corner, and an engine/cabin/closure interface exposing difficult packaging. Reuse accepted specimens for narrow edits instead of restarting the vehicle.

Prioritize primary/secondary body surfaces, silhouette, glass openings and wheel stance. Use controlled long highlights and changing oblique views to reveal waviness, pinching and broken transitions. Do not accept smooth shading as proof of smooth geometry or claim CAD continuity from an attractive render. Match topology to the surface, deformation and delivery method.

Give doors, hood and hatch required inner surfaces, returns, seals, hinges/paths and receivers. Inspect the closed surface and open state. Build cabin floor/firewall, seat mounts, controls and intended eye/camera space before fine stitching. Use declared occupant inspection proxies without claiming ergonomic or crash-safety validation.

Build the engine and drivetrain around their datums and interfaces. Check mating faces, shafts, accessory planes, mounts and applicable routing. When internal mechanisms move, use the correct mechanism family and verify closure over the required cycle. Do not deform rigid rods or pistons to conceal inconsistent geometry.

## 6. Verify articulation and physical preparation

Give each transform one authority. Separate wheel spin from carrier steering/suspension; retain correct caliper, shaft, spring/damper, hose and wiring behavior. Check front/rear mechanisms independently before copying shared parts. Confirm directions and handedness after mirroring and export.

Define the pose domain: neutral, steering both ways, bump/rebound and combined states, relevant closure positions and exposed internal mechanisms. Observe actual anchors after each pose is established. Use the motion checker for declared link lengths, sliding ranges and fixed frame-relative anchors. It checks supplied samples; it does not solve linkage pose, collision or continuous sweep clearance.

Inspect tire/body/strut, rim/caliper, arms/subframe, shaft/boot, hose and closure contacts in relevant states. Add observations around close approaches or use a verified continuous method when required. Missing or unsupported geometry remains unverified. Correct the cause instead of shrinking unrelated parts to hide clipping.

For soft-body delivery, follow soft-body-game.md. Specify structure, joints, rest state, material response, supported plasticity/breakage, render binding, collision and detachment. Treat heavy engine/gearbox assemblies according to intended substantially rigid behavior and mount motion; distinguish them from deformable panels and frame regions. A vehicle controller or dense Blender mesh does not supply that system automatically.

Maintain disjoint mass ownership and source conditions. Use the mass helper only for supplied values, centers and optional principal inertias. Unknown inertia remains incomplete. Compare actual target-solver mass properties, mount behavior and damage response; the arithmetic report does not configure or validate the solver.

## 7. Match materials and condition

Follow materials-and-lookdev.md. Establish physical feature scale, source maps, channel interpretation, normal convention, mapping anchors and renderer-specific material families. Keep paint layers, metal, plastic, rubber, glass, upholstery and use history distinct. Preserve exact reference marks and restrict randomization to permitted variants.

Before choosing a texture, follow vehicle-material-research.md: establish substrate, manufactured finish, coating layers, exposure and failure mechanism from relevant sources. Separate observed identity from inferred hidden layers. Approve a representative surface specimen with actual maps, metric coverage, channel diagnostics and neutral/intended lighting before repeating it across the car.

For progression, follow vehicle-condition-progression.md and condition-runtime.md. Track geometry, soil, coating, corrosion, attachment, function and equipment independently, with stable component/part IDs and retained events. Cleaning, repainting, straightening, remounting, servicing and replacement have different scopes. A dangling fender requires exposed inner/receiving geometry and a declared attachment/motion representation. Cosmetic restoration cannot establish a repaired engine or soft-body structure.

Use the condition planner when its declared-state contract fits. It checks operation scopes, allowed labels, exact parent snapshots and declared variant interfaces; it does not observe a scene, prove the labels physically correct, apply repairs or implement gameplay. Keep richer spatial masks, actual repair evidence and runtime damage outside its bounded schema, linked by project identity. Refresh the affected visual, mechanical, mass, attachment and runtime checks after an actual transition.

Separate geometry, normals, material, reflection environment, light and exposure when diagnosing a mismatch. Inspect neutral/intended lighting, cockpit and through-glass views, and motion. Check exposed inner surfaces and binding/UV/normal behavior after deformation. Texture resolution cannot fix a wrong profile or empty engine bay.

Prove representative materials in the destination renderer before transferring the whole car. Record bake/rebuild decisions and source-to-engine ownership. Preserve accepted destination overrides during reimport and test the actual result.

## 8. Apply explicit gates and independent review

Use quality-gates.md. V0 establishes baseline and required solver decision; V1 identity/alignment; V2 package and applicable deformation design; V3 primary surfaces; V4 complete assemblies/powertrain; V5 appearance; V6 articulation/binding; V7 target behavior/performance; V8 reopened persistence/handoff. Add task-specific criteria.

Choose measurable tolerances and visual rubrics before comparing candidates. Derive them from the task, source uncertainty or implementation contract rather than inventing a universal realism threshold. Retain original references beside renders and diagnostic crops. Identify the largest visible/functional discrepancies and correct upstream causes.

The evidence gate checks supported records, exact declared revisions, file/artifact hashes and numeric artifact criteria. `records_complete` means those records are complete and current within that scope. It does not authenticate producers or judge photographic, mechanical or runtime truth. Inspect underlying evidence before accepting a stage.

Keep execution, individual criteria and stage readiness separate. Unknown, stale, missing or unavailable required observations cannot pass. Synthetic fixtures cannot count as real engine runs. If runtime access is absent, deliver useful verified sources while leaving required engine/damage gates unresolved.

## 9. Coordinate and deliver reusable work

Use up to four roles when useful: lead/integrator, body/cabin builder, mechanical/deformation builder, and appearance/independent reviewer. Give each a base revision, allowed resources, stable interfaces and expected evidence. Parallelize research/isolated candidates; serialize canonical writes. Revalidate stale proposals before integration.

Preserve accepted sources, parameters, material dependencies, component/anchor registry, attachment/mass ledgers, required poses/exports, actual comparisons and target-runtime records. Reopen saved outputs and verify protected state and dependencies. Package from a second location when transfer is required.

Report what was built, measured, judged from images, exercised in a real target and left assumed. Do not claim a complete working or physically accurate car beyond observed scope. Communicate in the user's language and keep corrective actions concrete.
