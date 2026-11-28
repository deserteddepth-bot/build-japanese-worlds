# Vehicle material research and texture production

Use this guide when a car must have a specific manufactured finish, convincing deterioration, visible repairs, or materials that remain coherent through damage and upgrades. It extends [materials-and-lookdev.md](materials-and-lookdev.md), which covers lighting comparisons and material transfer. Use [vehicle-condition-progression.md](vehicle-condition-progression.md) to connect appearance to part replacement, attachment and gameplay state, and [condition-runtime.md](condition-runtime.md) for shared engine state and material ownership.

The procedure below produces an evidence-backed material specification and tested assets for a particular project. The skill contains no captured automotive texture collection. A linked photograph, a generic rust texture or a manufacturer description does not by itself identify the user's vehicle material.

## Contents

1. Research a part and a condition
2. Establish substrate and coating construction
3. Diagnose the visible change
4. Acquire useful source material
5. Build and prove material specimens
6. Keep masks and mapping stable
7. Budget from actual game views
8. Verify transfer, motion and persistence
9. Primary sources

## 1. Research a part and a condition

Start with a named component and the question that changes its representation: whether a front fender is steel, aluminum or composite; whether a bumper is painted plastic; whether an engine cover is cast metal or molded plastic; whether a seat is leather, coated textile or another material. Do not search only for a broad category such as “realistic old car textures.”

Keep a research record for each consequential part or legitimately shared material system:

| Field | Required information |
|---|---|
| Identity and location | Vehicle/variant, component ID, exterior/interior face, material region and relevant condition stage |
| Construction | Substrate, manufacturing process, surface treatment, coating sequence and any repair history |
| Evidence | Source URL or supplied file, author/provider, date/version, exact image region or document section, and what it supports |
| Property basis | Observed, documented, measured, inferred or authored; uncertainty and incompatible alternatives |
| Appearance | Color family, gloss/roughness character, grain/flake direction and scale, edge behavior, characteristic damage |
| Mapping | Physical coverage, UV/rest frame, map interpretation, normal convention and stable layer ownership |
| Acquisition | Asset ID, license/permission, allowed output/redistribution, original files, hashes and derived files |
| Acceptance | Required camera/light/state, closest view, visible defect to resolve and target-renderer comparison |

Research in an order that reduces consequential uncertainty. First resolve vehicle identity and part construction from matching OEM repair information, parts descriptions or supplier data when available. Use coating manufacturers for the relevant finish and failure mechanism. Use photographs of the same component and condition for visual distribution. Use measured texture scans or captured references for appropriate surface detail. Treat a generic scan as a candidate detail source, not evidence that this part was manufactured that way.

A repair manual can establish that a particular component is aluminum while a vehicle photograph establishes the location of a scratch. Neither necessarily supplies calibrated shader values. A photographed gray patch might be bare substrate, primer, filler, dust, reflection or an earlier repair. Retain alternative hypotheses until construction, additional views or a controlled material comparison distinguishes them.

For a fictional vehicle, record coherent authored choices instead of implying an OEM identification. For example: “outer front fender authored as painted steel; bumper cover authored as painted thermoplastic; specific alloy and paint product unspecified.” This is sufficient to make different chip and corrosion treatments without inventing a real model's specifications.

## 2. Establish substrate and coating construction

Represent the surface as a construction history. A common automotive coating example includes pretreatment, electrocoat, primer, basecoat and clearcoat; BASF describes the different protective and appearance roles of these layers. Its example is evidence for that system, not a mandatory stack or universal thickness for every year, material, factory or repair. [MR1]

For each part, decide which layers are present and which can become visible. A shallow scratch can affect clearcoat while leaving color beneath it. A deeper chip may reveal primer or substrate. A replaced or refinished panel may have a different underlying sequence from the original body. Derive exposed regions from the selected failure depth; do not put every layer in a uniformly spaced colored outline around every chip.

