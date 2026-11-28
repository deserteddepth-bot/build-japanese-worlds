# Researching architectural materials and their condition

Use this guide when a prominent surface, unfamiliar construction system, deterioration mechanism, or repair needs stronger evidence than a generic texture recipe. Read the relevant family only. Apply [materials.md](materials.md) for map intake, physical scale, color interpretation, lighting, and stable mapping; use [architectural-condition-progression.md](architectural-condition-progression.md) when several conditions must represent the same building.

The source-supported mechanisms below constrain visual authoring. The proposed masks, layer names, research packets, and acceptance examples are production decisions, not measured aging laws or executable generators. These references do not supply texture assets, a conservation design, or a validated material library.

## Contents

1. Research the material system
2. Separate identity, alteration, deposits and weather
3. Choose a material-family recipe
4. Derive spatial masks from exposure and events
5. Use Japanese context without a generic age preset
6. Author stable Blender materials and masks
7. Carry the material system into Unreal
8. Accept the material decision with evidence
9. Integrate with the existing workflow
10. Primary sources and their boundaries

## 1. Research the material system before looking for grunge

Turn the visible feature into a specific question: “painted galvanized sheet at a sheltered canopy junction with white deposits” gives a useful search target. “Old Japanese metal” does not identify substrate, coating, manufacture, exposure, or maintenance.

For each consequential family, obtain the smallest evidence packet that resolves those decisions:

1. **Construction evidence:** an identified product, assembly drawing, original specification, owner record, or close photograph showing what the surface and its edges are made from.
2. **Appearance evidence:** one representative intact region and the requested worn or repaired region at a comparable scale. Prefer the same building or component; use a matched construction family when that is unavailable.
3. **Mechanism evidence:** a manufacturer, conservation body, infrastructure owner, or original research source that explains a consequential observed change. Record the section or figure, not merely the homepage.
4. **Asset evidence:** the actual texture maps or captured material selected for production, their license, physical coverage, channel meaning, and processing history. A reference photograph is not automatically a licensed texture source.
5. **Comparison evidence:** the reference crop and a target-camera crop of the resulting assembly. A shader on a sphere alone does not show a sill, coating edge, or runoff path.

Do not require five new acquisitions for a two-panel correction. Reuse applicable project evidence and obtain only the missing consequential item. If the exact coating or substrate cannot be established, keep the alternatives explicit and choose a reversible authored interpretation. A plausible interpretation is not identification.

Mark each conclusion as observed, documented for this system, inferred, or deliberately authored. A documented mechanism on another product supports a hypothesis, not a claim that the user's building has that defect. Record an alternative explanation where it would change geometry, material eligibility, or repair scope.

Useful research fields are material_family_id, assembly_ids, location_and_date, substrate, manufacture, finish_stack, observed_condition, proposed_mechanism, source_urls_and_sections, reference_crops, confidence_reason, physical_scale_basis, asset_license, and unresolved_decision. Add layer/mask dependencies to the existing material manifest; do not introduce a competing asset registry.

## 2. Keep identity, alteration, deposits, and present weather separate

| Record | What it describes | Example authoring consequence |
|---|---|---|
| Material identity | Substrate, manufacture, profile, grain, aggregate, joints, coating system | Repainting does not turn aluminum into steel or erase concrete formwork |
| Finish state | Intact paint, pigment fading, gloss change, chalking, cracking, peeling | Color, roughness, film coverage, and coating-edge relief have independent controls |
| Substrate alteration | Pitting, metal loss, broken concrete cover, wood loss, etched glass | Cleaning does not restore missing material or reverse an etched surface |
| Deposits | Dust, soot, transferred rust, salts, mineral runoff, adhesive residue | Receivers keep their own substrate identity; an orange stain on concrete remains nonmetal |
| Current moisture | Dampness, droplets, thin film, standing water, condensation | A rain toggle changes the present wet state without changing the building's history |
| Intervention | Cleaning, preparation, local patch, replacement, repaint, seal renewal | A bounded event affects selected layers and regions in a defined order |
| Use and operation | Tenant, occupancy, shutters, room lights, functioning services | A clean facade can enclose a vacant room; a worn facade can remain occupied |

