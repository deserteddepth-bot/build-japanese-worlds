# Vehicle damage, repair and upgrade progression

Use this guide for a vehicle that persists through damaged, repaired and upgraded states, such as a fictional restoration example with damaged panels, scoped repairs and optional equipment upgrades. Keep one coherent vehicle identity, component history and mounting architecture across the progression.

The stage examples below are authored design examples. They are not observations of a supplied car, a tested restoration sequence or a demonstrated runtime system. Choose the actual vehicle, target engine, damage method and gameplay requirements before assigning production values.

Read [vehicle-material-research.md](vehicle-material-research.md) for substrates and finish history, [rigging-and-handoff.md](rigging-and-handoff.md) for articulation, [soft-body-game.md](soft-body-game.md) for live deformation, and [condition-runtime.md](condition-runtime.md) for shared state-to-render binding, material ownership and transition/persistence rules.

## Contents

1. Separate the condition axes
2. Keep the same vehicle through change
3. Author a useful progression
4. Build a hanging fender as an assembly
5. Choose authored damage or live response
6. Define repair and upgrade transactions
7. Preserve modular compatibility
8. Preserve geometry, materials and history
9. Exercise actual vehicle states and transitions
10. Evidence gates and primary sources

## 1. Separate the condition axes

A single health or restoration percentage is insufficient to describe a car that has a straight replacement panel, old paint, repaired mounts and an upgraded engine. It may be useful as a UI summary, but derive it from explicit state rather than allowing it to control every property.

| Axis | Example states or records | What can change independently |
|---|---|---|
| Geometry | Intact, dented, creased, bent return, cracked, perforated, absent; authored shape variant or deformation data | A panel can be straightened while retaining old finish and corrosion pits |
| Soil | Dust, mud, grime, localized deposits and current cleaning | Washing reveals the existing finish without restoring lost coating or metal |
| Coating | Original, faded, scratched, delaminated, primer patch, repaint, blend or replaced finish | A newly painted panel can still be poorly aligned or attached |
| Corrosion | Location, affected substrate, coating disturbance, pitting, perforation and relevant history | Removing visible corrosion does not automatically replace missing geometry |
| Attachment | Secured, loose, partly failed, temporarily retained, detached, replaced fasteners; actual mount connectivity | A bent panel can become securely retained before cosmetic work |
| Function | Explicit available/limited/failed gameplay capabilities and the owning systems | A car can remain visually rough after starting, steering, braking and lighting are restored in the game |
| Equipment | Installed part instances, variants, upgrades, compatibility and associated configuration | An upgraded wheel or engine does not automatically clean the cabin or repair the body |

Treat transient wetness, heat appearance and new impact events as additional layers when required. Keep conditions scoped to parts and systems. An axle, fender, lamp, seat and engine do not need matching condition levels.

Record the relevant causal links explicitly. For example, a broken fender mount can permit movement; it does not automatically imply that the engine loses torque. A broken lamp can change both its visible state and a lamp-function flag. A larger brake package can require a compatible wheel without changing the paint.

Planning labels do not exercise these effects. If a planner validates state names or allowed transitions, retain that result as plan validation. Rendering, physics, driving, inventory and persistence require their own observations.

## 2. Keep the same vehicle through change

Use stable vehicle, assembly, slot and part-instance identities. A slot identifies where a component fits; a part instance identifies the particular component occupying it. Replacing the left fender keeps the vehicle and slot identity while introducing a different part instance with its own finish, wear and origin.

Preserve an accepted vehicle baseline containing the coordinate frame, silhouette family, wheelbase/axle datums, greenhouse, major openings, cabin package and recognizable identity marks. Proposed upgrades can change these where intended, but must record the new geometry and dependencies. Do not regenerate an unrelated car at each level of progression.

Choose persistent visual anchors appropriate to the story: an old roof finish, a recognizable dashboard, a particular seat repair, a badge, or a scratch on a part that remains installed. Preserve them until an explicit operation affects their host. A replacement should not inherit the former part's unique dent, rust hole or dirt patch by accident.

Maintain a component history with acquisition/installation, damage, temporary retention, repair, refinishing, removal and replacement events. Keep a removed original as a distinct inventory or salvage item if the game needs it. Decide whether it can be installed again and whether its former condition returns. Store changed component references rather than using mesh names as history.

Separate authored history from new runtime damage. A badly bent starting fender is a baseline condition. If later impacts add deformation, record the additional state relative to a defined baseline so loading or repairing does not apply the initial bend twice.

## 3. Author a useful progression

Build a few legible milestone snapshots, then allow part-specific branches between them. The following is one fictional example; it supplies no real vehicle dimensions, material strengths, handling values or proven repair procedures.

