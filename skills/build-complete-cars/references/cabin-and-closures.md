# Cabin package, closures, and believable interiors

Use this guide after the vehicle's frame, wheel package, major body volume and drivetrain family are established. Cabin modeling starts with a usable spatial arrangement, followed by the particular trim and material surfaces. The procedures below are visual-asset checks, not proof of human-factors compliance or occupant safety.

## Contents

1. Establish the exact cabin variant
2. Fit the package before the dashboard detail
3. Build connected interior assemblies
4. Give closures thickness, paths and receiving structure
5. Model material construction and use
6. Review from required cameras and poses
7. Sources and evidence boundaries

## 1. Establish the exact cabin variant

Record steering side, transmission and control layout, seat type/count, body style, roof configuration, trim package, instrument generation and known modifications. Keep exterior and cabin references from the same identity unless a deliberate custom build is requested. A modernized dashboard inside an otherwise reconstructed older car is a design change, not an inferred missing detail.

Collect a driver view, passenger/center view, seat and door-panel views, rear/luggage view where applicable, and views of closures or hidden cabin structure when those parts must be exposed. Record occlusion and lens uncertainty. A cropped wide-angle interior photograph cannot establish exact dashboard depth or seat width by simple pixel ratios.

Separate measured package information, photographed visible form, documented component relationships, and authored completion. Manufacturer headroom/legroom values can support a consistency review, but their standardized measurement definitions must be understood before treating them as ordinary Blender point-to-point distances. Honda's 2023 Civic Type R specification sheet illustrates that these quantities belong to a particular vehicle/market, alongside its wheelbase, track and trim features. [I1]

## 2. Fit the package before the dashboard detail

Start with the floor, tunnel if applicable, firewall, wheelhouses, cowl, sills, roof/headliner envelope and seat locations. Reserve the space for the actual transmission, battery, fuel system or other architecture before fitting the occupants. Dashboard shape cannot excuse a footwell intersecting a front tire or a seat penetrating a battery enclosure.

Establish seat reference locations, adjustment ranges, steering-wheel position/adjustment, pedal faces and travel, shifter/control location, intended eye/camera positions and relevant head/limb envelopes. Use stable named anchors. If the exact design reference point or H-point definition is unknown, call the anchor an authored seat/hip proxy rather than claiming a certified H-point measurement.

Use an articulated inspection mannequin or simplified limb/head volumes with declared body dimensions and posture. It is a checking tool; character production modeling is outside this guide. Inspect the foot-to-pedal relation, heel/floor contact, knee-to-wheel/dashboard clearance, hand-to-wheel/control reach, head-to-roof relationship, and view through the windshield. Avoid “fitting” a person by independently shrinking limbs or hiding feet in the floor.

Test the actual target occupant or game camera first. Where the deliverable requires a range of occupants, choose and label representative body dimensions and adjustment states from an appropriate source. Stature alone does not define limb proportions, seated eye height or torso length. A small and a large uniformly scaled mannequin do not establish accommodation for an entire population.

Research on automobile occupant posture shows why package dimensions, seat characteristics and occupant anthropometry belong together, and why a statistical eye-location distribution is different from the predicted eye position of one specific body. [I2] The skill does not implement that paper's prediction model. A posed proxy establishes only the checked visual relationships in the supplied configuration.

For a first-person game, lock the intended camera family and controls separately from the mannequin. Check the dashboard, A-pillars, mirror views, wheel/hand clearance if applicable and camera clipping throughout the allowed look and movement. A gameplay camera may be authored for readability; record that choice instead of silently calling it a measured human eye position.

## 3. Build connected interior assemblies

Use the reference's actual construction family and attachment logic. A dashboard has a cowl/windshield junction, instrument hood or display mount, vent outlets, center-stack/console relationship, lower panels and a firewall-side volume. It should not be a decorative floating shelf. Form visible part separations where manufacture, service access or material changes support them.

Seats need a coherent cushion/backrest/side-bolster construction, rails or support, adjustment interfaces as required, headrest attachment, and believable contact with the floor. Preserve visible seams and padding transitions. Seatbelt webbing, buckle and visible guides should connect to their depicted hosts and remain credible in the required seat/door states; visual attachment is not a claim of structural restraint performance.

Build the door trim in relation to the actual door shell, glass and sill. Account for handle/release, armrest, switch region, speaker/grille, storage and sealing where visible. A retracting window needs a plausible path and space within the door if animation exposes that mechanism. Keep the door's visible thickness and hinge/latch relationships when it opens.

Place control labels, symbols, scales and screen content deliberately. Verify readable text against the supplied reference or an explicit fictional design. Separate printed markings, translucent backlit symbols, luminous displays and reflected light. Random dashboard symbols can be visibly wrong even when their texture resolution is high.

Resolve rear seats, cargo floor and luggage partitions at the requested fidelity. A view through rear glass must not reveal an empty shell when the reference shows a parcel shelf, headrests or interior trim. For a mid/rear-engine vehicle, establish the cabin/engine partition and storage arrangement from the chosen architecture.

Treat left/right differences individually. Moving the steering wheel does not automatically move every vent, console, electronic module, reservoir or engine-bay component. Preserve the market-specific cabin and services instead of mirroring the entire car.