Use a stack of semantic layers instead of deriving all outputs from a single grunge image. In metal/roughness shading, ordinary paint and rust represent nonmetal surface layers, while visible bare metal uses conductor response. Adobe explicitly distinguishes iron from rust; Epic distinguishes painted regions from exposed metal. Antialiasing or subpixel mixtures can contain intermediate values without making the whole building “partly metallic.” [M12, M13]

Do not infer roughness, relief depth, coating thickness, or an aging time from color alone. Record an estimate where a measurement is unavailable, and validate it under neutral and grazing illumination. Keep texture feature size fixed when changing texture resolution.

## 3. Select a family-specific research recipe

### 3.1 Painted steel and other coated ferrous components

**Find:** the substrate and coating type; an intact edge or concealed face; a failed area near the relevant fastener, cut, joint, wet trap, or abrasion source; and a repair example using the same component family. Search by the component and mechanism, such as “painted steel canopy coating blistering repair,” then narrow to its manufacturer or owner.

Nippon Paint describes gloss/color change, chalking, cracking, and peeling as distinct coating changes. Chalking involves degraded binder and pigment at the surface; it is not simply a pale dirt layer. Its guidance also distinguishes an appearance change from loss of protective function, and says progression depends on exposure and construction conditions. Do not convert that qualitative sequence into a universal number of years. [M1, M2]

For the digital material, keep coating coverage, coating roughness, pigment change, chalking, bare-metal exposure, rust products, deposited dirt, and wetness separate. Give ferrous corrosion an eligible substrate and plausible history. The Canadian Conservation Institute documents several iron corrosion colors and distinguishes adherent older surfaces from active orange corrosion and pitting; a single saturated orange noise texture is a poor default. Its object-conservation examples do not establish facade corrosion rates. [M3]

Make coating failure follow a recorded event or assembly condition. Curvature can help soften a hand-authored edge-damage mask, but cannot justify stripping every convex edge equally. Give intact sheltered faces and newly installed fasteners their own evidence-backed states.

**Repair consequence:** coating preparation and repainting can change the visible finish within a work boundary. Pits, perforation, bent sheet, failed brackets, and lost sections require a separate retained, filled, repaired, or replaced decision. A new finish does not by itself produce a new mesh.

**Acceptance:** the selected failure reads at the intended distance; coat and exposed metal respond differently; the mask remains attached after an unrelated edit; and a repair changes the requested region while adjacent untreated history remains.

### 3.2 Galvanized and aluminum-zinc coated steel

**Find:** whether the item is hot-dip galvanized steel, coated sheet, aluminum-zinc alloy coated sheet, painted coated sheet, or another product. Collect its manufacturer's installed-weathering example, not only a fresh showroom swatch. Do not assume all silver sheet is the same material.

The American Galvanizers Association describes wet storage stain as white/gray products associated particularly with retained moisture and restricted airflow on newly galvanized items. That example should not become a universal white coating on every installed roof. Its inspection guidance also distinguishes transferred rust contamination from corrosion of exposed base steel. [M4, M5]

Nippon Steel Coated Sheet reports white corrosion on particular painted coated-sheet field samples, including areas without an obvious large scratch. Record that product-specific mechanism separately from the galvanized-storage example. The same manufacturer explains that under eaves, reduced rain washing can allow contaminants to accumulate. Shelter, wetting, washing, retention, and drying therefore need separate masks. [M6, M7]

Model the actual stack: steel substrate, metallic coating where present, paint where present, corrosion/deposits, and moisture. A red streak arriving from a rusty fitting is a receiving-surface deposit unless evidence identifies local steel corrosion. Do not automatically reveal iron at every chipped paint pixel when an intermediate metallic coating remains.

**Repair consequence:** local coating repair, replacement sheet, and cleaning are different events. Preserve panel pitch, folded edges, fixings, and cut interfaces when changing the finish. Use a new component revision when the sheet is actually replaced.

