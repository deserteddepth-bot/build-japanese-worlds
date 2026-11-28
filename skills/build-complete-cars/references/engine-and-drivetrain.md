# Complete engine, drivetrain, and simulation interfaces

Use this guide with [mechanical-systems.md](mechanical-systems.md). A complete engine model needs a coherent inventory and connected systems. Its surface appearance, internal mechanical motion, gameplay drivetrain behavior and crash/deformation representation are separate deliverables with separate evidence.

## Contents

1. Identify the actual engine and installed variant
2. Inventory the mechanical core and surrounding systems
3. Establish primary datums and assembly interfaces
4. Prove internal motion at the requested level
5. Connect engine, transmission and driven wheels
6. Prepare the powertrain for game deformation
7. Validate the complete assembly
8. Primary sources

## 1. Identify the actual engine and installed variant

Record the engine code, generation, aspiration, cylinder count/arrangement, displacement where known, valvetrain family, injection/ignition type, installation orientation, accessory package, transmission and applicable market/year. Engine-family resemblance does not establish a particular manifold, sump, turbo position, belt route, cover, mount or sensor arrangement.

Prefer matching OEM exploded/section diagrams, service images, technical releases, measured parts and photographed installed assemblies. Cross-check a loose engine photograph against the installed vehicle: stand brackets, missing accessories, racing changes and removed shielding can be misleading. Distinguish external casting shape from the internal mechanism it encloses. Do not scale internal bores directly from an exploded drawing.

When the user requests a complete engine, inventory both the mechanical core and applicable external systems. Explicitly record the representation of block/head internals, rotating and valve mechanisms, oiling, cooling, intake/exhaust, fuel/ignition/electrical, accessories and mounts. Do not silently redefine “complete” as a decorative block and top cover. An inaccessible system may be a documented connected envelope if the agreed asset scope permits that; an exposed cutaway or disassembly needs actual internal geometry.

The model can be complete at a declared game-asset fidelity while some dimensions remain authored assumptions. Label them accordingly. If internal timing, exact casting thickness or proprietary routing is not known, preserve an editable plausible representation and withhold claims of exact reconstruction or working engineering.

## 2. Inventory the mechanical core and surrounding systems

Resolve applicable families in this table. A non-applicable item needs a reason based on the selected engine, not a generic default. A battery-electric drive unit does not acquire combustion components, and an air-cooled or other unusual engine needs its own appropriate systems.

| System | Elements to establish at required fidelity | Connection or packaging evidence |
|---|---|---|
| Block / crankcase | Cylinder/bore arrangement, main-bearing supports, deck, crankcase, sump interface and major ports | Shared bore/crank datums, installed tilt/orientation, mounting faces |
| Rotating / reciprocating core | Crankshaft, counterweights, rods, pistons, pins, relevant bearings, flywheel/flexplate and damper | Journal axes, piston paths, rod lengths and target mechanism phase |
| Head / valve mechanism | Combustion-side arrangement, valves, seats/guides, springs, cam(s), followers/rockers or applicable alternative | Port/valve relationships, timing drive, covers and oil supply |
| Timing / accessory drive | Chain/belt/gears as applicable, sprockets/pulleys, guides/tensioners, covers and accessories | Actual drive planes and routes; separate timing and accessory systems |
| Lubrication | Applicable pump/pickup, sump/tank, filter, galleries or connected representations, cooler and return paths | Flow graph with real endpoints and service-access features |
| Cooling | Applicable jackets, pump, thermostat/valves, radiator/heat exchangers, fan/shroud, reservoir and hoses | Source-specific circuits and installed airflow/space relationships |
| Induction / charging | Intake entry/filter, throttle or applicable control, manifold, turbo/supercharger, intercooler and charge pipes if present | Continuous appropriate air path and attachment/support |
| Exhaust / aftertreatment | Ports/manifold, turbine if present, downstream pipes, shields, applicable catalysts/filters/silencers and outlets | Continuous hot-side route with plausible mounts and declared clearance |
| Fuel / ignition | Actual fuel delivery/injection arrangement, rails/lines, coils/plugs or applicable diesel/other system | Correct count, hosts and interfaces for the chosen architecture |
| Electrical / controls | Starter or alternative starting arrangement, charging/generation system, major harnesses, sensors, control units and grounds where visible | Named hosts/endpoints, routing and sensible access |
| Mounts / installed services | Engine/transmission brackets, isolators or solid mounts as applicable, subframe/body interfaces, fluid caps/dipstick where fitted | Mount frames, support relationships and closed-hood package |