| Example milestone | Visible state | Attachment and function | History retained |
|---|---|---|---|
| Found wreck | Creased front fender hanging from explicitly represented surviving attachment; displaced bumper cover; dirty, mismatched and damaged finish; visible inner structure | Declare whether the opening is static, towable or limping under authored gameplay rules; identify every loose assembly's owner | Establish the original dents, old corrosion, interior wear and identity marks |
| Temporarily stabilized | Fender restrained or damaged panel removed; provisional hardware/tether visible; exposed backside and receiving mounts remain credible | Restrained motion differs from final attachment; required wheel/steering clearance is exercised | Bent shape and old finish remain; emergency work leaves its own visible trace |
| Mechanically serviceable | Selected tires, lamps, cooling/drivetrain or other specified systems repaired; exterior may still look poor | Actual game tests establish the required start/drive/steer/brake/light behaviors | Original body wear persists unless the specific operation altered it |
| Panel repair and replacement | Some straightened/repaired panels, a replacement of a different shade, localized primer or repair boundaries | Mounts and interfaces updated; panel alignment and required opening/suspension motion checked | Surviving original parts retain their histories; the replacement has its own condition |
| Refinished and recommissioned | Selected panels blended or refinished, appropriate repaired seams/backside protection; agreed imperfections or scars retained | Required functions and attached-part behavior checked with the new configuration | Fresh finish covers only the intended scope; hidden original wear can remain |
| Specialized upgrade branch | Compatible wheel/brake, suspension, cooling or powertrain package with appropriate visible interfaces | The changed system, collision, mass and handling configuration are exercised | Upgrade does not erase unrelated dirt, cabin wear or repaired-body identity |

Design readable intermediate states. A barely visible reduction of global grunge is weak progression when the player expects the hanging fender to be repaired. Remove the loose motion when its attachments change; correct shape when panel work occurs; change finish when cleaning or refinishing occurs; change capability when the owning system changes.

Keep branches possible. The player might repair brakes before cosmetics, install a salvaged painted fender instead of restoring the original, or preserve a rough body while improving the drivetrain. Specify prerequisites only where a physical/gameplay dependency exists. Avoid forcing an arbitrary global order because the art was authored as whole-car snapshots.

Use the separate [condition example](../assets/condition-progression.example.json) with [condition-progression-contract.md](condition-progression-contract.md) for executable declaration checks. It scopes only a front-left fender, engine condition and front-left wheel, with five transitions. The coordinated fender/wheel choice demonstrates declared interface compatibility at one corner; it does not specify a complete axle package, actual tire dimensions or improved handling. Expand the real vehicle inventory and observations according to the brief.

Keep intentional repair traces. Possible authored details include a replacement panel with a different shade, new fasteners beside weathered ones, local sanding/primer regions, a changed seam-sealer bead, or an interior patch. Research the selected repair process before depicting its construction. PPG identifies multiple sources of adjacent-panel color mismatch, so compare repair colors under more than one light and viewing angle. [CP1]

## 4. Build a hanging fender as an assembly

Begin with the actual part definition. “Fender” can refer to different panel arrangements, materials and mounting schemes. Resolve the selected car from parts/repair information and visible references. If fictional, explicitly author the mount arrangement rather than presenting a generic pattern as OEM fact.

### Establish the surviving structure

Give the outer skin credible thickness at visible edges, returns, flanges and required backside surfaces. Add receiving structure and interfaces visible through the displaced panel: appropriate upper support, front/rear/lower mounts, wheelhouse or liner, nearby brackets, lamp/bumper interfaces and clearances. Include only features justified by the chosen vehicle or fictional design.

Place attachment frames at the actual surviving connection or authored tether endpoints. A pivot in the middle of the outer panel does not explain why the part hangs. Model the visible condition of failed sites: absent fastener, torn flange, enlarged or torn hole, bent bracket, cracked plastic tab or a detached receiving bracket, as appropriate.

A steel outer skin, aluminum panel and plastic bumper tab require different failure representations. 3M treats cosmetic plastic damage, through-part damage and failed tabs as different repair cases; use that distinction to research what is visible on each side of a damaged plastic part. [CP2]

When the opening exposes the backside, give it its own finish and history. Fresh tears need the selected substrate at the broken edge, while older concealed regions can retain their earlier coating and deposits. Do not mirror the glossy exterior paint and random rust onto every interior face.

### Define the motion model

Record each surviving mount, joint frame, allowed translation/rotation, permitted deflection, contact relationship and transform owner. A single ideal hinge is an authored simplification unless evidence supports that motion. Several damaged attachments can constrain movement differently from one pivot; a flexible panel may need a deforming representation rather than several contradictory rigid joints.