## 4. Give closures thickness, paths and receiving structure

List every required moving closure: doors, hood, trunk/hatch, fuel/charge flap, roof panels or retracting roof, windows and other inspectable parts. Record the exact hinge axis, multi-link path, rail or authored pose source. A general rotation around the nearest mesh origin is only acceptable when it matches the required visible motion.

Build outer surface, necessary inner return/shell, hinges, latch/receiver, visible seals, stops/struts and aperture structure to the level exposed by the animation. Check that panel gaps have a receiving depth and consistent visible termination. Do not make a door gap by slicing an exterior sheet and leave the opened edge infinitely thin.

Check closed, intermediate and open states. Include adjacent body panels, mirrors, tires, seats, controls and relevant scene geometry only when part of the delivered interaction. For windows, inspect their full intended travel and relationship to seals and frame. For hood/hatch struts, preserve endpoint contact and the represented extension; do not scale the entire cylinder assembly indiscriminately.

Keep primary smooth body surfaces separate from closure-gap details until their reflection flow works. After cutting or modifying an opening, recheck the closed-body highlights and the newly exposed interior structure. Both states belong to the same asset.

Discrete pose checks cover only those states. Report unchecked intervals, unsupported constraints and unresolved closure geometry. A generic collision check does not establish pinch safety, sealing, structural suitability or production tooling feasibility.


For a deformable game asset, assign the floor, tunnel, firewall, sills, pillars, seat supports and trim to explicit simulation or visual owners. Preserve structural proxies and light-blocking surfaces even where they are hidden in the intact car. Review the cabin after doors detach and after the declared damage poses. Avoid duplicated mass between a seat aggregate and separately represented rails, or between a body shell and its structural solver. Keep the engine/cabin partition and steering/pedal interfaces coherent as damage propagates; visible collision-free geometry does not establish occupant crash safety. Follow [soft-body-game.md](soft-body-game.md) and [mass-properties.md](mass-properties.md).

## 5. Model material construction and use

Assign material by component and manufacturing process, with references for consequential visible distinctions. Painted metal, coated plastic, soft-touch trim, textile, leather or synthetic upholstery, rubber seals, clear glazing, plated trim and display surfaces need distinct responses. Gloss level, roughness scale, normal pattern, edge treatment and layer thickness should match the chosen component, not a generic “car interior” preset.

Place grain, weave, perforation, stitching and wear in physical units and sensible local directions. Upholstery seams follow panel patterns and transitions; fabric does not flow through a plastic switch bank. Use geometry for seams or piping that affect close silhouettes and parallax, and appropriate surface detail for finer features. Inspect at the actual cockpit image scale before adding microscopic noise.

Relate wear to use and maintenance: contact on steering-wheel regions, seat ingress zones, floor/pedal surfaces, handles and controls can differ from protected trim. Preserve a new or well-kept reference when that is the target. Dirt is optional state, not evidence of realism. Keep fixed source marks separate from allowed correlated variation.

Check the cabin in neutral lighting before the intended night setup. Then establish actual source locations and value hierarchy for displays, instrument backlighting, dome/map lights, exterior light entering glass and shadows within footwells. A luminous texture does not prove that surrounding surfaces receive the intended illumination. Keep dark areas spatially coherent and reflections tied to actual glass/trim geometry.

## 6. Review from required cameras and poses

Use driver/occupant view, exterior through-glass view, open-door oblique view, and revealing sections where they diagnose hidden conflicts. Include the intended game's near/far requirements. An interior can pass a wide beauty view while failing through a close side window or in a cockpit camera.

Review package and appearance separately. A neutral section tests seat, feet, floor and firewall relationships. A narrow reflection or directional light tests trim waviness and normals. A night view tests instrument readability and value hierarchy. A slow closure animation reveals floating hinges, clipping and missing aperture surfaces.

Before accepting the cabin, retain the reference identity, anchor dimensions and assumptions, tested occupant/camera states, closure poses, actual images, and unresolved checks. Recheck cabin evidence after changes to wheelbase, roof, cowl, steering side, drivetrain floor package, seat position or closure geometry. Keep accepted unrelated material and label work stable.

## 7. Sources and evidence boundaries

Checked 2026-11-28. No manufacturer photography, diagrams, research datasets or model coefficients are bundled by this guide.

| ID | Primary source | Relevant scope |
|---|---|---|
| I1 | [Honda, 2023 Civic Type R US specifications](https://hondanews.com/en-US/releases/2023-honda-civic-type-r-specifications-features) | Example of vehicle-specific exterior/interior measurements and selected equipment; not a generic cockpit dimension template |
| I2 | [Reed et al., Automobile Occupant Posture Prediction for Use with Human Models, SAE 1999-01-0966, author-hosted paper](https://mreed.umtri.umich.edu/mreed/pubs/Reed_1999-01-0966.pdf) | Posture depends on package, seat and anthropometry; population distributions differ from specific-person predictions |

The workflow recommendations above require actual project execution. No manikin-placement helper, ergonomic prediction engine, cabin collision solver or regulatory assessment is implemented by this document alone.
