# Materials, surface history, and lighting

Apply these procedures when selecting, building, diagnosing, or revising architectural surfaces. Keep actual references and material assets attached to each claim. Use visual-craft.md for early look development and verification.md for discriminating tests.

Technical source labels refer to [sources.md](sources.md).

Use [material-research.md](material-research.md) to establish substrate, finish and deterioration evidence before asset selection. Use [architectural-condition-progression.md](architectural-condition-progression.md) for scoped repairs and renovation stages, and [condition-runtime.md](condition-runtime.md) for persistent state, instance isolation and engine verification. Keep material appearance and construction/service condition separate.

## Contents

1. Admit materials through a manifest
2. Interpret PBR channels correctly
3. Enforce physical texture scale
4. Assemble materials in distinct layers
5. Generate weathering from causes
6. Use surface-specific recipes
7. Build wetness as a separate state
8. Validate lighting without hiding material defects
9. Preserve mapping and correlated variation
10. Diagnose surface response on architectural geometry
11. Distinguish weathering mechanisms in Japanese references

## 1. Admit materials through a manifest

Prefer well-documented scanned or photographed PBR sources for prominent surfaces. Inspect the actual asset and map quality; a PBR label alone does not establish physical accuracy. Poly Haven's standards provide a useful intake benchmark. [S4]

Record for each material:

- Stable ID, source URL or supplied file, asset revision, license, and creation method.
- Map paths, dimensions, bit depths, channel packing, color interpretation, and normal convention.
- Physical coverage in meters, documented relief amplitude and midpoint when available.
- Mapping method, orientation, intended surface class, inspection distance, and allowed variants.
- Dry base, substrate, coating, weathering masks, wet states, deterministic seed, and dependencies.

Keep source maps unchanged. Save processed derivatives separately and record their transforms. Verify reuse rights when acquiring assets; do not assume a reference photograph licenses texture extraction. If physical size or relief amplitude is undocumented, mark it as estimated, use a conservative provisional setting, and validate against recognizable features. Do not invent measurements.

Use a compact family of high-quality materials across many assemblies. Add local identity through geometry, masks, repairs, and regional variations rather than unique giant texture sets for every building.

## 2. Interpret PBR channels correctly

Separate material appearance from scene illumination. Do not bake directional shadows, neon reflections, highlights, or a photographic grade into base color. Keep AO distinct from broad illumination. [S5]

Use color interpretation for base-color and emission images; use data interpretation for roughness, metallic, normal, height, AO, and numerical masks. Inspect packed channels rather than guessing from the filename. [S6, S10]

Distinguish coating, exposed conductor, and corrosion. In a metal/roughness workflow, paint and rust behave as nonmetal surface layers; exposed metallic substrate needs its own response. Use masks to change the relevant channels together. [S5, S6]

Keep normal orientation and tangent basis correct. Verify the import route with a known bump and directional illumination. Convert a normal convention exactly once; do not automatically flip the green channel on every export. Keep all maps aligned under scale, offset, rotation, and cropping. When remapping tangent-space normals, preserve the correct vector basis. Do not rotate runoff direction or manufactured patterns randomly.

Treat height as physical relief with a declared scale and midpoint. Allocate displacement only where it improves silhouette or parallax enough to justify its cost. Avoid inflating relief to manufacture apparent detail.

## 3. Enforce physical texture scale

Define texture coverage in meters. Compute `texels_per_meter = texture_pixels / covered_length_m` for the relevant axis and UV span. For example, 2048 pixels across 2 meters gives 1024 texels per meter; this is an illustration, not a target. Preserve feature size when changing texture resolution. Smaller exported maps must not enlarge aggregate, tiles, scratches, or corrosion patches.

Choose resolution from actual screen coverage and memory cost. Inspect at intended output size and closest relevant distance. Do not assign 8K textures to every object by default. Use known-size checker patterns and representative measurements to verify scale and stretching. Inspect road surfaces at low angles and facade sides at oblique angles.

Use UVs for directional or designed patterns. Use world or object projection where appropriate, while preserving physical scale and preventing texture swimming after transforms. Verify triplanar normal blending when used.

## 4. Assemble materials in distinct layers

Use a reusable material family with:

1. A tileable base at physical scale.
2. Manufactured structure such as trims, joints, tiles, or panel divisions.
3. Broad regional variation that breaks large repetition.
4. Local history such as runoff, coating damage, repairs, deposits, and removed signage.
5. A separate current state such as dampness, wet film, or standing water.

Separate controls for color variation, roughness variation, relief, fading, dirt, coating damage, corrosion, and wetness. One global grunge slider cannot express these mechanisms.

Constrain variation by material and assembly. A clean replacement panel should retain its boundary; a continuous runoff path may cross several panels.

Initialize new layer seeds from project seed, persistent asset ID, and layer ID using a deterministic hash; persist the resulting seeds. Record generator versions separately. Avoid process-randomized language hashes. Preserve accepted seeds during unrelated edits and generator updates unless reseeding is an explicit change.