| Material system | Resolve before shading | Condition treatment to preserve |
|---|---|---|
| Painted steel | Coating system, bare versus coated edges, original/repaired panels, seams and backside protection | Distinguish intact paint, exposed steel, corrosion product and deposits; use holes or torn edges when material is actually absent |
| Zinc-coated steel | Whether a metallic coating is documented and where it survives | Keep zinc-related surface change distinct from attack of the underlying steel; do not turn every exposed area instantly orange |
| Painted or bare aluminum | Actual finish, cast/formed/machined zones, coating and local exposure | Research oxide, pitting and staining for the part; do not assign steel-rust flakes to the aluminum substrate |
| Painted plastic | Plastic identity if available, paint/adhesion system, molded skin, tabs and backside | Scrapes can reveal polymer; cracks and broken tabs belong to geometry/attachment, not an orange corrosion mask |
| Unpainted plastic and rubber | Mold texture, separate compounds or pieces, contact and exposure zones | Preserve grain and local abrasion; match observed fading, cracking or polish without giving the whole part metallic reflection |
| Plated, polished, brushed or cast metal | Actual substrate and finish, machining/casting marks, grain direction | A worn coating and its underlying metal can have different responses; preserve process direction and local contact marks |
| Composite or coated textile | Resin/coating, fiber/weave scale, backing and construction | Do not expose a decorative weave everywhere merely because the assembly is called carbon fiber; reproduce supported tear or edge construction |
| Glazing, lamps and cabin finishes | Layer/film/proxy representation, seals, print, coating and visible back surfaces | Separate surface dirt, scratches, damaged glazing and missing pieces; retain correct interior and reflector construction |

Hydro describes aluminum's protective oxide layer and circumstances that can compromise it. That supports researching aluminum separately from steel; it does not determine the color or pitting pattern of an unidentified damaged part. [MR6] Tata Steel distinguishes protection of zinc-coated material from later corrosion of the steel substrate in its storage guidance. Use that distinction as a material question, not as a preset for road-weathered automotive sheet. [MR7] For plastic, 3M separates cosmetic damage, damage passing through the part and failed tabs; preserve those distinctions when researching visible fracture and repair construction. [MR5]

Treat seams and concealed faces as part of the construction. Decide where the reference shows seam sealer, underbody coating, cavity protection, backing material, mounting pads or bare interfaces. 3M's corrosion-protection resources distinguish visible and concealed protection, including cavities, undercoating and seams. These supply useful appearance research topics when a hanging panel exposes its backside. [MR4]

At game distance, most coating thickness is represented through surface response and masks. Add geometric lips or lifted flakes only where they have supported visible thickness, parallax or silhouette. Do not make the coating as thick as a body panel to force it to read.

## 3. Diagnose the visible change

Record what changed, where it started, what makes it spread, and whether it removes or deposits material. Separate the following causes before composing a weathering stack:

| Visible change | Evidence and causal question | Representation decision |
|---|---|---|
| Dirt, dust and dried mud | Where did material accumulate, drain, splash or get wiped away? | Deposited layer with its own color/roughness and local thickness; geometry for supported clumps |
| Wetness or fresh fluid | What is wet now, and which paths collect or shed liquid? | Temporary layer and local accumulation; keep it independent from permanent age and gameplay leak state |
| Fading or changed color | Is the source comparable in lighting; is the change pigment, coating, repair mismatch or contamination? | Adjust the supported appearance property without automatically removing paint or changing shape |
| Loss of gloss, fine abrasion or chalking hypothesis | Is there a surface film change, microdamage, residue or deeper defect? | Research close references; do not equate every matte patch with bare substrate |
| Clearcoat separation | Which interface lost adhesion, and does basecoat remain? | Distinct coat coverage/edge treatment and underlying color response |
| Paint flaking | Which paint layer separated from which underlying surface? | Explicit exposed-layer mask; larger lifted edges require suitable geometry if visible |
| Steel corrosion | Where is metal exposed or protection compromised; which seams retain moisture? | Separate oxide/deposit response, pits, coating lift and material loss |
| Plastic abrasion or fracture | Is it only a paint scrape, a gouge in polymer, a crack or a failed mount? | Separate paint loss, plastic geometry and attachment state |
| Fresh impact or scrape | Which contact path caused it, and which marks are new? | Directional crease/abrasion with newly exposed material; old dirt does not instantly regrow over the mark |
| Repair or replacement | Was a part cleaned, straightened, filled, patched, replaced, primed, refinished or blended? | Change only the affected properties and preserve the rest of the vehicle history |

PPG describes corrosion-associated paint disturbance around fittings, edges and seams; it separately identifies flaking as adhesion loss and clearcoat delamination as loss of adhesion to basecoat. Use these as separate defect hypotheses instead of one global “rust amount” control. [MR2, MR3, MR8] Its contamination guide also distinguishes deposits and staining from underlying substrate failure. [MR9]

Use a causal wear plan before procedural noise. Examples of authored causes include tire-thrown material on an arch liner, a door-edge contact mark, an exposed lower seam, hand contact on a steering-wheel rim, or heat-related finish variation near an exhaust component. Attach each to a source or mark it as an authored story. Curvature, ambient occlusion and noise can assist mask construction, but they do not establish how the damage happened.

