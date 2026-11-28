# Architectural construction and reference fitting

Apply the relevant sections when reconstructing references, composing a district, or changing geometry. Use visual-craft.md for local typology cards, assembly sections, and composition; use verification.md for acceptance. These rules remain subordinate to the project contract.

Technical source labels refer to [sources.md](sources.md).

## Contents

1. Use a coherent default art direction
2. Read references as evidence
3. Calibrate camera and proportions before detailing
4. Build an architectural dependency graph
5. Construct roads and passages as continuous space
6. Complete unseen architecture logically
7. Give facades real construction depth
8. Resolve the ground and spaces between buildings
9. Add services with attachment and destination
10. Preserve Japanese specificity through references
11. Allocate detail by camera evidence

## 1. Use a coherent default art direction

When the user provides no narrower direction, propose a functioning Japanese urban district with older and newer fabric, restrained fading, localized corrosion, visible repairs, and maintained infrastructure. For an Osaka-inspired setting, select a consistent district reference family around the requested road type. Preserve distinctions between age, dirt, moisture, fading, coating damage, and corrosion. Give buildings different maintenance histories. Include cleaner replacements, repainted panels, repaired asphalt, and protected surfaces where appropriate.

Derive the palette from references: concrete, painted render, ceramic cladding, asphalt, coated steel, glazing, and local signage as applicable. Avoid making every material black, every sign emissive, every edge damaged, or every street neon-lit.

Record an environmental identity sheet: reference district, building generations, uses, common assemblies, palette, vegetation, weather, maintenance intensity, sign language, and exclusions. Use it to judge every added detail.

## 2. Read references as evidence

Separate references for massing, proportions, materials, construction details, street layout, and lighting. A mood image may guide appearance without establishing dimensions. An AI-generated image may contain incompatible perspective or impossible construction; identify and resolve those contradictions. Inspect image crop, aspect ratio, distortion, perspective, occlusions, visible ground, building corners, floor bands, opening depths, road edges, and shadows. Treat photographed color as the combined result of material, illumination, exposure, and processing.

Mark useful landmarks with normalized image coordinates and semantic labels. Include the building envelope, roofline, road level, passage boundaries, repeated floor lines, and important attachment points. Exclude ambiguous or occluded points from hard fitting.

Choose a metric anchor from supplied dimensions or a measured scene object. If none exists, select an explicit working scale and keep it adjustable. A guessed door height is an assumption. Treat an existing road as authoritative geometry when the user wants the environment built around it. Its width establishes the scene's road width; it does not prove that the road in the photograph has identical dimensions.

Use additional images or geographic data when they materially reduce important uncertainty. Verify location, coverage, date, and level of detail. PLATEAU data can assist layout and massing; inspect its actual coverage and geometry before using it for a close architectural view. Preserve the geographic-to-local transform when importing georeferenced data; avoid moving an established road merely to normalize imported coordinates. [S2]

## 3. Calibrate camera and proportions before detailing

Fit a coarse model and camera together. Use vanishing directions, verticals, horizon, image boundaries, known dimensions, and repeated architectural structure. Account for lens shift, cropping, and distortion when they explain the reference.

Do not compare raw pixel lengths across different depths as if they were metric ratios. Rectify a known plane or solve perspective relationships first. One image generally leaves scale, depth, and camera ambiguities; architectural constraints reduce the solution space without making the hidden geometry observable. [S3]

Use the projection relationship `x ~ K[R|t]X` to organize fitting. Estimate a small set of meaningful variables: camera pose, focal length or field of view, building dimensions, orientation, and passage elevation. Alternate bounded camera and geometry adjustments during blockout. Compare landmarks, silhouette, floor alignment, and road contact. Use robust errors that reduce the influence of uncertain landmarks; do not optimize every vertex independently.

After accepting calibration, freeze camera transform, lens, shift, crop, resolution, and aspect ratio for that comparison stage. A justified recalibration creates a new camera contract and regenerates the baseline. Never move the camera silently to disguise a geometric error.

