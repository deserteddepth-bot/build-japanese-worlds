# Vehicle architecture, packaging, and connected mechanisms

Use this guide before detailed engine, suspension, cabin, or underside modeling. It describes a visual-asset workflow. A coherent mesh and plausible motion do not establish a roadworthy design, engineering strength, crashworthiness, or real component fit. The procedures are production recommendations; the sources at the end establish specific mechanical examples and documented relationships. No example is a universal vehicle template.

## Contents

1. Freeze the vehicle identity and representation target
2. Build a source-backed package before individual parts
3. Choose the actual powertrain architecture
4. Give every mechanism an assembly graph
5. Prove a wheel corner before copying it
6. Test static and moving package envelopes
7. Build engine-bay and underside systems
8. Preserve deliberate asymmetry
9. Apply mechanical gates
10. Primary sources and applicability

## 1. Freeze the vehicle identity and representation target

Record manufacturer, model, chassis generation, model year or production range, market, body style, trim, steering side, engine or motor configuration, transmission, driven axles, suspension package, wheel/tire package, and relevant modifications. A model name alone is insufficient. Keep an unidentified field explicitly unresolved until a source or a deliberate fictional choice resolves it.

Separate reconstruction from a fictional vehicle inspired by a reference family. For reconstruction, reject conflicts between trim/year/market sources. For a fictional vehicle, select one coherent engineering family and record adaptations. An exterior photograph may establish the visible shell while leaving the drivetrain and cabin package underdetermined. Research can narrow those choices; it cannot make an unseen measured dimension become known by assertion.

Define what “complete” means for this asset. Distinguish a closed exterior with a viewable cabin, an inspectable car with opening closures, visible mechanical articulation, and a cutaway showing internal mechanisms. If the user requests the whole car, inventory every relevant subsystem. Give each one a declared representation: detailed mesh, simplified but connected mesh, recorded envelope, or specifically excluded by the deliverable. Do not silently omit an engine bay because the current camera hides it. Do not model piston rings for a closed game asset unless their visibility, animation, or later inspection requires them.

Record each source with its exact URL or supplied filename, publication/version information when available, access date, applicable vehicle identity, and the fact or image region it supports. Prefer a matching OEM dimension sheet, service/parts diagram, workshop photograph, or measured scan over an attractive image of a nearby model. A schematic establishes connections more reliably than exact shape. A parts drawing may be exploded or deliberately distorted; never treat its image dimensions as scale without evidence.

## 2. Build a source-backed package before individual parts

Use a single explicit metric frame with named forward, left, and up axes, origin, handedness, and ground datum. Store conversions at import/export boundaries. Keep left and right defined from the seated driver's forward direction. Build a master package containing wheel centers, axle stations, wheel envelopes, body extrema, sill/floor/firewall/cowl planes, cabin and luggage volumes, suspension mount regions, drivetrain envelopes, and closure axes or paths.

Anchor scale with reliable dimensions and record their definitions. Wheelbase concerns axle spacing, not visible tire edges. Track, body width, width with mirrors, roof height, and height including an antenna are different quantities. Toyota's 2021 Japanese GR86 table explicitly distinguishes its 1,280 mm roof height from its 1,310 mm height including the antenna; it also records a 2,575 mm wheelbase. Those are source-specific examples, not defaults for a generic coupe. [M1]

Resolve tire and wheel dimensions separately. A nominal metric tire code provides section width, aspect ratio, and rim diameter. For an author-supplied `width_mm/aspect_ratio R rim_in`, the nominal unloaded outer diameter estimate is `25.4 * rim_in + 2 * width_mm * aspect_ratio / 100`. It does not establish loaded radius, exact section profile, tread width, rolling circumference, rim flange diameter, or the tire's behavior under load. Use a manufacturer's dimensions or measured reference for consequential discrepancies. Michelin explains the size-code interpretation and distinguishes directional and asymmetric mounting. [M2]