Use source-specific counterexamples. Toyota's 2018 Dynamic Force documentation includes a motor-driven water pump, a variable-capacity oil pump and a particular valve/injection architecture. A generic belt-driven pump assumption would misrepresent that source. [E1] Honda's 2023 Civic Type R press kit documents a specific turbocharger/charge-air path, intercooler, radiator and fan arrangement. These are useful dependency examples, not interchangeable components for another engine. [E2]

For an EV drive unit, establish rotor/stator/housing at the requested internal fidelity, bearings, reduction/final drive, inverter interface, shafts, mounts and actual coolant/electrical paths. For hybrids, add the correct engine/motor/generator coupling and battery connections. Use the architecture sources in mechanical-systems.md before inventing a transmission.

## 3. Establish primary datums and assembly interfaces

Create persistent anchors for crank or rotor axis, block deck, cylinder axes, bellhousing/transmission interface, output shaft axes, mounting planes, accessory planes and relevant service endpoints. Choose source-supported dimensions first. Keep derived dimensions tied to their inputs; widening the block should not independently move every connector by unrelated guesses.

Build mating faces and receiving parts as a connected assembly. Align the engine-to-transmission interface and resolve the starter/flywheel or applicable alternative. Retain room for the selected sump, crossmember, steering gear, suspension and exhaust. A physically disconnected gearbox hidden behind a cover is still a failed assembly.

Model visible manufactured features at appropriate scale: flange thickness/returns, casting divisions, ribs, bosses, service covers, fasteners, gaskets and hose clamps. Detail density follows the part's actual construction and the requested views. A dense field of generic bolts cannot substitute for missing mounting logic.

Keep exact dimensional claims separate from visual assumptions. Real bolt grades, tightening torques, material strengths, electrical insulation ratings and pressure/temperature limits require specific engineering documentation and are not established by this model.

## 4. Prove internal motion at the requested level

Select the mechanism family before choosing a solver. A conventional inline slider-crank, a boxer arrangement, a cross-plane V engine, a rotary engine and an electric motor require different representations. Do not impose one crank and piston script on every engine.

For an authored conventional slider-crank demonstration, use explicit crank radius, rod length, cylinder axis/offset and phase, then verify joint closure over a full intended cycle. A four-stroke valvetrain requires the appropriate relationship between crank and cam timing, but actual valve events and variable timing must come from the selected engine or be explicitly authored. A mechanically plausible loop is not evidence of the target engine's exact firing order or timing.

Check relevant internal contacts and clearances in revealing views: crankcase/counterweight, rod/block, piston/head and valve/piston where the modeled mechanism exposes them. Record the sampled range, assumptions and method. Do not describe a few static poses as continuous collision proof. Avoid deforming rigid pistons, rods or gears merely to make an inconsistent animation close.

For gameplay, distinguish visual rotation from the simulation's torque/RPM/gear logic. The engine may need a stable rigid visual assembly while internal animation is simplified, hidden or updated separately. Record whether powertrain values are sourced, inferred, gameplay-tuned or placeholders. An attractive spinning crank does not implement engine torque, drivetrain losses, traction or clutch behavior.

## 5. Connect engine, transmission and driven wheels

Record the mechanical power path and any electrical path required by the actual architecture. Resolve clutch/torque-converter or hybrid coupling representation, gearbox/transaxle, final-drive/differential arrangement, shafts and driven hubs. Preserve independent driven-axle modules where present instead of fabricating a universal interaxle shaft.

Keep installation geometry distinct from internal ratios and simulation settings. A ratio table can inform animation or gameplay only when its direction, units and application are explicit. Wheel spin, driveshaft speed, differential behavior and reverse direction require their own tested mapping. Do not animate all shafts at engine speed.

Check shaft endpoints and allowable articulation across the required suspension poses. Only use supplied, source-supported or explicitly authored plunge/angle ranges. The bundled motion checker can test declared hardpoint distances and telescoping intervals over sampled poses; it does not solve universal joints, CV joints, gear teeth, a differential or tire dynamics.

## 6. Prepare the powertrain for game deformation