Inspect the largest visible material scales before adding micro-noise. Keep distinctive cracks and stains sparse enough that repeating them does not reveal the tile pattern.

## 5. Generate weathering from causes

Create inspectable masks such as `rain_exposure`, `shelter`, `runoff_source`, `splash_zone`, `moisture_retention`, `coating_damage`, `metal_exposure`, `repair_region`, and `sun_exposure_estimate`.

Use geometry, orientation, height, semantic regions, and local history to place effects. Curvature and AO are useful proxies; neither represents a complete weather simulation. Combine them with contextual masks. [S7]

Apply these rules as adjustable design hypotheses:

- Start runoff at a plausible source. Follow gravity and the receiving surface; account for ledges, drips, obstacles, and surface changes.
- Place splash near relevant ground and traffic exposure, with reduced coverage in protected regions.
- Tie corrosion to eligible substrate, coating failure, wet traps, fasteners, or an identified source above the receiving surface.
- Treat orange staining on concrete as deposition from a plausible source, not concrete becoming metal.
- Distribute fading through exposed areas and maintenance differences. Keep it separate from dirt and desaturation.
- Place biological growth where moisture, shelter, and the chosen references support it.
- Follow construction and repair boundaries for patches. Give newer repairs their own material state.
- Order layers by history: a repair can cover old dirt, while newer runoff can cross the repair.

Use noise to vary an established mechanism. Do not let noise invent every stain's location.

Represent consequential history as ordered semantic events: coating failure, an older deposit, panel replacement, then newer runoff. Retain each event's source/receiving region, anchor, seed, and channel effects. A repair can cover an earlier stain while a later flow crosses the repair. Use this ordering during local revisions so a replacement does not erase unrelated facade history. [Procedural contracts](procedural-contracts.md) describes the edit dependencies.

For visible runoff, identify source, receiving surface, ledge/drip transitions, and accumulation zones before generating a mask. Surface-flow research models interactions between water, deposited material, and receiving surfaces; borrow the causal structure without claiming that an authored mask implements a complete simulation. [S17]

Use real maintenance references to refine these rules. Hanshin's documentation of leakage through joints and corrosion near girder ends is a useful regional example. [S8]

## 6. Use surface-specific recipes

Treat these as starting recipes to validate against the selected references.

| Surface | Construct and layer | Reject or correct |
|---|---|---|
| Asphalt | Correct aggregate size, broad tonal variation, construction seams, local utility patches, separate markings, restrained surface polish | Oversized gravel, identical cracks every few meters, extreme displacement, uniform mirror finish |
| Cast concrete | Appropriate formwork pattern, joints, visible edge profile, limited tie holes where supported, runoff, local repairs | The same mold pattern on every structure, orange noise everywhere, chipped edges on every face |
| Painted steel | Coating, exposed substrate, eligible corrosion, localized fastener stains, different replacement ages | Rust shaded as polished metal, all edges stripped equally, corrosion on ineligible material |
| Galvanized or coated infrastructure | Appropriate coating identity, restrained dulling, joints and local damage, reference-specific corrosion | Treating every metal as rusted iron or applying arbitrary glitter |
| Ceramic facade tile | Stable module grid, plausible grout width and depth, subtle tile variation, occasional replacements, local deposits | Deep trenches between every tile, random orientation, giant tiles caused by wrong mapping |
| Painted render | Fine grain, coating coverage, broad exposure variation, small repairs, runoff and base-zone deposits | High-contrast noise on every scale, baked photographic shadows, unsupported structural cracks |
| Glass and frames | Separate glass, frame, seals and interior proxy; plausible reflection/transmission, limited local dirt | Flat white panes, repeated baked reflections, every window equally lit, glass floating outside its frame |
| Paving and curbs | Coherent modules, purposeful joints, correct ground contact, drain integration and local repairs | Floating covers, gaps at module boundaries, rubble-like relief across intact paving |
| Markings and signs | Separate graphic layer, proper mounting or contact, paint response, selective fading and wear | Floating paint, malformed text, identical damage stamps, unnecessary emission |
| Roofs and parapets | Edge thickness, coping, flashings where visible, drainage, protected and exposed material zones | Unsupported equipment, missing roof edges, gutters without outlets, dirt unrelated to drainage |

## 7. Build wetness as a separate state

Distinguish damp substrate, a thin water film, and standing water. Use material-specific responses rather than making all surfaces darker and glossier by the same amount. Wet porous surfaces require changes to their diffuse and specular appearance; metalness is not a wetness control. [S9]

Place puddles according to local low areas, drainage, slope, and weather assumptions. Keep sheltered road portions different from exposed ones unless leaks, wind, or traffic explain the wetness.

Preserve aggregate and material character in damp asphalt. Let a water surface smooth the appearance where actual standing water is intended. Keep puddle boundaries and thickness visually plausible at close range.

Expose separate wetness coverage, film response, puddle extent, and drying variation. Test dry and wet states using the same camera and controlled lighting.

Treat the result as a rendering approximation unless a separate fluid simulation has actually been implemented.