Keep front and rear tire sizes, wheel widths, offsets, and brake packages independent where the source requires them. Store both nominal tire dimensions and the chosen posed geometry. Do not silently reduce tire diameter to make an incorrect wheel arch fit. Do not scale the entire vehicle to repair a local bumper or windshield discrepancy.

Make a package conflict table before surface refinement. Examples include a wheel envelope passing into a footwell, a gearbox occupying a seat, a steering rack intersecting the engine sump, a rear seat penetrating a fuel tank or battery, and a hood crossing the selected engine at its intended closed position. Correct upstream hardpoints or the chosen architecture; do not hide the conflict with trim.

## 3. Choose the actual powertrain architecture

Represent power and service paths explicitly, at the level visible or required by the deliverable. The following are decision families, not complete bills of materials or rigid legal rules.

| Selected family | Relationships to resolve | Common modeling error |
|---|---|---|
| Front-engine, front-wheel drive | Engine/transaxle arrangement, differential location, left/right front halfshafts, front suspension and steering package | Adding an unnecessary longitudinal propeller shaft and rear differential by habit |
| Front-engine, rear-wheel drive | Engine, transmission, tunnel/shaft route, rear final drive, rear halfshafts or applicable live axle, exhaust and floor relationships | A decorative engine unrelated to the gearbox, tunnel, or driven hubs |
| Mechanically coupled AWD | Documented transfer/center-drive arrangement, front and rear final drives, shafts and actual axle layouts | Treating every AWD vehicle as the same transfer-case architecture |
| Mid- or rear-engine | Engine position relative to axles and cabin, transaxle, cooling/intake routes, service access and storage boundaries | Moving a front-engine assembly behind the seats without changing the package |
| Battery electric | Battery enclosure, structural floor relationship, selected drive unit(s), reductions/final drives, inverter, charging and thermal systems | Assuming every EV has a front motor, a flat identical battery, no transmission, or no cooling hardware |
| Hybrid or plug-in hybrid | The specific coupling of engine, motor/generator, transmission, battery, fuel and thermal systems | Combining unrelated hybrid diagrams into a visually dense but contradictory engine bay |

Use real counterexamples to challenge generic assumptions. Hyundai E-GMP documents a low battery package, rear propulsion, and an additional front motor for AWD; its layout does not require a mechanical shaft between front and rear drive units. [M3] The documented Taycan Turbo/Turbo S arrangement uses a front single-speed reduction and a rear two-speed transmission. [M4] Toyota's THS II source describes a two-motor mechanical power-split transaxle, while its E-Four documentation shows why electrically driven rear axles must not acquire an invented conventional propeller shaft. [M5, M6]

Select only the documented architecture for the chosen variant. Record an unresolved route as an editable hypothesis, with an explicit geometric envelope and a request for the missing view if it would materially change the asset. Do not borrow a component merely because it fits an empty space.

## 4. Give every mechanism an assembly graph

An object inventory establishes existence; an assembly graph establishes relationships. Give each managed component a stable identity, system, reference source or authored basis, parent/host, local frame, attachment interfaces, material family, and permitted motion. Store connection type separately from scene parenting: rigid mount, revolute joint, ball joint, prismatic/sliding relation, flexible hose, or a purely visual association.

Each interface needs an explicit counterpart. A bolt points into a receiving flange, a hose has two named endpoints, a tie rod terminates at the rack and steering arm, and a damper connects two mounts. A plausible-looking endpoint floating beside its host is a defect. The model should retain named hardpoints even if its visible meshes are simplified.

For a deformable game vehicle, add a distinct physics-interface record. Identify the body-in-white or frame, sill/rail/bulkhead regions, subframes, suspension pickup groups and powertrain mounts. Record which visual assembly follows each simulated region, which parts remain substantially rigid, and where deliberate attachment or detachment can occur. A heavy engine/gearbox assembly should not inherit arbitrary soft deformation from its decorative outer mesh. Plausible structural continuity is a representation goal, not certification of real load paths.