When several references exist, fit one shared structure with separate camera records. Additional unreferenced views test consistency; they do not verify the real appearance of unseen surfaces.

## 4. Build an architectural dependency graph

Represent the environment as assemblies with explicit relationships:
`road path → road profile → clearance volume → passage → structure → facade → attached services → material regions → weathering masks`.

Branch the graph where necessary. Ground elevation drives thresholds and plinths; roof edges drive gutters and runoff sources; facade bays drive windows, panels, and local material regions.

Expose semantic parameters before detailed mesh editing: footprint, depth, roof height, floor scheme, bay spacing, wall thickness, reveal depth, parapet profile, road width, shoulder width, slope, banking, support spacing, and clearance.

Keep units explicit. Use reference-supported dimensions or clearly labeled design choices. Do not impose one universal floor height, curb size, railing profile, or road width. Regenerate only dependent assemblies after a parameter change. Preserve stable IDs, accepted variation, manually authored exceptions, and unaffected geometry. Detect duplicate generation and stale children.

Build manufacturing repetition first. Add bounded variation through building history, repairs, and assembly differences. Randomly moving windows, bending straight facade grids, or varying every floor height usually destroys the intended construction logic.

## 5. Construct roads and passages as continuous space

Read the evaluated road in world space, including relevant modifiers, instances, elevation, width, crossfall, and curvature. Recover its actual centerline or derive a documented approximation when no source curve exists. [S1]

Construct road segments from a centerline and cross-section. Sample curvature adaptively; preserve the profile through turns and elevation changes. Use stable frames along the curve and explicitly manage banking. Prevent twisting profiles and stretched markings.

Match segment endpoints in position, tangent, elevation, width, and banking. Where smooth travel requires it, match curvature or provide a transition. Record tolerances from project scale and camera behavior.

For a building crossed by a road, sweep a clearance profile along the actual road path. Include the configured usable width, side margins, overhead clearance, and relevant route envelope. Use one connected corridor to derive entry, internal opening, and exit.

Subtract or avoid that corridor in the building shell, floor slabs, beams, trim, utilities, collision, and later decoration. A front opening alone is insufficient. Inspect the entire route, including oblique and curved crossings.

Model passage reveals, soffits, wall thickness, edge construction, and any supported transition to the external road. Preserve believable separations between independently behaving assemblies where the reference supports them.

Keep clearance volumes in a non-rendering validation collection. Exclude the road deck and deliberately allowed objects from obstruction tests. Test actual interior obstruction and containment, not only surface intersections or a few centerline rays.

## 6. Complete unseen architecture logically

Resolve hidden sides in this order: additional evidence, rules visible on the same building, the selected reference family, then the simplest plausible completion consistent with the brief. Continue floor elevations, roof logic, facade modules, structure, drainage, and material systems around corners. Do not blindly mirror a decorative front onto a service rear.

If building depth or road routing substantially changes the silhouette, consider a small number of meaningful alternatives. Compare them against the visible image, spatial constraints, and intended use. Choose and record a reversible hypothesis.

Give the building enough interior depth to support visible openings and camera movement. Model full interiors only when required. Use intentional interior proxies for distant windows; avoid accidental views through an empty shell.

Make the far end of a passage meet the user-defined destination using valid road geometry. Label the connection as authored when no reference establishes it.

## 7. Give facades real construction depth

Build in three scales:

- **Primary:** building mass, setbacks, roof shape, podium, passages, and major openings.
- **Secondary:** floor bands, facade bays, window recesses, frames, balconies, cladding joints, parapets, and structural edges.
- **Tertiary:** seals, fasteners, drip edges, small repairs, surface grain, and local deposits.

Resolve primary proportions before adding tertiary detail. Use geometry where silhouette, occlusion, contact, or visible parallax requires it.