Do not imply that washing repairs corrosion, that polishing restores missing substrate, or that repainting straightens a dent. These distinctions also control the game's repair transitions. A clean but bent panel and a straight but mismatched replacement are useful separate states.

## 4. Acquire useful source material

Prepare a small reference set before collecting a large texture folder:

1. A context view locating the part and its relation to surrounding parts.
2. A closer surface view with a credible scale cue.
3. An oblique or moving-light view showing roughness, grain, raised damage or clearcoat behavior.
4. A backside/edge or repair-process reference when exposure makes construction visible.
5. A comparable repaired or replacement example when that stage is required.

For each acquired texture, preserve the provider, original asset ID/URL, acquisition date, stated material and coverage, channel list, bit depth/encoding, displacement units and midpoint if supplied, normal convention, license text/version and permitted redistribution. Keep original files separate from cropped, tiled, recolored, rescaled, repacked or baked derivatives. Record the transformation and output hashes so the asset can be regenerated or replaced.

Separate a photograph used for visual reference from a texture licensed for distribution in a game. A publicly visible image is not automatically a redistributable texture. Verify the license for the exact download and retain required attribution with the asset manifest. Poly Haven states that its asset downloads are CC0; that is a property of those assets, not of every linked document, reference image or other provider. [MR10]

Inspect a candidate for the process it actually depicts. Rusted structural plate may have the wrong corrosion scale for thin automotive sheet. A large pebbled plastic scan may be inappropriate for an instrument panel. A fabric scan can have correct weave but the wrong thread size. Reject unsuitable sources before spending time recoloring them.

Use physical coverage from measured source data or a defensible calibration. Record uncertainty when only an approximate scale cue exists. Poly Haven's texture standards explicitly retain real-world coverage and displacement depth; use this as an example of useful acquisition metadata, not a requirement that every project source meets that provider's tolerance. [MR11]

When capturing permitted original references, retain an overview, a scale reference in the relevant plane, diffuse/color information and angled-light information separately. Control glare and exposure where feasible, preserve the source images, and record lighting/calibration limits. Do not derive calibrated roughness, metalness or depth from one arbitrary photograph. Photographic relighting removal and material fitting require their own verified method.

Before approving a source, compare it on a curved part specimen, a flat sample and the closest required in-game view. This detects baked shadows, glare, repeating landmarks, directional mismatch and implausible physical scale earlier than a full-car material pass.

## 5. Build and prove material specimens

Choose one representative panel with a crown, a folded edge, a panel boundary and an exposed backside. Build only the required specimen states: intact finish, shallow scratch, deeper chip, locally aged exposure, contamination and repair boundary. Use the actual chosen substrate. Make a separate painted-plastic specimen when the car uses it; a steel example does not prove plastic damage.

Establish the intact layer response first. A metallic-effect automotive paint contains a coating and effect pigments; its name is insufficient to set an entire shader's metallic input. For a conventional metal/roughness representation, distinguish nonmetal coating from exposed metal, and make any specialized flake approximation deliberate. Epic's material guide separates paint-covered regions from exposed metal. [MR12]

Keep coating and substrate detail independently controllable. Blender's Principled shader documents separate coat weight, roughness and normal inputs. Epic's clearcoat workflow can use a different normal beneath the coat when its supported option is enabled. These features allow different surface structures; their presence does not guarantee that the Blender and Unreal materials match. Use documentation for the installed renderer/material system. [MR13, MR14]

Assign each defect a primary channel effect and add secondary effects only when supported. A dust deposit can affect color and roughness without denting steel. A paint chip changes layer visibility; a gouge may additionally change normals or geometry. A crease belongs in shape at the scale it changes reflections or silhouette. Inspect each diagnostic output before combining layers.

Preserve a small specimen comparison record with source crops, physical feature size, mapping/UV basis, candidate material settings, lighting/camera settings, source and target captures, accepted differences and unresolved ambiguity. Accept the specimen before spreading a new material system across the car.

## 6. Keep masks and mapping stable

Define mask semantics independently from runtime channel packing. Useful separate source layers include material-region identity, coat coverage or removal depth, corrosion, old abrasion, fresh impact marks, dirt, wetness, repaired area, repaint/blend area and fixed identity marks. Not every project needs every layer, but one grayscale “condition” map must not silently stand for all of them.