**Acceptance:** the original coating family is still readable; white deposits and red-rust eligibility agree with the chosen source; water paths connect across seams where intended; replacement boundaries do not dissolve into arbitrary noise.

### 3.3 Aluminum, anodized aluminum, and painted aluminum

**Find:** alloy/product and finish if available; a cut edge, fitting, or manufacturer section; the intact finish; and a comparable deterioration example. Decide whether the observed pale mark is a deposit, finish damage, or aluminum corrosion before designing the mask.

Hydro describes aluminum's protective oxide and mechanisms including pitting and galvanic corrosion under particular exposure/contact conditions. The Canadian Conservation Institute illustrates pale powdery aluminum corrosion and pitting associated with contamination and moisture. These mechanisms do not make all aluminum uniformly white, and do not justify iron-colored rust on an aluminum frame. [M3, M8]

Keep the thin stable surface, an anodized or painted finish, local pitting, deposited dirt, and foreign rust stains distinct. For dissimilar-metal contacts, record the actual contact pair and moisture hypothesis; the mere presence of a bolt does not prove a corrosion patch.

**Repair consequence:** cleaning removes the selected deposit; refinishing changes the selected finish; severe damage or a changed profile needs a replacement decision. Replacing a frame can also alter seals, glazing contacts, fasteners, and wall returns. Account for those interfaces.

**Acceptance:** fresh, retained, and repaired parts remain the same identified metal family; pitting is at plausible scale; external rust transfer has an identifiable source or remains explicitly uncertain.

### 3.4 Concrete and cementitious surfaces

**Find:** cast-in-place versus precast construction, formwork or finishing evidence, aggregate scale, joints, reinforcement evidence where visible, drainage, and a matched repair photograph. Do not assign visible reinforcing bars merely because a wall is grey.

NPS describes reinforcement corrosion causing expansive forces, cracking, and spalling of concrete cover; rust staining can accompany this. Its repair guidance emphasizes the original material's aggregate, texture, finish, and construction joints. These are useful visual distinctions; a photograph cannot establish the underlying structural diagnosis. [M9]

Separate the cement/aggregate surface from paint, mineral deposits, dirt, moisture, and transferred rust. For an authored reinforcement-related spall, decide the cover volume removed, exposed aggregate, cavity depth, any justified reinforcing steel, and the connection to nearby cracking. For a superficial stain, keep the receiving geometry intact. Never turn the whole concrete material metallic to obtain an orange mark.

**Repair consequence:** define a patch region and its construction boundary; restore the removed volume when the scenario includes that repair; choose the patch finish from the relevant technique and references. Keep a subtle mismatch only when justified. A good matching repair need not be a bright rectangle, and a repaint need not erase unfilled broken edges.

**Acceptance:** a grazing or oblique view distinguishes deposit from missing volume; aggregate and formwork remain at the correct scale; a patch follows its recorded extent; retained cracks and replaced areas agree with the stated event order.

### 3.5 Painted render, plaster, and stucco

**Find:** the actual wall system and finish, rather than treating every rendered wall as concrete. Establish coat thickness only where evidence permits, and whether the backing is masonry, board, lath, or another assembly. Obtain intact, failed, and repaired examples from a matching system.

NPS's stucco guidance relates deterioration to water entry at roofs, openings, drainage, ground conditions, and other junctions, and describes loss of bond and missing layers. It also discusses matching the original composition, color, and texture. These U.S. historic-stucco examples explain mechanisms; they are not specifications for Japanese cement render, earthen plaster, or modern facade panels. [M10]

Author separate paint loss, fine surface checking, render cracking, detached/missing render, deposits, and dampness. A shallow paint flake should not reveal a thick rubble cavity. A render loss should expose the documented backing, not a default reinforcing cage.

**Repair consequence:** a local render patch changes the affected substrate surface and finish; a whole-elevation repaint changes a different scope. If the scenario claims the leakage was repaired, update its source or leave an explicit reason for continuing moisture. Old residue can remain after a leak is fixed.

