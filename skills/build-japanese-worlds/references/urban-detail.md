# Road-facing urban detail and inhabited architecture

Use this guide to finish a district around the player's actual road experience. Apply [architecture](architecture.md) for the spatial system, [visual craft](visual-craft.md) for assembly sections, and [materials](materials.md) for physical surfaces. The procedures below allocate and compose detail; they do not supply finished buildings, room assets, vegetation, or an automatic city generator.

## Contents

1. [Turn references into local obligations](#1-turn-references-into-local-obligations)
2. [Survey the route before distributing effort](#2-survey-the-route-before-distributing-effort)
3. [Choose representation by the visible reading](#3-choose-representation-by-the-visible-reading)
4. [Give middle-scale detail a construction grammar](#4-give-middle-scale-detail-a-construction-grammar)
5. [Correlate variation with place and use](#5-correlate-variation-with-place-and-use)
6. [Build occupied rooms and nuanced darkness](#6-build-occupied-rooms-and-nuanced-darkness)
7. [Connect street detail to building services](#7-connect-street-detail-to-building-services)
8. [Root and support vegetation](#8-root-and-support-vegetation)
9. [Review encounters and stop on evidence](#9-review-encounters-and-stop-on-evidence)

## 1. Turn references into local obligations

Annotate the supplied views before distributing props. Identify the particular masses, facade rhythms, roof edges, material boundaries, dark openings, reflected surroundings, lit interiors, sign clusters, and vegetation that make this place recognizable. Attach each consequential decision to an image crop, source location or building ID, and a confidence label. A visible exception takes precedence over the kit's usual rule.

Separate a reference obligation from a plausible addition. Reproduce an observed green cladding band, deep window recess, clean replacement panel, or unlit stairwell deliberately. Use procedural variation only where the source permits it or information is missing. For a fictional continuation, select alternatives from the same reference family and label their placement as authored. Keep supplied architecture intact when the task is surface or lighting refinement.

For every important discrepancy, record the reference observation, candidate observation, controlled comparison view, and acceptance condition. Useful conditions include the opening outline within a declared image-space tolerance, a cladding module maintaining its measured or assumed metric pitch, the same ordering of bright and dark facade regions, or a service bracket touching its intended host in the encounter view. Choose tolerances before comparing candidates; do not invent a universal realism threshold.

Treat reference color as an appearance target under its photographed conditions. Record representative color regions and value relationships, including uncertainty from shadow, reflection, weather, exposure, and image processing. Correct lighting, roughness, normals, and reflection context before recoloring a plausible base material to compensate for a rendering fault.

## 2. Survey the route before distributing effort

Define the playable route and allowed viewing behavior: camera position and height source, horizontal or vertical FOV convention, aspect ratio, output resolution, travel direction and speed, possible stops, look-around range, and intended exposure behavior. Include bends, entrances, passage exits, elevation changes, and places where the camera can turn back. A fixed forward camera and freely rotating player camera require different coverage.

Save route samples with their actual transforms and settings. Add samples around appearance changes rather than relying only on evenly spaced positions. Record which facade, room, roof, or service region is visible, its approximate projected size, duration of exposure, strongest oblique angle, and importance to the composition. Identify a region's closest encounter and its first readable appearance.

Use [road-visibility.md](road-visibility.md) and `scripts/blender_route_visibility.py` only for their declared sampled-camera survey. Projected height and sampled rays help prioritize inspection; they do not prove visibility throughout a continuous route, through glass, in reflections, or after dynamic occluders move. Treat untested or ambiguous visibility as unknown, not automatically low priority.

Maintain an influence list beyond directly visible surfaces. A rear wall can cast a visible shadow, supply reflected architecture, block light entering a room, or define a skyline from another road segment. Preserve the needed proxy and material response before simplifying it. Test proposed removals in the rendered route, with reflections and shadows enabled.

## 3. Choose representation by the visible reading

Assign a representation per region, not one quality label per whole building. Derive near, middle, and far from projected size, angle, motion, and viewing duration; do not prescribe fixed distance bands or percentages of the city.

| Reading | Preserve | Simplify only after comparison |
|---|---|---|
| Encounter / near | Recess depth, contact, panel termination, visible frame profiles, room parallax, foreground leaf silhouette, readable graphics | Hidden backs of attachments, internal hardware, detail below useful screen scale |
| Middle | Bay rhythm, balcony and parapet thickness, service group silhouettes, coherent room states, broad roughness and repair regions | Fasteners and fine joints into trims, normals, or restrained masks |
| Far | Skyline, setbacks, major openings, tonal grouping, roof equipment masses, large reflected features | Room geometry into suitable proxies; surfaces into lower-cost material families while retaining their physical pattern size |
| Indirect influence | Required shadows, reflection content, light occlusion, silhouettes from secondary views | Unseen microdetail whose removal has no relevant rendered effect |

Choose the smallest representation that survives the required images and motion. A trim can reproduce a narrow joint when its silhouette does not matter; a normal map cannot supply a deep reveal seen obliquely. A room card may work at one distance and expose its flatness at a road-side corner. Record where each shortcut remains valid.

Allocate texture memory and mesh complexity from the largest required screen footprint, material reuse, and measured engine costs. Preserve material feature size when reducing resolution. Test transition points for sudden silhouette, brightness, roughness, or occupancy changes. Retain thin elements that matter through shadow or specular response even when their direct image is small.

## 4. Give middle-scale detail a construction grammar

Build the details that explain how a surface is assembled before adding scattered wear. Reuse the section procedures in visual-craft.md; here, record the rule that repeats and the places where it terminates.

| Detail family | Rule to resolve | Encounter evidence |
|---|---|---|
| Cladding | Panel field, joint direction, corner return, opening cut, base and roof termination | Grid stays coherent around a corner and stops deliberately at different materials |
| Window | Opening and reveal, frame support, glazing setback, head/sill drainage, interior boundary | Oblique motion reveals depth without floating glass or empty-shell views |
| Balcony / canopy | Support, edge thickness, slab or frame junction, underside, drainage route | Silhouette and underside explain the projection rather than a disconnected plate |
| Roof / service zone | Coping or eave, equipment base, access route, discharge or drain destination | Skyline masses have support and do not obstruct their own access |
| Ground junction | Building base, threshold, paving work boundary, gutter or flush edge | Low views show continuous contact and usable entrances |

Extract dimensions from suitable evidence or retain an explicit adjustable assumption. Avoid defaulting every facade to the same bay width, every drain to the same diameter, or every support to a generic spacing. Match the observed construction family first.

Give each added element a host, attachment frame, purpose, and termination. Establish how a local dimension change propagates: widening a bay changes its panels and opening but should not reseed the entire facade. Make one representative local revision before repeating an unproven detail system.

## 5. Correlate variation with place and use

Author a hierarchy of shared conditions: district palette and climate context; building construction and maintenance episode; facade exposure region; floor or tenant use; room state; then small surface variation. Store stable IDs, seeds, source references, and approved exceptions. Independent random values per window or panel usually destroy those relationships.

Use discrete states with architectural consequences. A replaced air-conditioning unit may have a newer casing and bracket while retaining the older conduit route. A renovated tenant may replace its signs and window treatment within one frontage. A repaint region follows a work boundary; runoff still follows the receiving geometry. Do not couple every age-related effect to one scalar.

Keep visible source states explicit. If the reference shows adjacent dark rooms and a single occupied corner, preserve that arrangement. For unobserved rooms, derive state from room or tenancy groups and the chosen time of day. Keep distributions adjustable; do not impose a standard lit-window ratio or vegetation quota.

Use [detail-manifest.md](detail-manifest.md) for deterministic variant planning in author-supplied world slots. Its plan does not discover valid mounting positions, resolve collisions, generate missing assets, or certify architectural logic. Verify the host and available space before accepting a proposed variant. Preserve accepted slots and overrides through regeneration.

## 6. Build occupied rooms and nuanced darkness

Map windows to plausible rooms, corridors, stairwells, storefronts, or service spaces before choosing their brightness. Give related windows shared use and lighting logic. Select room depth and proxy complexity from the oblique route view. Near windows may require returns, a floor and ceiling boundary, a rear wall, and a small visible furnishing silhouette; far windows may use a simpler tested proxy.

Place curtains or blinds inside the opening with readable setback, folds or slat direction, and a consistent suspension or rail. Their position should explain transmission and shadow, rather than covering a luminous plane arbitrarily. Avoid identical curtain shapes across the street. Keep an unoccupied room capable of reflecting exterior light and revealing limited depth; do not replace every dark window with opaque black.

Separate the luminous source, surfaces receiving its light, glazing reflection, and bloom. A room should not appear to be a uniformly glowing slab if the reference reveals lit ceilings, shaded corners, curtains, or a lamp. Keep the apparent color family consistent within a room while permitting different fixtures or adjacent uses where supported. Attach a sign or exterior light to its housing and plausible service route.

Define the night value hierarchy with source crops: dominant sky and road relationship, protected recesses, facade planes, illuminated rooms, signs, and the brightest visible sources. Preserve meaningful dark areas and transitions. Check that the requested deep passage remains spatially readable at its entrance and exit without lifting every shadow equally. Use localized plausible light or reflected context where the reference supports it.

Lock a manual exposure comparison for diagnosis, then separately test the project's intended adaptation along the route. Record exposure, white balance, grading, local-exposure behavior, and bloom. Inspect unclipped source shape and curtain detail at final output size; inspect transitions into and out of darkness in motion. Follow [unreal-worldbuilding.md](unreal-worldbuilding.md) for Epic's exposure and Lumen behavior. A darker albedo is not a substitute for missing occlusion, and excessive emissive intensity is not a repair for unstable illumination.

## 7. Connect street detail to building services

Use a service map linking roof drainage, facade pipes, equipment, utility entrances, ground receivers, and maintenance access. Let this map determine placement. For visible cables and pipes, show the receiving wall penetration or a deliberate exit from the inspected region; provide the brackets or standoffs that affect the encounter view.

Place incidental items at functional destinations: delivery access, a shop threshold, a waste enclosure, an equipment bay, or a maintained planted edge, when present in the chosen references. Preserve visual quiet on surfaces that are quiet in the source. Do not fill every gap with clutter to signal realism.

Inspect attached details against route clearance, doors, shutters, drainage, signage, and service access. Keep graphic text legible where the player can read it, using verified or deliberately authored content and appropriate fonts. Reuse the sign-design procedure in visual-craft.md; random graphic density cannot replace building identity.

## 8. Root and support vegetation

Choose occasional vegetation from the selected place, season, light exposure, and maintenance references. Distinguish a maintained planter, a supported climbing plant, a self-clinging plant evidenced on a wall, and unmanaged growth at a soil-bearing edge. Do not assume all hanging foliage can originate from bare concrete.

Record each patch's root or container location, growing medium, support or attachment strategy, reachable growth path, light/moisture hypothesis, maintenance condition, and visible extent. Trace hanging growth back over the ledge to a plausible source. Keep stems connected; vary mass through branching and gravity rather than disconnected green cards. Match leaf scale and seasonal state to a documented reference or label them provisional.

Inspect the patch against architecture. Keep active drains, equipment ventilation, service doors, required road clearance, and important signs usable. Test both static bounds and the intended wind envelope. A visually clear route can still have foliage collision blocking movement; check the actual collision representation separately.

When trailing foliage would violate the observed construction or clearance, choose a supported alternative from the reference family: a contained balcony planter, a trellis with visible fixings, shrubs behind a boundary, growth at a neglected ground joint, or no vegetation. Do not force an overgrown motif onto every building.

For a close patch, retain root/support contact, major stems, depth, and the outer silhouette. For distant patches, simplify interior leaves while preserving the visible mass and relevant shadow. Review repetition, alpha edges, backlighting, and wind in motion. Engine foliage tools distribute instances; they do not establish botanical or architectural plausibility. See the Unreal guide for version-specific rendering choices.

## 9. Review encounters and stop on evidence

Capture the same route encounters before and after dressing, plus a reveal view exposing attachment and interior shortcuts. Keep original reference images beside the captures. Evaluate architecture, value hierarchy, color relationships, material scale, room depth, service continuity, plant support, repetition, and temporal stability separately.

For each major defect, identify the responsible region and a discriminating check. Inspect clay geometry for missing depth, neutral lighting for material color, reflection context for flat glazing, and the complete route for a detail transition. Change the cause, then recheck dependent views and protected work.

Accept a region when its reference obligations and actual route requirements pass with retained evidence. Leave low-impact areas simple when their silhouette, shadows, reflections, contacts, and background readings already work. Report unknown or untested coverage explicitly; do not substitute detail counts for completion.