Keep a layer dependency record: part ID, source mesh revision, UV set or rest-coordinate field, physical scale, seed, authored edits, bake parameters and runtime owner. Where seeded detail is appropriate, derive variation from stable vehicle/component/layer identities and a recorded generation version. Object order, collection order, frame number and session-specific IDs are unsuitable identities. Preserve deliberate asymmetry and reference-visible marks.

Decide how each mapping follows movement:

| Layer | Expected ownership |
|---|---|
| Manufacturing grain, paint and old damage | Stays with its material point on the part |
| Accepted historic dirt or runoff pattern | Baked/anchored to that part's stored history |
| Current world splash, impact or wetness | Authored or projected at the event, then stored in the chosen part/local representation when persistence is required |
| Replacement part finish | Belongs to the new part instance and its own history |
| Runtime decal or attachment label | Follows the correct surviving or detached part; has a defined fallback after topology changes |

A world-aligned material can slide visibly when a fender swings. A stable seed cannot prevent marks moving after UVs or bounding-box normalization change. Blender's Generated coordinates are based on the undeformed mesh bounding box; account for that dependency when editing source geometry or switching variants. [MR15] Retain explicit rest mapping or UVs where historical marks must remain fixed.

Preserve correspondence for deformed variants that share topology. If topology or UV layout changes, provide an explicit transfer/reprojection and inspect it before accepting the revision. Store material-region, UV and tangent dependencies separately from the shape revision so downstream evidence can be invalidated precisely.

For tangent-space normal baking, freeze the intended triangulation, smoothing/splits and UV basis for the relevant export, or rebake after changes. Verify smooth continuity across intended continuous surfaces and explicit separation at broken seams. Inspect mirrored UVs, negative scale, damaged edges, LODs and backside orientation. Blender requires the normal-map UV basis to match the image mapping and treats the image as data; verify the target normal convention with an asymmetric test and convert once. [MR16]

Pack masks only after their semantics are accepted. Record channel meaning, default values, sRGB/data interpretation, precision and compression. Check actual compressed mips for bleeding between primer, exposed metal and corrosion. Epic exposes color-space and normal-channel import controls; inspect their values instead of relying on texture names or automatic detection. [MR17]

## 7. Budget from actual game views

Choose detail from cockpit, chase, workshop, inspection and damage cameras, including the closest view of a detached part. Record target resolution, field of view, distance, render percentage, motion and intended hardware. Prioritize surfaces actually revealed by progression: an arch liner may become prominent in the initial wreck while it is mostly hidden after repair.

Separate three scale bands. Geometry carries silhouette, folded edges, large dents, holes and chunky deposits. Unique or appropriately placed masks carry identifiable scratches, panel mismatch and repair boundaries. Tileable or procedural detail carries supported fine grain, flake and microtexture. Avoid making every fine feature a unique high-resolution texture.

A useful preliminary estimate compares projected pixels with physical coverage. In an authored example, a 0.8 m patch occupying 600 screen pixels has about 750 screen pixels per meter along that visible direction. This is an estimate for that camera, not a universal texel-density requirement; projection, UV allocation, filtering, compression and oblique views still need inspection.

For each candidate budget, record the actual source resolution, UV coverage, streamed mip level, resident memory, material/texture samples, number of slots or draws, relevant shader cost and visible quality. Compare one lower-cost candidate in the same required view. Select the lower cost when the required reading survives; retain extra resolution only for an observed need.

Test multiple vehicles and damaged variants if the game can show them together. A material stack that is affordable on one intact car can be expensive when several independent damaged panels and decals remain visible. Check moving specular aliasing, normal sparkle, mask disappearance, texture loading delays and LOD transition changes.

Epic's texture-streaming diagnostics compare expected sampling scale and loaded resolution with actual use; the build can misinterpret nonstandard coordinate paths. Use available accuracy views and actual gameplay captures to check the chosen mapping. A large source image is not evidence that its highest mip is resident in the game. [MR18]

## 8. Verify transfer, motion and persistence

Prove the accepted panel, plastic, glass/cabin and engine-bay examples in the destination renderer before a full transfer. Record exporter/importer version, material-slot mapping, parent material and instance parameters, texture settings, selected normals/tangents, runtime overlays and which side owns each setting.

Inspect the same sources under neutral diffuse light, a broad highlight, a moving narrow highlight and intended game lighting. Then test actual camera/vehicle motion, wet and dry states where required, opening panels and a damaged/detached part. Keep exposure and grading controlled for diagnosis, then evaluate gameplay exposure behavior separately.