**Acceptance:** the exposed cross-section is credible for the chosen construction family, the texture scale matches the reference, and the repaired region preserves window, sill, flashing, and ground interfaces.

### 3.6 Wood and timber assemblies

**Find:** species where supportable, cut and board orientation, surface preparation, coating or stain, end-grain locations, joint exposure, and the actual mechanism visible in the reference. Keep a provisional species when only the overall visual family is known.

The USDA Forest Products Laboratory describes interactions among wood anatomy, finish, sunlight, moisture, and weathering. It distinguishes surface weathering from decay and discusses grain, checks, coating performance, and exposure. Its North American material examples do not prescribe Japanese species, regional carpentry, or a universal greying timeline. [M11]

Map grain along each board or member, with appropriate end grain where exposed. Keep coating loss, faded/grey weathered surface, raised grain, checking, biological discoloration, and wood loss separate. Grey timber alone does not establish rot; a fresh-looking finish does not prove sound concealed wood.

**Repair consequence:** retained weathered boards preserve their grain and local history. A replaced board has a new resource revision and may differ in tone or machining; a splice needs an authored joint and contact, not a rectangular albedo stamp. Refinish only the documented region, and retain relevant joinery.

**Acceptance:** grain direction survives edits, end grain and board boundaries agree with geometry, new wood does not inherit the removed board's unique cracks, and retained adjacent boards do not get reseeded.

### 3.7 Glass, frames, and seals

**Find:** glazing type and finish where possible, actual reflection context, pane/frame/reveal sections, surface dirt examples, and the location of any misting. Separate outer-face deposit, surface damage, and moisture within a glazing unit.

Pilkington documents abrasion and chemical attack, including streaking associated with alkaline runoff from concrete or masonry. These can leave damage distinct from removable dirt. Its window guidance distinguishes external condensation from misting between panes in an insulating unit. Use those distinctions to select the authored state; do not infer one from a vague cloudy photograph. [M14, M15]

Keep pane geometry, transparency/reflection, grime, droplets, persistent etching, frame condition, seals, and interior use separate. Match broken-glass representation to evidence for the glazing type and damage scenario. An abandoned room need not have a broken pane; an unlit pane still reflects its surroundings.

**Repair consequence:** washing changes deposits; weather changes condensation; replacing a damaged pane changes pane identity and removes its intrinsic damage. Retained frames, seals, scratches, and reveal dirt stay unless the repair scope includes them. A frame replacement must maintain its opening and assembly interfaces.

**Acceptance:** an oblique view preserves pane position and room depth; reflection comes from the scene; a cleaned pane does not silently lose an authored chip or etched surface; renewed seals do not require an unrelated change to room lighting.

### 3.8 Other visible families

For ceramic tile, masonry, roofing membranes, asphalt, paving, sealants, plastics, graphics, or stone, apply the same intake method before inventing a new aging rule. Begin with the actual product/assembly and its manufacturer or infrastructure-owner maintenance documentation.

| Family | Resolve before authoring | Common representation decision |
|---|---|---|
| Ceramic tile or glazed cladding | Glaze versus body, module, grout, attachment, deposit versus cracked/missing unit | A missing unit needs backing and depth where visible; a dirty glaze may need only a surface layer |
| Stone or brick masonry | Material, bedding/joint system, finish, water path, actual discoloration cause | Distinguish deposited staining, joint loss, and unit loss; do not reuse a concrete spall preset |
| Asphalt or paving | Aggregate/module scale, placement seams, patch boundaries, drain level, use | Decide whether a patch is flush, recessed, raised, or broken from the reference; use geometry where the route reveals it |
| Sealants and gaskets | Joint width, profile, movement context, attachment, repair extent | A missing or detached seal may change contact and light leakage; roughness alone cannot close the joint |
| Roofing and flashings | Material stack, laps, terminations, outlet, ponding evidence | Preserve water-shedding geometry when changing color, dirt, or repair age |
| Signs and applied graphics | Substrate, print/paint/film, mounting, removal history, text | Distinguish pigment fading, lifted film, missing sign hardware, and the protected patch underneath |