Choose among a prescribed animation, a limited secondary rig, a simulated rigid panel with constraints, or a deformable representation according to required interaction. State what drives motion: vehicle acceleration, an authored animation signal, contact, selected solver forces or another actual input. Do not stack a baked swing and a physics-driven transform on the same part.

Epic's constraint reference exposes linear/angular motion limits, drives and break-related settings. Those controls can express a candidate attachment model; they do not determine a real torn fender's strength, correct pivot or stable tuning. Inspect the available properties and test the chosen frames and settings in the installed engine. [CP3]

For a temporary strap or wire, represent endpoints, visible slack/tension and the chosen motion approximation. If the tether is decorative while another constraint limits movement, record the relationship and verify that it never visibly disconnects. A replacement bracket or retainer must change the attachment state as well as the render mesh.

### Check contacts and failure

Create suitable collision for the chosen panel and receiving parts. Inspect thin-panel behavior, initial overlaps and constraint/contact conflicts before motion. Configure intended contacts deliberately: blanket collision disabling may hide a wheel intersection, while indiscriminate self-collision can cause unstable contact at an attached seam.

Exercise the hanging panel at rest, while steering both ways, through relevant suspension states, over selected bumps, during acceleration/braking and during required direction changes. Check wheel/tire, lamp, bumper, sill, door and body clearances as applicable. Include the closest game camera and underside/backside view. A fender that hangs plausibly in a still can sweep into a tire when the car moves.

If detachment is required, define the event and resulting ownership. The detached panel needs the correct visual transform, collision, material history and mass ownership; it must stop receiving an attached-parent transform and lose only the intended connections. Specify what happens to its tether, connected trim, decals and inventory status. Any secondary breakup or tear needs its own supported representation.

A dynamic panel's mass and attachment parameters can be authored gameplay values, but label them accordingly. Use [mass-properties.md](mass-properties.md) for disjoint ownership and supplied calculations. Do not infer steel strength, fastener failure load or safe road condition from the model.

Accept one hanging-panel prototype in the real target before repeating the method across the vehicle. Retain a quiet-rest segment, required motion segment, optional break event and return/reload behavior. Record solver configuration and initial state with the capture.

## 5. Choose authored damage or live response

Choose the implementation by the observable requirement. More simulation is not automatically a better progression system.

| Representation | Useful purpose | Separate proof needed |
|---|---|---|
| Discrete mesh/part variants | Reliable milestone silhouettes, replaced pieces and workshop repairs | Transition mapping, material continuity, matching collision and visibility |
| Shape keys/morphs or authored deformation | Controlled dents or straightening over compatible topology | Correct target export/playback, normals, acceptable intermediate shapes and collision policy |
| Rigged or animated loose part | Prescribed movement that needs no arbitrary physical response | Movement ownership, attachment continuity and actual playback under required camera/vehicle motion |
| Rigid body with joints | Contact-driven swing, a loose assembly or breakaway component | Actual constraint stability, contacts, detachment, mass transfer and persistence |
| Deformation solver | Required continuous damage response and supported structural behavior | The complete selected-solver evidence in soft-body-game.md |

A hybrid can be appropriate: authored starting damage, constrained loose panels, discrete workshop repairs and separate runtime impacts. Keep those layers explicit. Morphing an intact fender into a damaged fender demonstrates a visual transition; it does not establish physical dent formation. A cached crash demonstrates that playback, not response to another collision.

For Unreal, decide whether the existing vehicle uses conventional skeletal Chaos Vehicles, Chaos Modular Vehicles or another architecture. Epic documents runtime component construction/removal for the modular system and a different composition from conventional vehicles. This is a candidate route for modular equipment; it does not by itself provide permanent sheet-metal crush or the project's repair logic. [CP4]

Define the required relationship between appearance and collision. A cosmetic crease can deliberately retain coarse collision if that meets the brief. A panel occupying a substantially different position or detaching needs the agreed contact representation to follow. Record supported states rather than claiming visual damage automatically changes handling.

## 6. Define repair and upgrade transactions

Each operation needs a concrete before/after record with affected component IDs, required configuration, produced part/shape/material state, attachment changes, function/equipment changes, consumed or returned inventory, and evidence invalidated. Keep these domain records outside a planner's strict schema unless the schema explicitly supports them.