Choose the destination physics system before building its physical representation. Preserve a separate visual mesh, collision/proxy representation, attachment/mount representation and any node/beam, tetrahedral, skeletal or other solver data. A detailed Blender mesh is not by itself a complete soft-body game vehicle.

Treat the engine block, gearbox case, differential and other heavy assemblies as substantially rigid at the intended gameplay scale unless a specifically supported fracture/deformation feature is required. Their motion can come from mounts, detachment or solver-specific rigid clusters. Deformable panels, structural rails and the body-in-white need a different representation. In a node-beam solver even a visually rigid assembly may be represented by an appropriately constrained node structure; do not assume a rigid-body plugin and a node-beam vehicle share the same asset contract.

Specify every mount with a local frame on each connected assembly, the intended connection behavior, provenance of parameters, and whether breakage/detachment is supported. Include the receiving subframe or body region. Inspect the whole connected path to suspension/frame structure. A convincing graph is still a design hypothesis until exercised in the chosen solver.

BeamNG's documentation explains why freely pivoting node/beam structures need appropriate bracing, and its basic-car tutorial provides a concrete engine/transmission mounting example. [E3, E4] Do not transfer its example spring/damping/break values into another vehicle or engine. Stability, deformation and breakage are properties of the complete target setup, timestep, mass distribution and solver, not attractive-looking beams.

Maintain a mass ledger with per-part/group mass, inclusion basis, fluids/fuel/occupant state, center-of-mass frame and any inertia data. Separate measured values, OEM figures, derived estimates and gameplay tuning. Check that nested parts are not counted twice and that a stated vehicle mass is not compared with an incompatible dry/curb/payload condition.

Mass, center of mass, inertia and principal axes are distinct rigid-body properties in the documented PhysX model. [E5] Collider-volume/default-density estimates must be identified as estimates; they do not recover the actual distribution of an engine, battery or thin-walled vehicle. A single overall vehicle mass cannot establish its component masses or inertia tensor. Retain solver-unit conversions explicitly, including the squared-length units in inertia.

Before whole-car impact tests, verify stable rest, gravity support, mounts and simple motion in the target solver. Then test the required driving/articulation and controlled contact/impact cases with recorded settings. Inspect visual-to-physics attachment, penetrations, excessive oscillation, detached parts and reproducibility. Do not advertise a completed soft-body integration without those target-engine observations.

## 7. Validate the complete assembly

Retain an inventory with applicability and representation for every selected engine/drivetrain system. Review an installed engine-bay view, underside view, appropriate exploded/section view, closed-body package and required animation. A view hiding the gearbox or rear of the engine cannot certify those areas.

Require connected mounting interfaces, coherent power/service paths, faithful visible reference features, plausible material/scale, compatible closure space, and declared motion checks. Block exact-reconstruction claims when important dimensions or topology remain assumed. Block functional simulation claims when the destination behavior remains untested.

A scoped helper pass should name the check it actually performed. Use pass/fail/unverified separately for inventory completeness, numerical constraints, observed geometry, image comparison, animation and target-physics behavior. Correct the earliest failed dependency before adding more detail.

## 8. Primary sources

Checked 2026-11-28. Source illustrations, repair procedures and implementation code are not bundled.

| ID | Primary source | Scope used here |
|---|---|---|
| E1 | [Toyota, 2.0-liter Dynamic Force engine](https://global.toyota/en/mobility/tnga/powertrain2018/engine/) | Specific cooling, lubrication, valve and fuel-system choices |
| E2 | [Honda, 2023 Civic Type R press kit](https://hondanews.com/en-US/honda-automobiles/releases/release-907c81858bdfe231c1cc3d0f70179fdc-2023-honda-civic-type-r-press-kit) | Specific turbo/charge-air, cooling and installed powertrain description |
| E3 | [BeamNG, Introduction to JBeam](https://documentation.beamng.com/modding/vehicle/intro_jbeam/) | Solver-specific node/beam structure and bracing behavior |
| E4 | [BeamNG, basic car tutorial](https://documentation.beamng.com/modding/vehicle/tutorials/basic_car_tutorial/) | Concrete engine/transmission mounting example, not universal parameter values |
| E5 | [NVIDIA, PhysX rigid bodies and mass properties](https://nvidia-omniverse.github.io/PhysX/ovphysx/latest/simulation_setup/rigid_bodies.html) | Mass, COM, inertia/principal axes, and implicit density/collider-derived properties |
