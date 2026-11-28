# Coherent architectural condition and refurbishment variants

Use this guide when the same building or district must appear abandoned, worn, maintained, partially repaired, or refurbished, or when a local repair must preserve its surrounding history. Apply [material-research.md](material-research.md) for the material mechanism, [materials.md](materials.md) for channels and mapping, and [urban-detail.md](urban-detail.md) for inhabited rooms, services, and vegetation.

Represent each condition as the result of scoped events acting on the same architectural identity. Preserve recognizable massing, construction, interfaces, and retained surface history. The workflow below authors editable variants; it does not implement accelerated chemical aging, structural deterioration, live demolition, or a repair simulation.

## Contents

1. Preserve the building's identity
2. Separate condition records
3. Author useful stages
4. Record bounded intervention events
5. Choose geometry changes
6. Make repairs specific to the material
7. Preserve plant-removal traces
8. Coordinate building and block histories
9. Preserve mapping and ownership
10. Verify a small progression
11. Traceable examples
12. Integration and primary sources

## 1. Establish what must remain the same building

Record the building's persistent identity and the accepted geometry baseline before creating variants. Identify the defining massing, bay rhythm, openings, roof profile, facade material family, parcel and road relationships, entry sequence, and distinctive retained features. Lock the comparison cameras and record which dimensions or details the user permits to change.

Keep a logical region identity distinct from its physical component revisions. An opening can retain its opening_id while an old pane is replaced by a new pane_id. A downpipe route can keep its service_role while one pipe segment receives a new resource revision. This distinction prevents the new component from accidentally inheriting the removed component's cracks or unique stains.

Preserve construction interfaces explicitly: host faces and attachment frames, supported spans, flashing laps, sill returns, roof drainage, penetrations, seals, ground contacts, interior boundaries, road clearance, and relevant collision. A clean version with floating replacement windows is incomplete even if its material looks convincing.

For an actual historical reconstruction, distinguish preservation of the current building, refurbishment for continued use, and restoration to an evidenced earlier date. NPS treatment guidance separates these goals and emphasizes retaining distinctive features and documenting replacement. Borrow that discipline for visual authoring without claiming compliance with a conservation standard. An invented earlier facade remains an authored interpretation. [P1]

## 2. Define condition as several independent records

| State group | Useful values or descriptions | Keep independent from |
|---|---|---|
| Envelope and geometry | Intact; localized broken edge; missing pane; failed cladding; authored stabilized or repaired assembly | Surface dirt and color |
| Substrate | Unaltered; local pitting; actual material loss; retained or repaired alteration | Paint age |
| Finish | Intact; faded/chalked; local peeling; prepared; patch-coated; repainted | Occupancy |
| Deposits | Cleaned area; older runoff; current dust; mineral stain; adhesive or plant attachment trace | Missing volume |
| Present weather | Dry; damp; wet film; puddles; seasonal condensation | Permanent age or repair state |
| Attached systems | Retained; disconnected; temporarily removed; renewed; modified routing | Whole-building “newness” |
| Vegetation | Supported maintained growth; unmanaged patch; removed growth with traces; repaired host | Automatic structural failure |
| Use | Active tenancy; intermittent use; temporarily vacant; abandoned; new use | Facade health |
| Interior operation | Lights, curtains, furnishings, shutters, visible services, time of day | Surface roughness |

Do not expose “age” as a master parameter that silently changes all of these. A high-level condition selector may select an authored bundle of records, but every consequence must remain inspectable and individually revisable. Present weather should remain a separate control unless a specific historical event includes it.

Define only the axes needed for the requested scope. A repaint needs coating, region, ownership, and comparison evidence; it does not require a complete building lifecycle model. Keep richer building history, room occupancy, exposure, and present weather in project records. Map supported component labels and operations into an available condition planner through its actual documented schema; this table does not add fields or capabilities to that helper.

## 3. Author useful stages without imposing a universal chronology

The following are example briefs to adapt. Their labels do not establish elapsed years, engineering condition, a mandatory progression, or a window-light ratio.