| Operation | Expected scope | Common incorrect side effect |
|---|---|---|
| Wash a body region | Soil/wetness changes according to the selected treatment | Rust pits, paint loss and dents disappear |
| Secure a loose fender | Mount graph and permitted movement change; visible retaining hardware follows | Entire panel becomes new and undamaged |
| Straighten or cosmetically repair a panel | Selected geometry and local finish/repair traces change | Unrelated steering/suspension state resets |
| Replace a panel | New part instance in the same compatible slot; old part removed or inventoried | Old unique rust and decals migrate to the replacement |
| Refinish/blend | Specified coating regions and supported repair appearance change | Cabin, tires and concealed assemblies receive a global “clean” state |
| Replace a lamp assembly | Correct visible housing and function/binding data update | The old invisible lamp still emits light |
| Fit a wheel/brake package | Compatible parts, wheel/contact data and relevant mass/clearance records update | Visible wheel changes while old collision radius or brake configuration remains |
| Upgrade powertrain/cooling | Connected mechanical/service interfaces and gameplay configuration update | Decorative engine changes without the intended function, or old mass is counted again |

Specify whether the operation is instantaneous at a workshop checkpoint, a visible sequence, or interruptible work with intermediate states. If only checkpoints are supported, prevent unsupported halfway states from being saved or make their restoration policy explicit. Use the shared transition and save/load rules in [condition-runtime.md](condition-runtime.md).

Make repair operations target explicit state. Applying “secure fender” twice must not duplicate brackets, constraints, parts, inventory transactions or transform offsets. Reinstalling a previously removed part must restore the chosen current part history, not silently mint a pristine copy.

Some work changes a subsystem without a conspicuous visual cue. Provide an actual gameplay/configuration observation when the requested benefit is functional. Conversely, a cosmetic repair can be accepted through appropriate appearance and attachment checks without claiming an unimplemented performance increase.

## 7. Preserve modular compatibility

Define an interface contract for each swappable slot: vehicle/variant compatibility, frame and units, receiving attachment IDs, required hardware, mating geometry, motion envelope, collision role, materials, service connections, functional owner, mass ownership and affected tests.

Select upgrade dependencies from the actual proposed configuration. For wheels and brakes, inspect hub/interface alignment, offset, tire envelope, brake clearance, steering/suspension motion and actual wheel/contact settings. For suspension, inspect travel, ride pose, shafts, hoses, links and body clearance. For a powertrain change, inspect mounts, transmission/driven-axle path, cooling, intake/exhaust, energy/electrical routing, control ownership and service access as required.

Do not represent compatibility by a filename or visual resemblance alone. An upgrade part that fits at rest can conflict at steering lock or suspension compression. Update the relevant source and engine definitions together; use stable IDs to preserve accepted unrelated overrides.

Reconcile total mass, centers and inertia where the project requires them. Replace the old assembly's contribution rather than adding a new aggregate on top of already-counted internals. Exercise the resulting target configuration. The mass helper checks supplied arithmetic; it does not validate handling or write engine settings.

Share accepted assemblies and materials across compatible variants without merging their state histories. A common wheel asset can be used by several part instances with different wear. Keep per-instance finish and damage separate from changes that intentionally apply to every instance.

## 8. Preserve geometry, materials and history

Keep an editable canonical vehicle, shared compatible assemblies and scoped condition variants. Avoid duplicating the entire vehicle for every milestone when that creates divergent wheel centers, cabin dimensions, rig names and source materials. Full snapshots can still be retained as versioned evidence or deliberate art baselines.

For topology-compatible variants, preserve vertex correspondence, material regions and UV identity. Keep the exact rest-state basis for stored damage. When replacing topology, supply a deliberate new binding and transfer only the historical features that are meant to survive. A new replacement part usually starts from its own mapping, not the original damaged part's vertex indices.

Keep stable masks for old corrosion, original paint wear, repair zones, dirt and transient wetness. Shape edits, import order and unrelated upgrades must not reseed the vehicle's history. Map decals and wear to the correct part, including after it becomes detached. Follow [vehicle-material-research.md](vehicle-material-research.md) for scale, normal/tangent conventions and reprojection checks.

Inspect intermediate transitions. A morph that closes a torn hole while floating paint decals remain can be visibly wrong even when both endpoints look good. A material blend cannot remove a silhouette dent. A mesh swap can reveal mismatched normals, different panel gaps or a momentary double-rendered part. Use intentional cut/checkpoint transitions where continuous repair animation is outside scope.

Keep exposed structures consistent with the state. Removing a fender can reveal the liner, inner panel, mounting brackets and nearby systems. Removing a bumper cover can reveal a different receiving assembly. Model and texture what the actual gameplay reveals rather than hiding gaps with darkness or two-sided shading.

## 9. Exercise actual vehicle states and transitions