For motion, document the source of truth: authored poses, a bounded analytic model, Blender constraints, an external solver, or a game-engine simulation. Avoid two systems simultaneously controlling the same transform. Ordinary object parenting is not a general closed-loop suspension solver. If a mechanism has coupled constraints, solve or author a consistent pose first, then make its visual members follow the resulting hardpoints.

For one conventional steerable wheel corner, distinguish the carrier/knuckle state from wheel spin. The wheel, hub's rotating portion and disc rotate about the axle. The caliper follows its suspension-side mounting and must not acquire wheel spin. A floating caliper's sliding behavior is a different motion from rotor rotation. Brembo describes fixed suspension-side mounting and floating guide motion; Tesla's relevant Model 3 service diagram shows the knuckle connections to the caliper, hub, tie rod, upper arm and lower links. [M7, M8]

Keep flexible systems credible in all required poses. Brake hoses, wiring and boots must connect, have plausible slack, and avoid stretching like rigid rods. Use posed curves or deformation only within the declared visual scope. Do not infer a real hose bend limit or CV-joint articulation limit from appearance alone.

## 5. Prove a wheel corner before copying it

Identify the actual suspension family from a matching technical source. A label such as “MacPherson,” “double wishbone,” or “multi-link” does not supply its hardpoint positions or all steering geometry. Toyota GR86, Honda Civic Type R and Mazda MX-5 sources document different front/rear arrangements. The Honda example also distinguishes its dual-axis strut configuration; generic strut geometry would lose that distinction. [M1, M9, M10]

Build one front corner with tire, rim barrel, hub, disc, caliper, carrier, actual arms/links, damper and spring as applicable, steering arm/tie rod, and shaft if driven. Include its chassis/subframe receiving mounts. Inspect an oblique view, section through the axle, and an underside view. Resolve wheel offset, caliper-to-barrel clearance, disc and hub relationships, steering axis, and attachment contacts before repeating the assembly.

Record static alignment and pose definitions rather than inventing universal sign conventions. Toe, camber, caster and steering-axis inclination need a declared reference frame and left/right interpretation. Negative determinant transforms and duplicated mirrored text are not acceptable substitutes for deliberate left/right assemblies. Check wheel spin and steering directions on both sides after any mirroring or export.

For an intentionally simplified low-speed front-steer model, an ideal planar Ackermann relation can be a diagnostic: `cot(delta_outer) - cot(delta_inner) = track / wheelbase`. Its assumptions include a common turn center, a nonsteering rear axle and negligible lateral slip. It is not a universal road-car specification, an exact rack linkage solver, or a tire-dynamics model. Preserve documented rear steering, parallel/anti-Ackermann choices or other variant behavior when required.

Prove the rear corner independently. Rear suspension, drive layout, brake caliper position and parking-brake mechanism may differ from the front. Copy only the relationships actually shared by the chosen architecture.

## 6. Test static and moving package envelopes

Establish the required pose domain from the use case and available sources. Include neutral ride height, relevant bump/rebound positions, steering both directions, and combined steer-plus-travel poses. Add actual game articulation limits where they differ from photographic static poses. Supplied ranges are assumptions until supported by the chosen vehicle or a deliberately authored game specification.

Inspect the relationships that can fail: tire-to-arch/liner/strut, wheel barrel-to-caliper, arm-to-wheel/body/subframe, tie rod and rack travel, shaft and boot articulation, damper extension, brake hose/wiring slack, floor/ground clearance, and full left/right assembly contacts. A clear rest pose does not establish moving clearance.

Store the sampled states and exact objects included. Discrete states can reveal a collision; they cannot prove an unsampled continuous sweep is clear. Increase samples around close approaches or use a validated swept-volume/continuous method when continuous clearance is required. An AABB separation is useful rejection evidence, while AABB overlap requires a more specific geometric check. Intersecting triangle boundaries alone also miss full containment. Treat unsupported mesh types, missing collision members and unknown distances as unverified.