Use observations to choose the correction:

| Symptom | First check |
|---|---|
| Paint reads as hammered foil | Feature scale, normal amplitude, flake/coat model and highlight aliasing |
| Every surface has identical age | Mask ownership, material system and history, including concealed faces |
| Repaint matches in one view only | Lighting, viewing angle, effect-pigment model and supported color variation |
| Dirt slides during panel movement | Mapping frame and event-persistence ownership |
| Newly exposed region is black or hollow | Backside geometry, normals, material slots and missing receiving structure |
| Rust looks like orange paint | Substrate assignment, layer coverage, roughness/normal variation and material loss |
| Normal detail flips after export | Tangent basis, UV channel, mirror transform and single normal-convention conversion |
| Repaired car retains a former damage edge | Stale masks, decals, collision/mesh version or transition data |

For paint matching, compare adjacent parts from multiple directions and lighting conditions. PPG lists multiple causes of mismatch, including weathering, application and color variation with light, and recommends comparing test panels under different angles and lighting. Translate that into a controlled virtual comparison; do not claim measured paint equivalence from a screenshot. [MR19]

Make a scoped source edit and reimport into a candidate. Confirm material slots, accepted overrides, semantic masks, fixed identity marks and saved condition state remain bound to the correct component. Reopen the saved Blender and target assets to verify dependencies. A source-application render cannot establish the engine's compression, streaming or temporal behavior.

Record this work under V5, V7 and V8, with relevant damage/motion evidence under V6 and [soft-body-game.md](soft-body-game.md). Add project-specific evidence requirements where useful. The bundled evidence helper can check declared records and hashes; it does not identify substrates, assess texture licensing, measure photographic material fidelity or run an engine. Keep missing target observations unresolved.

## 9. Primary sources

Checked 2026-11-28. These sources establish the cited material distinctions and software features. The research records, specimen workflow, budget decisions and acceptance procedures are authored production guidance. Match software documentation to the installed version and material information to the actual part.

- **MR1:** BASF, [Car finish: higher gloss and fewer scratches](https://www.basf.com/gb/en/media/science-around-us/car-finish-higher-gloss-and-fewer-scratches), including the example automotive coating stack.
- **MR2:** PPG, [Corrosion](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/corrosion).
- **MR3:** PPG, [Flaking](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/flaking).
- **MR4:** 3M, [Collision repair corrosion protection](https://www.3m.com/3M/en_US/collision-repair-us/applications/corrosion-protection/).
- **MR5:** 3M, [Bumper and plastic repair](https://www.3m.com/3M/en_US/collision-repair-us/applications/bumper-and-plastic-repair/), useful for separate cosmetic, through-part and tab damage research.
- **MR6:** Hydro, [Expert insight: Malgorzata Chojak Halseid](https://www.hydro.com/us/global/media/stories-by-hydro/expert-insight-malgorzata-chojak-halseid/).
- **MR7:** Tata Steel, [RoofDek transport, handling and storage](https://www.tatasteeluk.com/sites/default/files/RoofDek%20manual%20Update.pdf), for the distinction between zinc-coating change and substrate corrosion in its stated conditions.
- **MR8:** PPG, [Delamination of clearcoat](https://www.ppg.com/en-AE/automotive-refinish/delamination-of-clearcoat).
- **MR9:** PPG, [Contamination](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/contamination).
- **MR10:** Poly Haven, [FAQ](https://docs.polyhaven.com/en/faq), for that provider's stated asset license.
- **MR11:** Poly Haven, [Texture requirements](https://docs.polyhaven.com/en/technical-standards/textures), for captured material scale and map metadata.
- **MR12:** Epic, [Physically based materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine).
- **MR13:** Blender, [Principled BSDF](https://docs.blender.org/manual/en/4.3/render/shader_nodes/shader/principled.html), with version-specific coat controls.
- **MR14:** Epic, [Using dual normals with clear coat](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-dual-normals-with-clear-coat-in-unreal-engine).
- **MR15:** Blender, [Texture Coordinate node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/texture_coordinate.html).
- **MR16:** Blender, [Normal Map node](https://docs.blender.org/manual/en/5.2/render/shader_nodes/displacement/normal_map.html).
- **MR17:** Epic, [Texture Asset Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine).
- **MR18:** Epic, [Building texture streaming data](https://dev.epicgames.com/documentation/en-us/unreal-engine/building-texture-streaming-data-in-unreal-engine).
- **MR19:** PPG, [Poor color match](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/poor-color-match).