Define coverage around risky parts and transitions, not merely the first and final milestone. The minimum useful evidence set for a vehicle with a hanging fender and optional upgrades includes:

| Test | Required observation |
|---|---|
| Initial damaged state | Correct silhouette, mounting history, backside/receiving structure and assigned functional state |
| Quiet rest and motion | No unsupported drift or spontaneous constraint motion; hanging panel follows the intended vehicle/physics inputs |
| Combined vehicle motion | Required steering, suspension, spin and loose-panel motion coexist without the prohibited intersections |
| Temporary stabilization | Correct visible retainer, changed permitted movement and preserved damage/finish |
| Panel repair/replacement | Correct part identity, geometry, attachments, material history and inventory consequence |
| Upgrade branch | Compatible installed parts, changed configuration and actual functional behavior; unrelated history preserved |
| Detachment, if required | Render, collision, mass, joint, decal and inventory ownership remain consistent |
| Return/reinstall/reset | Correct baseline and part histories return; no duplicate constraints, parts or mass |
| Save/reload | Installed and detached parts, repair events, masks and relevant driving configuration reproduce the saved state |
| Reimport/reopen | Stable IDs, accepted target settings, part assignments and saved progression remain correctly bound |

For branch coverage, test both orders of operations that touch shared dependencies: replacement then repaint versus repaint then replacement; wheel package then suspension adjustment versus the opposite allowed order; detached part retrieval then installation. Assert intended differences in history rather than demanding identical visual results where the events differ.

Use a deliberately narrow pairwise set for independent options when it reduces cost, but exercise every dependent combination the game permits. A tested pair does not establish all combinations. Record unsupported combinations so the runtime does not accidentally present them as valid.

Saving a vehicle requires explicit project data. Epic's SaveGame system stores the information placed in the game's custom save object; it is not an automatic serializer of every damaged mesh, constraint and part history. [CP5] Save stable component/part IDs, configuration versions and the supported condition representation. If a solver cannot restore arbitrary dynamic deformation, implement a truthful checkpoint or reconstruction policy and test that policy.

Load at least one pre-repair save, one intermediate branch save and one post-upgrade save after restarting the target process. Include a loose or detached panel when that state is supported. Verify the mount graph, current part identities, collision/contact state, visual mapping and driving configuration after reconstruction. Define how velocities and active simulation settle or resume; observe the result instead of assuming a visually matching first frame is sufficient.

Reimport a scoped source edit into a candidate target project, then load a relevant existing save. Confirm that stable identities still map to the intended assets and that material parameters, constraints, wheel settings and new defaults follow their ownership rules. When an incompatible source change requires migration, create and test an explicit mapping rather than reusing obsolete vertex or bone indices.

Measure performance in the actual target views and supported counts. Include the initial wreck, repaired car, relevant upgrade combination, detached pieces, translucent glazing and visible interior/engine regions. Record target platform/settings, active bodies/constraints, render/material/texture cost and observed frame behavior. A faster intact vehicle does not establish cost when many loose components remain active.

## 10. Evidence gates and primary sources

Use the existing V0–V8 gates with task-specific acceptance records. V0 resolves the progression scope and target implementation; V2 resolves mounting/interface and deformation architecture; V4 checks complete exposed assemblies; V5 checks material histories; V6 checks required motion/binding; V7 checks actual transitions, driving and runtime costs; V8 checks reopened sources and saved progression.

Useful additional criteria include “the temporarily retained left fender preserves its crease while its permitted motion changes,” “replacing that fender preserves the roof's accepted marks,” and “loading the recorded upgraded configuration restores the correct parts and wheel settings.” Choose concrete states, views, tolerances and input revisions before review.

The Blender observer can inspect supported declared geometry and anchors. The motion helper checks supplied sampled relationships. The mass helper aggregates supplied properties. The evidence gate checks supported record identity/freshness. None of them supplies a repair system, certifies a mount's strength, solves contact, authenticates an engine capture or demonstrates a complete car. Retain actual target observations for required runtime claims.

Sources checked 2026-11-28. The milestone sequence, component-history model, transaction design and test coverage above are authored workflow recommendations.

- **CP1:** PPG, [Poor color match](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/poor-color-match).
- **CP2:** 3M, [Bumper and plastic repair](https://www.3m.com/3M/en_US/collision-repair-us/applications/bumper-and-plastic-repair/).
- **CP3:** Epic, [Physics Constraint Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-constraint-reference-in-unreal-engine).
- **CP4:** Epic, [Chaos Modular Vehicles Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-modular-vehicles-overview).
- **CP5:** Epic, [Saving and Loading Your Game](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine).