Use source-derived or authored tolerances per relationship. The clearance appropriate to a visual trim gap is not a physical bushing deflection or a hot exhaust safety distance. Numerical checks verify declared geometry and assumptions only. Do not attach engineering safety claims to a graphical envelope test.

For animated dampers, preserve rigid casing dimensions while the rod moves within its declared relation. For a spring, retain mount contact and the represented coil behavior without scaling unrelated metal parts. For a drive shaft, distinguish articulated ends from any modeled plunge/sliding section. Capture a slow diagnostic loop before judging the same movement at game speed.

## 7. Build engine-bay and underside systems

Place the primary envelopes before adding fasteners: engine or drive unit, transmission, battery/fuel system, firewall, wheelhouses, subframe, steering assembly, cooling stack, and cabin floor. Verify space for the closed hood and for the desired service or reveal view. Exterior styling and engine packaging must constrain each other.

Use [engine-and-drivetrain.md](engine-and-drivetrain.md) for a complete engine inventory, internal mechanisms, mounts and simulation handoff. Use [motion-constraints.md](motion-constraints.md) when checking explicitly supplied sampled hardpoint poses. That helper checks declared distances and frame-relative anchors; it does not solve suspension kinematics, collision, engine internals or deformation.

Use a system map for the relevant actual architecture. For a combustion engine this can include block/head covers, induction and filter route, exhaust path and heat shielding, cooling components and hoses, accessory-drive arrangement, electrical/ignition connections, mounts, fluid containers and service openings. These are prompts to research and model applicable systems, not a requirement that every vehicle has every conventional component. Electric power steering, electrically driven pumps, dry-sump layouts and other variants can change the visible package.

For electrified systems, resolve the drive modules, battery enclosure, appropriate electrical distribution/charging components, coolant paths and shielding from matching documentation. Keep cable/hose identities and intended endpoints. Color can help visual recognition but is not proof of voltage, routing, safety or correctness.

Use underbody views to establish longitudinal continuity. A visible exhaust section needs a connected route to its documented source and outlet. A propeller shaft must relate to actual powertrain and final-drive interfaces. Panels, braces, tanks and floor channels must fit the selected layout. Do not model the underside as a featureless plate if an underbody or rollover view is required; do not fill inaccessible areas with arbitrary mechanical greebles.

Reserve plausible mounting and access space for conspicuous parts. Hardware density follows real joining and support. Use a matching source for important brackets, routing and service covers, and distinguish decorative representation from documented fastener or material specifications. Avoid copying repair torque values into an asset brief unless the task explicitly requires engineering documentation.

## 8. Preserve deliberate asymmetry

Use symmetry for genuinely shared body structure while recording exceptions. Steering column/pedals, brake actuation hardware, battery and reservoirs, filler or charge port, exhaust routing, wiper mechanism, underbody shielding, dash controls, tire markings, directional tread and left/right component castings may differ. Resolve these for the exact market and variant.

Left-hand drive and right-hand drive conversions are not whole-car mirrors. Some assemblies move, some are redesigned, and others remain on the same side. Conventional electric power steering can retain a mechanical column/rack connection, while documented steer-by-wire systems can remove the intermediate mechanical shaft. Bosch documents both architectures. [M11, M12] Never add or remove that connection based only on a contemporary-looking dashboard.

Keep model lettering, tire sidewall text, tread direction and visible labels readable after duplication. Mirror source geometry only through an explicit operation that preserves the required handedness, normals, transforms and material mapping.

## 9. Apply mechanical gates

These gates express required evidence. They do not claim that a bundled script implements every test.