| Variant | Shared identity retained | Surface and component decisions | Use and planting decisions |
|---|---|---|---|
| Worn and functioning | Massing, openings, services and circulation | Restrained exposure differences, local coating damage, prior repairs and mixed replacement ages | Active rooms and maintained access; vegetation only where supported |
| Neglected or abandoned | Original recognizable building, except specified losses | Selected unaddressed water path, deposits, damage, missing or disconnected items justified by the brief | Vacancy/abandonment recorded separately; growth originates at plausible soil/support locations |
| Stabilized or cleaned | Same retained structure and documented damage | Removed loose dressing, cleaned selected deposits, temporary protection or repair where authored | Access and plant clearance can improve while finish wear remains |
| Partially repaired | Unaffected assemblies and history | Particular leak source corrected, local volume restored, one pane/panel replaced, selected surfaces prepared or refinished | A working tenant or room can reopen while other areas remain vacant |
| Maintained | Older identity and retained craftsmanship | Functioning drainage, bounded repairs, cleaned usable surfaces, mixed older/newer finishes | Consistent use and maintenance appropriate to the scene |
| Refurbished | Agreed defining architecture and interfaces | Completed scoped repairs/replacements and chosen new finish, with retained history outside those scopes | Occupancy, lighting and landscaping follow their own requested update |

“Refurbished” need not mean every fastener, pipe, pane, or surface is new. “Abandoned” need not mean collapse, shattered glazing, or total vegetation coverage. Match the selected references and scope. Treat deliberately derelict or stylized outcomes as authored art direction.

If the user requests a transition sequence, decide whether intermediate construction work must be visible. A static before/after pair can use staged mesh variants. A continuous shot may need temporary missing parts, exposed preparation, a plausible assembly order, and transition behavior. Implement that added scope only when requested.

## 4. Store interventions as bounded events

Each consequential event should identify its target, cause, scope, dependencies, and result:

| Field | Record |
|---|---|
| event_id and order | Stable identity and relative sequence; calendar date only when evidenced or authored |
| source_variant | Exact accepted base and relevant resource revisions |
| target_regions/components | Persistent IDs; local work boundary; eligible material layers |
| operation | Clean, remove deposit, prepare coat, patch volume, replace component, repaint, repair drainage, remove planting, reoccupy |
| cause addressed | Leak, contact, failed coating, missing item, tenant change, or explicit artistic choice |
| retained state | Geometry, masks, unique marks, attachments, use, and neighboring resources to preserve |
| result | Geometry/material/attachment/operation change and component identity mapping |
| residual evidence | Untouched stain, repaired hole, old outline, retained pit, fresh joint, or deliberately matched finish |
| dependencies | Geometry, UV/mapping, masks, textures, shared groups, lights, exports, and relevant checks |

Use relative event ordering when time is unknown. Do not invent exact years to make the history sound researched.

For example, a canopy repair can be: old gutter leak → facade stain → pipe replacement → cleaning of one bay → local repaint → later light runoff. Replacing the pipe addresses the source. Cleaning and repainting have their own boundaries. The rest of the facade retains its older history. A new patch may later receive a continuous deposit that crosses its boundary.

Keep the accepted variants reconstructible from a baseline plus explicit event records or equivalent authored scene states. A separate complete scene copy is acceptable when it is the project's established method, provided lineage and changed resources remain traceable. The guide does not require implementing a new event engine for a small edit.

Separate retained backing from replaceable finishes or facade modules. Installing cladding over an existing wall cannot reset that wall's concealed corrosion, missing volume or leakage history. Give retained backing its own condition owner, and repair it through explicit operations when required. A replacement's healthy defaults apply to the new part within its declared scope, not every assembly it covers.

## 5. Decide what changes geometry

| Requested reading | Appropriate starting representation | Additional obligations |
|---|---|---|
| Pigment fading, gloss loss, light dust, shallow stain | Material/region masks | Keep physical pattern scale, receiving material identity, and history anchors |
| Thin coating loss or fine shallow checking | Material plus normal/height where justified | Verify relief under grazing light; avoid apparent wall thickness loss |
| Concrete/render spall or missing tile | Actual cavity/edge geometry or a bounded validated approximation for the tested view | Backing, depth, exposed material, silhouette, shadows, and repair volume |
| Bent sheet, missing canopy edge, detached bracket | Geometry/component variant | Support, attachment, collisions, drainage, and relevant bounds |
| Broken/missing/replaced glass | Pane/component variant appropriate to the documented type | Frame/seal contact, interior visibility, reflections, collision where relevant |
| Removed sign, pipe, AC unit, or railing | Attachment/component state | Remaining anchors, plugs/holes, covered patch, old service route, receiving surface |
| Removed vegetation | Plant geometry/state plus separate surface traces | Roots or supports, cleared openings, retained contact marks, repaired host where included |
| Refinished sound wall | Material/coat event | Existing geometry and wall interfaces remain valid unless separate repair changes them |