## 8. Validate lighting without hiding material defects

Create repeatable inspection lighting: neutral diffuse illumination for color and scale, grazing light for normals and relief, and the intended final lighting for integration. Lock exposure, white balance where applicable, display transform, resolution, and comparison settings within each setup. Record lighting changes as lighting changes.

Inspect essential surfaces before bloom, fog, heavy grading, and motion blur. Correct geometry or materials at their source when those effects hide defects.

For night scenes, preserve readable shape in darkness through plausible light placement and material response. Avoid uniformly illuminated facades or every window acting as an identical light box.

Use emissive signage with controlled surrounding illumination where needed by the renderer. Check small bright features and reflections in motion. Do not increase emission indefinitely to compensate for a lighting-system limitation.

Choose final presentation settings after the underlying scene survives neutral inspection. A final art direction may be stylized while the architecture and surface behavior remain coherent.

## 9. Preserve mapping and correlated variation

Record the coordinate space, mapping anchor ID, UV set, metric coverage, offset, rotation, normal basis, source hashes, mask dependencies, and generator version for each material layer. Retaining a random seed does not retain appearance when the projection frame or UV layout changes. Preserve these inputs during local edits and deliberately migrate masks when geometry requires remapping.

Choose object-local anchors for history that belongs to a building. Use world-dependent fields for exposure only when they should respond to relocation. A large-world origin change must preserve the geographic-to-local relationship and intended material coordinates. Explicitly decide whether moving a building preserves its stains or recomputes environmental exposure.

Correlate variation through district, building, facade region, assembly, and microdetail. Shared exposure and maintenance events should affect related surfaces together. Keep manufactured grids coherent and introduce exceptions through repairs, use, and replacement. Avoid assigning independent high-contrast random values to every panel and window.

Track bake dependencies including geometry, UVs, cage/projection, source maps, channel transforms, and output settings. Changing a dependency invalidates its derivatives. Changing export resolution must preserve physical coverage. Keep a local repair attached to its intended semantic region rather than an unstable vertex index.

## 10. Diagnose surface response on architectural geometry

Validate important materials on representative assemblies as well as simple swatches: low-angle asphalt, a tiled corner, coated steel with one local failure, and a window with frames and interior depth. These are project scenes to produce, not bundled demonstrations.

For flat-looking glazing, inspect the reflected environment, interior proxy, frame/reveal depth, normals, and transmission before changing roughness repeatedly. For oversized tile joints, inspect geometry and relief before reducing texture contrast. For dark surfaces, distinguish albedo, lighting, occlusion, exposure, and display transform with controlled substitutions.

Keep neutral and intended lighting setups active from early look development. Compare revisions within a setup; do not expect different display transforms or renderers to produce identical pixels. Record color-management settings as dependencies. See sources S5, S6, and S13.

Inspect thin highlights, normal detail, markings, and oblique patterns in motion at target resolution. A high-resolution still may conceal shimmer, moire, repeated strips, or streaming changes. Correct the responsible frequency, filtering, mapping, geometry, or rendering setting after identifying the cause.

## 11. Distinguish weathering mechanisms in Japanese references

Classify the observed effect before choosing its mask and material response. The following manufacturer references document mechanisms, not the condition of the user's building or universal aging timelines. A photograph may leave the cause ambiguous; keep competing interpretations when the distinction affects the model.

| Observation or hypothesis | Evidence and material decision |
|---|---|
| Faded or chalked coating | Nippon Paint distinguishes coating deterioration and chalking, where degraded binder leaves pigment at the surface. Keep fading, reduced gloss, powder-like appearance, and dirt as separate adjustable effects. Do not infer a building's age or repaint schedule from color alone. [S20] |
| Dirt under an overhang | Rain shelter also reduces rain washing. Nippon Steel Coated Sheet describes accumulation of salt and corrosive contaminants in sheltered areas. Separate wetting, washing, deposition and drying; a sheltered area is not automatically the cleanest or least corroded area. [S21] |
| Pale corrosion on coated sheet | The manufacturer documents white corrosion on some coated galvanized sheets, including apparently unbroken flat regions. Do not require a large exposed scratch for every corrosion effect or paint every metal defect orange. Select the substrate/coating family and actual appearance reference. [S22] |
| Pale mineral deposit on a cement-based component | LIXIL's cited product manual describes calcium-bearing material carried out by moisture and left as white deposits on a cement-based coping. This is distinct from chalked paint. Use the appropriate receiving material and water path; do not generalize this product-specific example to every white facade mark. [S23] |

For a visible patch, record the eligible substrate, coating state, moisture or contaminant source, transport/receiving geometry, apparent spatial scale, plausible event order, and confidence in the interpretation. These fields drive an authored material decision; they are not a corrosion-rate model.

Use regional documentation to make a reference family more specific, while deriving exact geometry, finish, and distribution from the selected place. A physically plausible weathering mechanism is not uniquely Japanese. Avoid substituting generic grime for local facade systems, sign mounting, parcel relationships, service layouts, and maintenance evidence.