These rows are research questions and modeling choices. They intentionally do not declare a shared chemical mechanism or fixed decay schedule.

## 4. Derive spatial masks from exposure and ordered events

Record a cause, source, receiver, material eligibility, placement scale, and event order for each prominent mark. Keep rain_wetting, rain_washing, shelter, sun_exposure_estimate, splash, moisture_retention, contamination, mechanical_contact, repair_region, and present_wetness independently inspectable. Use only the fields useful to the task.

Rain exposure is not a single dirt control. A sheltered panel may receive less direct water yet retain contaminants; a runoff strip may be repeatedly washed while its edges accumulate deposits. Product-specific evidence should decide the proposed effect. Sun exposure depends on orientation, surrounding shade, and chosen history, rather than independent bright spots on every panel. [M7]

Use a semantic event order: original finish → localized failure → older deposits → repaired region → later deposits → present weather. A later repaint can cover a prior stain inside its work boundary; newer runoff can cross old and new paint. Replacing a gutter changes the future runoff source but does not automatically erase an older stain below it.

Introduce noise only within these constraints. Keep a shared building event or facade exposure field, then permit lower-amplitude assembly and surface variation. A district-wide flood, road resurfacing, or coordinated repaint should produce related evidence where the scene brief includes it; independent random masks should not erase that history.

## 5. Use local Japanese evidence without turning location into a wear preset

Select a particular place, period, season, building use, and construction family. Use the supplied building photographs first. Supplement them with municipal or owner records, manufacturer details for the observed products, and climate data for the relevant locality where climate changes a consequential decision.

JMA publishes station-based climate normals; use an identified station and period rather than treating Japan as one weather condition. These summaries do not measure a particular wall's wetting, shade, coastal salt exposure, or maintenance. Keep that distinction in the exposure record. [M16]

Useful searches combine the place/product with the mechanism: 外壁 塗膜 劣化 (exterior-wall coating deterioration), めっき鋼板 白錆 (coated steel sheet white corrosion), コンクリート 補修 (concrete repair), or 雨漏り (rain leakage). Open the original source, verify the technical meaning, and retain the Japanese product or condition term when a translation would obscure it. Search terms guide retrieval; they are not evidence.

Derive local identity from actual facade systems, parcel geometry, joint/module sizes, opening profiles, services, roofs, signage, and repair practice. Do not add orange rust, ivy, neon, or extreme neglect as a regional default. A maintained building, a patched working building, and an empty recently refurbished building can all belong to the same neighborhood.

## 6. Author stable Blender materials and masks

Use reusable material families with a small number of meaningful controls. For opaque coatings, build the substrate/coat/corrosion/deposit stack explicitly; the Principled BSDF Coat input describes an optical upper layer and is not a universal substitute for thick opaque architectural paint. Use the installed Blender documentation for the actual shader sockets and supported behavior. [M17]

Store UV-set identity, metric coverage, projection anchor, transform, source-map hashes, mask revision, and generator version beside every consequential local layer. Blender documents that Generated coordinates span the non-deformed mesh bounding box and that Object coordinates can use another object such as an Empty. Consequently, a dimension or bounding-box change can alter texture scale under a normalized projection. For construction changes, preserve a metric anchor or deliberately reproject and review. [M18]

Keep unique cracks and repairs on a persistent semantic region or retained mapping, not transient polygon order. A replacement region should deliberately reset or transfer its relevant history. Sharing a base tileable texture does not require sharing every editable mask.

Before making a local change, inspect actual data-block ownership through materials, nested node groups, images, and anchors. Blender supports shared data-blocks and single-user copies; copying one material is not a blanket guarantee that all referenced resources are independent. Fork only the mutable branch that must differ, then verify protected users. [M19]

Bake supported export channels with the selected geometry, UV set, projection/cage, normal basis, padding, and source revision recorded. The Cycles baking documentation distinguishes surface-color contributions from direct/indirect light and documents normal spaces and margins. Inspect seams and lower mip behavior; do not bake the beauty render into a base-color map merely to preserve a flattering view. [M20]