Choose approximation from actual projected size, angle, and motion. A decal can reproduce an appropriate shallow visual mark; it cannot certify missing volume, an exposed edge, or contact. Epic's decal documentation describes projected material attributes and receiver behavior, not geometric reconstruction. [P2]

Do not make a restored variant by reducing damage color while leaving protruding fragments, open holes, failed collisions, or disconnected drainage. Conversely, do not regenerate sound geometry solely to recolor it.

For each geometry-changing event, inspect the repair volume in clay and at an oblique angle, update attachment/collision dependencies as applicable, and recheck the relevant route. Pure material events can reuse unchanged clearance evidence with a documented dependency match.

## 6. Make repair consequences specific to the material

Use the source-backed family cards in [material-research.md](material-research.md). Translate each intervention into a precise effect rather than a general “less damaged” blend.

| Event | Change | Preserve unless separately included |
|---|---|---|
| Clean a painted wall | Selected deposits and present surface wetness | Fading, peeling, unrepaired cracks, wall volume |
| Repaint a wall | Prepared/retained substrate appearance beneath the new coating, new coat coverage and finish | Unfilled missing volume, old geometry, out-of-scope walls |
| Repair a concrete/render patch | Bounded missing volume, patch surface, specified finish | Adjacent original formwork/grain, unaffected stains and openings |
| Refinish pitted metal | Selected corrosion/finish state as specified | Remaining pits or section loss unless filled or replaced |
| Replace a metal panel | New component revision, its finish, allowed fastener/seal changes | Neighboring panel identity, service anchors and material history |
| Replace a board or timber splice | New wood resource and defined joinery | Grain/masks on retained wood, unrelated joint geometry |
| Clean glass | Deposits on the specified face | Intrinsic scratches/etching, chipped or missing glass, separate seal condition |
| Replace a glazing unit | Pane/unit geometry and intrinsic material state | Retained frame and surrounding reveal, room-use state |
| Renew a downpipe or gutter | Component, support and flow-source changes | Old stain below until a separate event treats it |
| Remove a sign | Sign and any explicitly removed fixings | Old paint outline, dirt shelter, remaining anchors or repaired holes as authored |

These are digital scope rules, not physical repair instructions. Select the real material mechanism and construction family first. A repair can be visually subtle; do not force every intervention to have an exaggerated border.

## 7. Remove plants without erasing their relationship to the building

For each plant patch, retain the original root/container, growth path, support, and contact map even if the plant is absent in the final variant. Decide whether the scene depicts pruning, removal of foliage, removal of major stems/supports, or removal followed by surface/assembly repair.

Historic England's ivy research distinguishes superficial attachment roots from true rooting into existing openings under particular conditions. It also documents persistent attachment marks and possible effects of removal. This is evidence about English ivy and particular wall conditions; do not apply its morphology or behavior to every Japanese climbing plant. Identify the species or retain an explicitly authored approximation. [P3]

Use that distinction to author a plausible aftermath: attachment traces at actual contact areas; a different dirt or color footprint beneath the former growth; plugs or repair at removed support fixings; remaining root/container state; and separate repair of already damaged joints where included. Avoid a uniform green tint covering the whole facade after removal.

Check newly exposed surfaces and interfaces. Removing leaves can reveal unfinished geometry, missing backing, empty rooms, repeated tiles, or unsupported stems. Recheck openings, signs, equipment ventilation, route clearance, wind bounds, shadows, and collision where their dependencies changed.

Growth is not a proxy for abandonment. A maintained planter can remain after refurbishment; an empty building can have no vegetation. For broad planting changes, use the hierarchy in urban-detail.md rather than unrelated random patch toggles.

## 8. Coordinate building and block histories

Author variation in a hierarchy: locality/context → block or owner event → building maintenance history → facade exposure and work boundary → component replacement → small material variation. Preserve reference-visible exceptions.

A coordinated street repaint can share a palette and work period while allowing different materials and unfinished side elevations. A row of buildings can share road splash conditions without sharing the same leak. A service replacement can span several rooms; tenancy changes can stop at frontage boundaries. Distinguish shared causation from copy-pasted identical stains.

Store group membership and stable seeds with the relevant event or region. Preserve the chosen realization when editing one building. A shared global resource may legitimately change a family, but a local repair must not silently alter every user of that material or mask.

Keep occupancy and building condition in separate records. Define rooms, corridors, stairs, storefronts, or service spaces before selecting window lights. A refurbished vacant floor may be dark; a worn occupied shop may be bright. A change in exterior finish must not reseed curtains, tenancy, furnishings, or lights.