For close windows, distinguish opening, reveal, frame, mullion, sill, head, seal, glass, and interior depth as needed. Make the sill and head relate to runoff and weather protection. Vary blinds and occupancy through coherent room or floor groupings.

Carry cladding grids through corners and terminations. Give panels coherent dimensions, seams, transitions, and edge conditions. Add replacement panels or repairs as deliberate regions.

Use small bevels where exposed edges must catch light, with widths justified by object scale. Inspect highlights. Do not apply one giant bevel to every surface or soften crisp manufactured detail indiscriminately.

Resolve roofs with appropriate edge thickness, coping, drainage, equipment bases, and visible access. Add rooftop equipment only when supported by references, building use, or an explicit design choice.

## 8. Resolve the ground and spaces between buildings

Connect each building to its surroundings through a deliberate plinth, threshold, paving edge, retaining condition, slope, or foundation treatment. Inspect entrances, garage or service openings, curb transitions, gutters, drains, manholes, fences, retaining walls, and boundary changes where relevant. Keep necessary access open.

Maintain continuous ground beneath gaps and around corners visible from the route. Prevent floating plinths, terrain through walls, detached road shoulders, and daylight under unintended seams.

Follow the reference context. Do not automatically add sidewalks, utility poles, guardrails, planters, or street clutter everywhere.

Place road repairs and utility cuts according to believable work boundaries. Keep lane markings separate from asphalt variation. Check marking continuity through road modules and intersections.

Design negative space as carefully as objects: setback gaps, alleys, service access, underpasses, building separation, and spaces behind barriers. Use these relationships to make the district believable.

## 9. Add services with attachment and destination

Give each pipe, cable, duct, railing, canopy, air-conditioning unit, lamp, and sign a mounting surface and a plausible destination or termination. Use brackets, standoffs, bases, joints, wall penetrations, and supporting frames where they affect visible credibility. Avoid accessories floating just in front of a facade.

Align repeated services to floors and functional zones. Route drains downward and across ledges through deliberate details. Keep equipment clear of required openings and routes.

Use localized irregularity: one replaced unit, a repainted bracket, an older conduit route, a cleaner repair patch. Keep these changes consistent with the building's maintenance history.

Instantiate repeated hardware where practical. Spend unique geometry on visible attachments and recognizable assemblies rather than hidden screw threads.

## 10. Preserve Japanese specificity through references

Use a district kit derived from a small, consistent reference family. Record facade systems, railing profiles, roof edges, storefront proportions, utility treatment, signs, road barriers, pavement details, and plant types actually present. Do not combine unrelated regional motifs merely because they are recognizable as Japanese. Avoid adding ornamental cultural objects without a spatial or narrative reason.

Use verified, supplied, or deliberately authored Japanese text for readable signs. Check spelling, orientation, line breaks, layout, and font coverage. Do not use pseudo-Japanese glyphs as a finished asset.

Keep sign support, panel thickness, weathering, electrical supply where visible, and emission behavior consistent with the sign type. Ordinary painted signs do not all emit light.

Use building function to distribute details: service equipment belongs to service zones, entrances remain legible, rooftop infrastructure has a base, and access panels have plausible placement.

## 11. Allocate detail by camera evidence

Divide content into near, middle, and distant tiers using the actual camera path, field of view, output resolution, viewing duration, and silhouettes.

Use geometry for readable recesses, openings, contact features, silhouettes, and strong parallax. Use trims, normal maps, and localized masks for finer surface detail. Simplify unseen interiors and distant hardware.

Estimate projected size when useful: `f_px = image_width_px / (2 * tan(horizontal_fov / 2))` and, for a small approximately front-facing feature, `size_px ≈ f_px * size_m / depth_m`. Treat oblique and close perspective cases separately.

Do not blindly delete subpixel geometry: thin features can still affect highlights, shadows, and aliasing. Inspect the relevant image and motion sequence.

Use instances for repeated modules, then vary permitted parameters and context. Check that repeated assemblies do not produce an obvious sequence along the travel route.