## 7. Carry the material system into Unreal deliberately

Use [unreal-worldbuilding.md](unreal-worldbuilding.md) for the project pilot and final route, and [condition-runtime.md](condition-runtime.md) for shared variant application, per-instance ownership, persistent versus transient state, save/load, and reimport mechanics. Assign Blender/source ownership to geometry, UVs, and approved source masks; assign Unreal ownership to approved parent materials, instance overrides, lighting, and engine dressing according to the project's established contract. Record a deliberate exception when ownership differs.

Create parent materials by coherent material family. Expose material and condition parameters that are actually needed. Use instance constants for authored static variants and a separately implemented dynamic instance workflow where runtime changes are requested. Static parameters create shader permutations; do not generate a unique static-switch combination for every wall. Material instances do not automatically provide event history, independent per-building state, or save/load behavior. [M21]

Preserve slot names, asset paths, parent relationships, texture overrides, and decal ownership through a representative source revision and reimport. Epic's FBX guidance documents limited automatic material transfer; observe the selected importer rather than assuming a Blender graph survives. A successful mesh import does not demonstrate the repair's channel order or masking. [M22]

Inspect color/data settings, compression, packed channels, normal convention, mips, and screen-scale feature size in the engine. Epic's Texture Asset Editor exposes these controls. Verify an asymmetric normal feature and do not apply an untested green-channel conversion twice. [M23]

Decals can alter received material attributes; they do not supply missing wall volume, contact, or exposed reinforcement. Check the project's decal path, receivers, overlap, bounds, angle behavior, and visibility on adjacent glass or hardware. Use fitted mesh details or real geometry when the feature changes silhouette or parallax. [M24]

Measure the actual cost of the selected texture sets, parent materials, variants, decals, and foliage at the target route. Sharing textures, using instances, or enabling a renderer feature is a strategy to test, not proof of acceptable performance. Retain the tested engine version, platform, settings, camera, streaming state, and capture; keep missing engine evidence unresolved.

## 8. Accept the material decision with proportional evidence

A useful result states: what the material is believed to be; which observation or source supports it; which part is authored; how the mechanism changes channels or geometry; and what comparable images establish. Avoid reporting only map resolution, layer count, or a slider value.

For a new family, verify one representative assembly under neutral and intended lighting, with an oblique or grazing view when relief matters. For a local correction, compare the requested region and a protected neighboring region. For condition variants, hold the camera, lighting, weather, and occupancy fixed for the first comparison, then test independently requested state changes.

Record missing evidence precisely: “substrate inferred from matching product detail,” “relief depth estimated,” or “engine mip response not observed” is useful. Calling a source-documented recipe photoreal or engine-ready without executing the relevant comparison is not.

## 9. Integration with the existing workflow

| Existing point | Apply this guide when |
|---|---|
| SKILL.md outcome/reference analysis | A material identity or condition claim is consequential and uncertain |
| materials.md §§1, 5, 6, 11 | Admitting a new family, explaining a prominent defect, or choosing its layered response |
| urban-detail.md §§5, 7, 8 | Linking repairs to shared history, water/services, and plant supports |
| architectural-condition-progression.md | Turning a researched family into linked worn, maintained, and refurbished variants |
| condition-runtime.md | Applying condition variants while preserving instance state, mappings, save/load, and reimport ownership |
| unreal-worldbuilding.md §§4–5 | Translating channels, masks, and repair layers into the target material system |
| verification.md acceptance and dependencies | Binding observed appearance to sources, mapping, resource ownership, and current revision |

These are reading and evidence integration points. Existing scripts acquire no additional schemas or material-authoring capabilities from this guide.

## Primary sources

Sources checked on 2026-11-28. Open the installed application's matching documentation version before implementation. A manufacturer source establishes its described product behavior; it does not independently identify the user's material. Conservation guidance supplies mechanism and representation evidence here, not a construction specification.