For comparison renders, first hold weather, exposure, time of day, and occupancy constant. This isolates the requested condition change. Then capture the user's desired presentation state, with any independent changes recorded.

## 9. Preserve mapping and authoring ownership across variants

Retain each layer's persistent region, UV set, physical scale, mapping anchor/frame, texture hashes, seed, and generator revision. A stored seed alone cannot prevent stains from moving when the UV layout or projection changes. Blender's coordinate documentation makes the relevant Generated/UV/Object distinctions explicit. [P4]

When geometry changes, choose a migration policy per layer:

1. Keep unchanged mapping and masks on retained surfaces.
2. Reproject a retained mark only when it still belongs to the changed component.
3. Reset intrinsic damage on a genuinely replaced component.
4. Re-evaluate environmental exposure only where the new geometry or relocation changes the intended causal field.
5. Retain historical deposits until an event removes or covers them, even if their original source is gone.

Inspect mask edges, scale, and seams after migration. A new window width can move a sill-runoff origin without justifying a new random realization on the opposite wall.

Use shared parent materials and immutable base maps where they help reuse. Give local editable masks and parameters explicit ownership. Trace nested node groups and images before copying or editing a material. Stage sets should differ through controlled resources, not accidental duplication of an entire dependency tree.

In Unreal, record source IDs, target asset paths, material slots, instance parent/override ownership, decal receivers, and geometry/attachment variants. Keep source reimport and target-authored changes separate according to the existing project contract. Test a representative reimport and inspect retained overrides instead of promising that all importers preserve them.

Use static authored variants when the requirement is a selectable condition or before/after image. Follow [condition-runtime.md](condition-runtime.md) for shared application mechanics, per-instance parameters, mapping/decal anchoring, persistent versus transient state, save/load, and reimport evidence. Runtime repair additionally needs architectural component/attachment and relevant collision updates. Epic distinguishes constant and dynamic material instances, but dynamic parameters alone do not implement this progression or simulate construction. [P5]

## 10. Verify a small progression before expanding

Choose one meaningful assembly: a window and leaking sill, a canopy/downpipe/wall junction, or a repaired cladding bay. Reuse an already proved assembly for a local task.

Prepare the requested extremes and one useful intermediate only if it reveals a real transition risk. For a full refurbishment request, the useful intermediate might combine a repaired leak, cleaned region, and retained old finish. Do not create extra variants solely to satisfy a fixed stage count.

| Check | Observable evidence |
|---|---|
| Identity | Locked context and encounter views retain the agreed massing, opening rhythm, defining features and road relationship |
| Mechanism | Annotations identify substrate, coating, source/receiver, work boundary and event order for the prominent change |
| Repair completeness | Clay and oblique views show required volume, contacts, glazing, supports and seals; material changes agree with those geometry decisions |
| Local preservation | Protected IDs/resources and neighboring crops remain compatible with the baseline; no unrelated reseeding |
| Layer separation | Temporarily isolate coating, deposit, intrinsic damage and moisture masks; each changes only its declared effect |
| Use independence | Occupancy/room lighting remains unchanged for a finish-only event, or changes through an explicit use event |
| Mapping stability | A scoped geometry/material revision preserves retained marks or documents and verifies their migration |
| Persistence | Reopen the saved variant and confirm intended resources and references remain available |
| Target delivery | Actual import/reimport preserves selected variants, material assignments, attachments and collision where required |
| Motion and cost | Actual engine route shows stable mips, decals, reflections, transitions and foliage; recorded hardware/settings support any performance claim |

Bind evidence to variant ID, scene revision, event record, material/mask revisions, camera, lighting, weather, and resource dependencies using [verification.md](verification.md). The table defines task-specific checks, not a prevalidated benchmark or an extension to existing helper schemas.

For a live transition, additionally inspect the selected/active state, the transition sequence, interruption/reversal if requested, persistence after reload, and spatial consistency of collision and attachments. Do not claim runtime repair from a sequence of separately rendered stills.

Keep required engine checks unverified or blocked when the engine is unavailable. A source-only delivery can still include editable variants, material recipes, exact scope, and pending checks. A research source or helper pass does not prove the final image.

## 11. Use a small, traceable example

The packaged [condition-progression.example.json](../assets/condition-progression.example.json) is a separate executable declaration. It models maintenance of a gutter, washing one damaged facade region, and a choice between local patch repair or a coordinated cladding/deeper-window upgrade. The adjacent facade remains unchanged in every branch. Washing retains the spalled geometry; the repair branch declares explicit geometry, corrosion, coating and function operations. The upgrade branch declares new part identities and resets. Use [condition-progression-contract.md](condition-progression-contract.md) to validate it. Its labels and interface matches are invented examples, not observations or actual construction/service verification.