| Gate | Required evidence | Block or retain uncertainty when |
|---|---|---|
| Identity | Exact variant card, source applicability, modification list | Dimensions or subsystems come from conflicting variants |
| Package | Accepted frame, reliable dimensional anchors, wheel and cabin/drivetrain envelopes | A major component is dimensioned only to fit the current camera |
| Architecture | Named power/service paths and applicable system inventory | Driven wheels have no coherent drive path, or unrelated diagrams are mixed |
| Corner specimen | Actual mounted wheel/brake/suspension assembly and revealing views | Important components float, use the wrong host or share incorrect motion |
| Pose domain | Recorded steering/travel states, included objects and clearance evidence | Only rest pose is checked or an unsupported method is called continuous proof |
| Cabin interface | Floor/firewall/seat/control relationships and intended occupant/camera envelope | Feet, knees, steering wheel, seats or closures visibly conflict |
| Complete asset | Required systems represented at declared fidelity, sources and assumptions retained | Hidden systems silently disappear from a whole-car deliverable |

When a gate fails, identify its upstream dependency and correct that cause. Recheck affected descendants after a wheelbase, track, ride-height, drive-layout, steering-side or seat-package change. Preserve accepted unrelated systems and stable identities. If evidence is unavailable, keep an editable coherent proposal and label the corresponding reconstruction claim unverified.

## 10. Primary sources and applicability

Checked 2026-11-28. These are research examples, not an instruction to use their components in every car. Read the matching source version for the actual target. Link to source imagery; this package does not bundle those illustrations or grant reuse rights.

| ID | Primary source | What it establishes here |
|---|---|---|
| M1 | [Toyota, Japanese GR86 launch and main specifications, 2021](https://global.toyota/en/newsroom/toyota/36247827.html) | Variant-specific dimensions, roof/antenna height distinction, boxer engine/RWD, front MacPherson and rear double wishbone |
| M2 | [Michelin, tire sizing and directional/asymmetric FAQ](https://www.michelinman.com/auto/assistance/michelin-faqs) | Nominal section/aspect/rim notation and mounting distinctions |
| M3 | [Hyundai, E-GMP platform architecture](https://www.hyundai.com/worldwide/en/newsroom/detail/hyundai-motor-group-to-lead-charge-into-electric-era-with-dedicated-ev-platform-%E2%80%98e-gmp%E2%80%99-0000000812.html) | Low battery package, rear propulsion and additional front motor for AWD |
| M4 | [Porsche, original Taycan Turbo/Turbo S powertrain](https://newsroom.porsche.com/en_US/products/taycan/powertrain-18555.html) | Front single-speed and rear two-speed arrangement in the described variants |
| M5 | [Toyota, 2.0-liter THS II](https://global.toyota/en/mobility/tnga/powertrain2018/ths2/) | A specific two-motor mechanical power-split transaxle and power-control-unit placement |
| M6 | [Toyota, introduction of E-Four](https://global.toyota/en/detail/8097499) | Electrically powered rear wheels can remove the conventional interaxle propeller shaft |
| M7 | [Brembo, caliper technology and operation](https://asia.bremboparts.com/america/en/support/car/insights/brake-caliper-technology-and-operation-324333) | Suspension-side fixed-caliper mounting and floating-caliper guide motion |
| M8 | [Tesla, 2017–2023 Model 3 dual-motor front LH knuckle service page](https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-3E4FAE8F-6DF2-492D-B4C8-D7ACADFEB630.html) | Actual connections among this variant's knuckle, arms/links, tie rod, hub, caliper and halfshaft |
| M9 | [Honda, 2023 Civic Type R US specifications](https://hondanews.com/en-US/releases/2023-honda-civic-type-r-specifications-features) | Variant-specific dual-axis front strut, rear multi-link, brakes, wheels and package measurements |
| M10 | [Mazda, MX-5 technical press pack](https://mazdamediapacks.com/en/mazda-mx-5-roadster-and-mx-5-rf/key-features/technical.html) | A different front double-wishbone/rear multi-link family; verify exact described model |
| M11 | [Bosch, belt-drive electric power steering](https://www.bosch-mobility.com/en/solutions/steering/electric-power-steering-belt-drive-servo-unit/) | Mechanical steering input, rack and assist arrangement for this EPS family |
| M12 | [Bosch, steer-by-wire](https://www.bosch-mobility.com/en/solutions/steering-systems/steer-by-wire/) | Architecture without the conventional intermediate mechanical shaft |