| ID | Primary source | Scope used here |
|---|---|---|
| M1 | [Nippon Paint: coating deterioration](https://www.nipponpaint.co.jp/nippelab/beginner/deterioration/) | Gloss/color changes, chalking, cracking, peeling |
| M2 | [Nippon Paint: expected service life](https://www.nipponpaint.co.jp/nippelab/term/132/) | Appearance versus protection; dependence on exposure and conditions |
| M3 | [Canadian Conservation Institute: caring for metal objects](https://www.canada.ca/en/conservation-institute/services/preventive-conservation/guidelines-collections/metal-objects.html) | Distinct aluminum and ferrous corrosion appearances; object-conservation context |
| M4 | [American Galvanizers Association: wet storage stain](https://galvanizeit.org/knowledgebase/article/wet-storage-stain) | Moisture/airflow conditions and white/gray galvanized deposits |
| M5 | [American Galvanizers Association: evaluating rust on galvanized steel](https://galvanizeit.org/about-aga/news/article/evaluating-rust-on-hot-dip-galvanized-steel) | Wet storage products, rust transfer, exposed-base-steel rust |
| M6 | [Nippon Steel Coated Sheet: why the metallic coating matters](https://www.niscs.nipponsteel.com/column/column02.html) | Product-specific field example of under-film white corrosion |
| M7 | [Nippon Steel Coated Sheet: maintenance](https://www.niscs.nipponsteel.com/products/kohan/maintenance.html) | Sheltered regions and reduced rain washing |
| M8 | [Hydro: coping with corrosion](https://www.shapesbyhydro.com/en/knowledge/coping-with-corrosion/) | Aluminum oxide, pitting, and galvanic/contact context; HVAC examples |
| M9 | [NPS Preservation Brief 15: historic concrete](https://www.nps.gov/orgs/1739/upload/preservation-brief-15-concrete.pdf) | Reinforcement-related cracking/spalling and visual matching of repair |
| M10 | [NPS Preservation Brief 22: historic stucco](https://www.nps.gov/orgs/1739/upload/preservation-brief-22-stucco.pdf) | Water paths, layer loss, original finish and repair compatibility |
| M11 | [USDA Forest Products Laboratory: Finishing Wood, chapter 16, 2021](https://research.fs.usda.gov/treesearch/62269) and [chapter PDF](https://www.fpl.fs.usda.gov/documnts/fplgtr/fplgtr282/chapter_16_fpl_gtr282.pdf) | Wood/finish/exposure interaction and separation of weathering from decay |
| M12 | [Adobe: OpenPBR overview](https://experienceleague.adobe.com/en/docs/substance-3d/general-knowledge/openpbr/openpbr-overview) | Metal versus rust and layered optical response |
| M13 | [Epic: physically based materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) | Paint versus exposed metal; material input meanings |
| M14 | [Pilkington: durability of glass](https://www.pilkington.com/en/us/architects-page/glass-information/functions-of-glass/durability-of-glass) | Abrasion, deposits, and alkaline attack |
| M15 | [Pilkington: window FAQs](https://www.pilkington.com/en/gbl/architectural-and-technical-glass/glass-applications/window/window-faqs) | Exterior condensation versus between-pane misting |
| M16 | [JMA: tables of climatological normals](https://www.data.jma.go.jp/stats/data/en/normal/normal.html) | Station and period-specific climate context |
| M17 | [Blender: Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) | Base response and optical coat controls |
| M18 | [Blender: Texture Coordinate node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/texture_coordinate.html) | Generated, UV, and anchored Object coordinate behavior |
| M19 | [Blender: data-blocks](https://docs.blender.org/manual/en/latest/files/data_blocks.html) | Shared resources and single-user copying |
| M20 | [Blender: Cycles render baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) | Bake contribution, normal space, cage, and margin controls |
| M21 | [Epic: material instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine) | Parameter inheritance, static/dynamic instances, shader permutations |
| M22 | [Epic: FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine) | Material-transfer limits and import verification |
| M23 | [Epic: Texture Asset Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine) | Color/data, compression, channel, normal, and mip inspection |
| M24 | [Epic: decal materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/decal-materials-in-unreal-engine) | Projected attributes, receiver control, overlap and platform behavior |