The gutter's authored bent shape remains after clearing and reattachment. Its declared draining function therefore needs actual fit, slope/outlet and relevant service verification; the example does not prove that this geometry drains. The facade depends on the gutter and the window depends on the facade for review invalidation, even when their state labels remain unchanged.

Before applying the cladding example to a real wall, resolve what the replaced facade component owns. Its reset defaults are appropriate only to the newly installed component and any explicitly included, verified substrate work. If the source damage belongs to retained backing, separate that backing in the real component record and preserve or repair its condition explicitly. Do not delete a structural shell or hide unrepaired substrate to make the example's labels appear true.

The following is an authored example to adapt, not a measured case study:

**Baseline:** a two-storey mixed-use building retains its window grid, rendered facade, coated metal canopy, one downpipe, and a supported planter. The render is stained below a leaking joint. Two canopy panels have different replacement histories. Upstairs is unoccupied; the shop is active.

**Neglected variant:** the same construction remains. The selected leak continues, one coating failure grows within the established susceptible region, the planter becomes less maintained, and the shop's use is changed only if the brief includes it. Do not add a collapsed roof, blanket rust, or identical broken panes without a separate cause.

**Partial repair:** replace the leaking downpipe segment and inspect its brackets/outlet; retain the old wall stain outside the cleaning boundary; patch one documented render loss; remove one plant section and retain appropriate contact traces. Keep the upstairs room state and all unrelated masks unchanged.

**Refurbished variant:** restore the scoped render volume and finish, renew the designated canopy panel/coating, clean or replace specified glazing, and resolve the selected support/plant-removal work. Retain the original building profile and unchanged side-elevation history. Keep the upstairs floor vacant until a separate reoccupation event is requested.

Compare all variants in identical daylight first, then capture the intended night presentation. Inspect the same corner in motion after import. This sequence demonstrates coherent authoring only when the actual scenes and captures have been produced.

## 12. Integration with existing guides

| Existing point | Addition for condition work |
|---|---|
| SKILL.md outcome and authoritative state | Record condition scope, invariant building identity, independent use state, and variant lineage |
| materials.md layered history and mapping | Use bounded intervention events and explicit retained/reset mask policy |
| urban-detail.md variation, services, vegetation | Share maintenance episodes; preserve functional interfaces and plant-removal evidence |
| procedural-contracts.md | Declare target region, component replacement mapping, preserved resources, and dependent checks for each operation |
| detail-manifest.md | Supply already-authored condition variants and explicit slots; do not assume the planner creates damage or repair geometry |
| unreal-worldbuilding.md | Record source/target ownership, actual variant selection, reimport preservation, route and performance evidence |
| condition-runtime.md | Apply shared candidate/runtime mechanics; retain building history, use and weather in the richer project records |
| verification.md | Compare identity, local repair completeness, independence of use/weather, and retained resource history |

Use the shortest workflow that resolves the request. A single facade repair should remain a bounded candidate and comparison; a district-wide lifecycle system needs a representative assembly and actual runtime evidence before expansion.

## Primary sources and boundaries

Sources checked on 2026-11-28. The workflow, state axes, event record, and example are production recommendations derived from the task. Physical material mechanisms and their individual sources are in [material-research.md](material-research.md).

| ID | Primary source | Specific support |
|---|---|---|
| P1 | [NPS: rehabilitation treatment and standards](https://www.nps.gov/articles/000/treatment-standards-rehabilitation.htm) and [preservation treatment](https://www.nps.gov/articles/000/treatment-standards-preservation.htm) | Different treatment goals, retained distinctive features, documented replacement; not certification of a digital model |
| P2 | [Epic: decal materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/decal-materials-in-unreal-engine) | Projected material properties and receiver/overlap behavior |
| P3 | [Historic England: ivy on walls](https://historicengland.org.uk/advice/technical-advice/monuments-and-sites/ivy-on-walls/) and [commissioned research report](https://historicengland.org.uk/research/results/reports/30-2017) | Species-specific attachment/rooting distinction and wall interactions |
| P4 | [Blender: Texture Coordinate node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/texture_coordinate.html) | Coordinate-space behavior underlying mask preservation decisions |
| P5 | [Epic: material instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine) | Constant/dynamic instances and parameter scope; no automatic repair state system |
