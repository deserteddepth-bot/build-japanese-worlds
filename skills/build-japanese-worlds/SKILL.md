---
name: build-japanese-worlds
description: Build, refine, and verify architectural environments in Blender and detail supplied assets in Unreal Engine from references, existing roads, or scenes. Use for Japanese districts and other researched traditions, roadside facades, tunnels, researched PBR surfaces, weathering, repair and renovation progression, night lighting, building interiors, hanging vegetation, scoped revisions, and engine preparation. Includes construction and material guides, condition-transition planning, sampled road visibility, correlated detail plans, a guarded Unreal candidate adapter, Blender observation, conditional camera fitting, supplied-volume clearance, and dependency-aware evidence. Excludes vehicle and character modeling.
---

# Japanese Architectural Worldbuilding

Build an editable place whose architecture, surfaces, use, and maintenance history remain convincing from the intended route. Follow the user's references and art direction. Prove progress with actual geometry, rendered images, and scoped evidence.

This package supplies operating instructions, specialist guides, bounded executable checks, a parameterized facade study, deterministic supplied-slot detail planning, and a guarded Unreal candidate adapter. It does not contain a finished district kit, captured material library, reference photographs, unrestricted reconstruction/route solving, or an end-to-end Unreal-validated project. Host validation and simulated editor tests do not establish live Unreal behavior. Select tools by their declared support; report actual project evidence separately from helper tests.

## 1. Select the shortest complete workflow

Resolve the user's current goal and existing authorization. Continue ordinary reversible work through recorded assumptions. Ask only when missing information materially changes the result, work would overwrite valuable state, or the requested action lacks authorization. A quality gate is a readiness check, not a permission request.

Read the relevant guide before its phase. Do not load every specialist guide for a small revision.

| Current work | Read and apply |
|---|---|
| New environment or substantial redesign | [Visual craft](references/visual-craft.md), [architecture](references/architecture.md), [verification](references/verification.md) |
| Reconstruction or geometry change | Architecture and verification; visual craft for uncertain typology, composition, or assemblies |
| Camera refinement with known intrinsics and supplied noncoplanar 3D/2D points | [Reference fitting](references/reference-fitting.md) and `scripts/camera_fit.py` |
| Checking an authored passage volume | [Clearance](references/clearance.md) and `scripts/blender_clearance.py`; prove route coverage separately |
| Reusable building operations or a first construction fragment | [Procedural contracts](references/procedural-contracts.md), [assembly study](references/assembly-study.md) |
| Material creation or local appearance change | [Materials](references/materials.md), verification, and the relevant execution rules |
| Identify a substrate, finish, deterioration process or texture source | [Material research](references/material-research.md) |
| Plan abandonment, maintenance, repairs or renovation stages | [Architectural condition progression](references/architectural-condition-progression.md) |
| Validate declared condition transitions and branch compatibility | [Condition progression contract](references/condition-progression-contract.md) and `scripts/condition_progression.py` |
| Preserve condition across asset variants, runtime changes and saves | [Condition runtime](references/condition-runtime.md) |
| Roadside detail, room variation, services, or hanging vegetation | [Urban detail](references/urban-detail.md); preserve reference-fixed features before generating variation |
| Allocating detail from the player's camera route | [Road visibility](references/road-visibility.md) and `scripts/blender_route_visibility.py` where its scope fits |
| Repeatable choices for supplied assets and attachment slots | [Detail manifest](references/detail-manifest.md) and `scripts/detail_manifest.py` |
| Unreal materials, night interiors, lighting, dressing, or final route review | [Unreal worldbuilding](references/unreal-worldbuilding.md), urban detail, and verification |
| Applying a supplied detail manifest in Unreal Editor | [Unreal adapter](references/unreal-adapter.md); validate, live-preflight, then create a separate candidate |
| Blender execution, captures, dependencies, export | [Runtime](references/runtime.md) |
| Selective evidence reuse after edits | [Dependencies](references/dependencies.md) and `scripts/dependency_graph.py` |
| Unexplained visual defect | Verification's differential diagnosis, then the relevant architecture/material section |
| Version-sensitive technical behavior | [Sources](references/sources.md) and the installed tool's documentation |

For a local edit, resolve targets and shared dependencies, snapshot the live baseline, apply one scoped candidate, inspect comparable views, verify protected state, and deliver. Reuse unchanged evidence explicitly. Do not rebuild the district or require a new pilot.

For a new unproven kit, establish a reference family and spatial solution; prove one representative assembly; integrate a small pilot; then expand. The pilot's size follows the task. A 60–100 m segment is a possible planning scope, not a mandatory standard.

## 2. Establish the outcome and visual target

Keep the scope architectural: buildings, roads, bridges, tunnels, roofs, retaining structures, drainage, services, signage, ground, relevant vegetation, and the spaces between them. Exclude vehicle and character modeling. Use abstract route envelopes when needed.

Distinguish reference fidelity, spatial credibility, artistic quality, and production usability. Record which matters most in this task and which requirements are hard constraints. A fictional district permits authored adaptation; a reconstruction requires evidence for claims of accuracy.

Choose a coherent reference district, period, road context, and building uses. Default to a functioning Japanese urban place with varied maintenance, restrained fading, localized corrosion, and credible repairs when the user supplies no narrower direction. Derive local identity from parcel relationships, massing, facade systems, services, and graphics.

Name the dominant spatial relationship, supporting rhythms, quiet regions, and defining assemblies. Set three useful views: context, encounter from the intended route, and a reveal view exposing hidden weaknesses. Establish provisional final lighting during blockout while retaining separate neutral inspection.

For a road game, make the actual player camera route the primary detail budget. Record camera height, FOV, resolution, motion and look freedom. Concentrate construction depth, readable surface history, window interiors and attached services on the visible encounters. Preserve silhouettes, shadow casters, reflection contributors and light-blocking geometry elsewhere. Sampled visibility never authorizes deleting unobserved geometry; missing evidence retains priority. Use road-visibility.md for measured scope and urban-detail.md for allocating effort.

Attach each important visual objective to a reference crop and an observable acceptance condition. Identify the three largest visible discrepancies before adding more detail. Do not equate detail count, texture resolution, or a numerical similarity score with realism.

Record reference-fixed features separately from permitted variation and inferred completion. Match visible openings, rhythms, major colors, material families, local light sources and vegetation placement before adding optional dressing. Retain the difference between a photographed color under its lighting/grade and the material's base color. Do not force a texture or exposure adjustment to hide incorrect geometry or illumination.

## 3. Observe the actual project

Inspect tool availability, Blender version, active file or candidate, units, frame, view layer, relevant collections, unsaved state where accessible, renderer, and target-engine access. Reuse existing project formats and capabilities.

Distinguish a connected live session from a background process reading a saved file. A CLI observation of a saved file cannot prove the current unsaved GUI state. Preserve the established coordinate frame and authoritative road geometry.

Use the bundled observer when appropriate:
```bash
blender --background "/absolute/project/candidate.blend" \
  --python-exit-code 1 \
  --python "/absolute/skill/scripts/blender_probe.py" -- \
  --output "/absolute/project/qa/probe.json" \
  --operation-id "op-014" --scene-revision "candidate-014"
```

Resolve real paths before execution. Require a successful process, a fresh result for the requested operation, and acceptable observation status. A Blender Python exception can otherwise leave the process reporting success. Read [runtime.md](references/runtime.md) before using the helpers.

The observer measures its declared active-dependency-graph coverage. Its nominal metric conversion does not establish physical scale; its geometry digest does not cover every scene property. It does not certify render-only geometry, shader appearance, route clearance, or protected-state preservation.

## 4. Keep authoritative state and uncertainty explicit

Maintain a compact scene contract, reference analysis, material manifest, operation record, and evidence index. Reuse equivalent existing records. A local task needs only the affected records.

Record supplied, observed, derived, and assumed values separately, with units, provenance, uncertainty, and dependencies. An unknown remains unknown. Preserve meaningful ambiguity when several camera/depth hypotheses fit the reference.

Assign persistent project identities to managed assemblies, objects, and relevant resources. Use `persistent_id` for the observer's default custom property or configure another established convention. Distinguish source identity from each instanced occurrence. Reject duplicate managed IDs after duplication; do not treat dependency-graph instance identifiers as permanent project UUIDs.

Store the dependency graph explicitly enough to answer what changes after an edit. Include geometry, UV/mapping frames, masks, images, shared node groups, cameras, exports, and checks. Invalidate affected evidence after a dependency changes; preserve unrelated evidence with an explicit compatibility record.

For condition progression, preserve assembly/part identities and accepted repair events. Keep the condition record separate from occupancy, current weather and lighting schedules. Use the separate [condition example](assets/condition-progression.example.json) only as an authored planning structure. Bind actual project masks, material sources, geometry variants and observations separately; a declared condition label is not scene evidence.

Use the declared-graph helper when selective reuse matters. Its snapshots recompute only declared file/value dependencies. Observe relevant live state first; a stale probe or omitted texture remains uncovered. Include `dependency_snapshot` in a gate contract when current declared inputs must be rechecked instead of trusting an old context digest.

Choose further information by its effect on a consequential decision. A measured width or side view can be more useful than many mood images. Continue with an editable assumption when additional evidence would not materially change the result.

## 5. Solve the spatial system before repetition

Develop camera and coarse-mass hypotheses from perspective evidence and semantic landmarks. Choose discrete architectural interpretations before fine fitting. Do not convert pixel ratios across different depths directly into meters. Use the existing road as the scene's anchor without assuming that the photographed road has the same width.

The bundled camera fitter refines a seeded pose for fixed known intrinsics and supplied geometry. Require its supported landmark distribution, separate held-out points, justified bounds, and actual post-application projection checks. It does not infer the real hidden depth or calibrate an unknown photograph. Use a different verified method or retain uncertainty when its inputs are unavailable.

Freeze the accepted comparison camera, crop, resolution, and appearance setup. Recalibration creates a new baseline. Use independent source views or route portions to expose overfitting; an invented rear view checks consistency without proving the real rear facade.

Construct a semantic dependency graph: route, profile, clearance, building envelope, support system, floors, facade bays, openings, services, material regions, and weathering. Regenerate affected descendants only.

For a road crossing a building, sweep a connected route envelope and derive entry, interior, and exit from it. Check shell, slabs, beams, trim, services, decorations, and collision. AABB overlap, a few rays, or boundary intersections alone do not prove clearance; containment and instance transforms matter. The bundled checker tests the union of supplied convex cells against its supported evaluated obstacles. It does not generate or certify coverage of the road sweep. Require separate coverage evidence before claiming the full route is clear.

Plan parcels, entrances, service access, ground transitions, and negative space before filling the block with facade modules. Complete hidden sides from evidence and construction logic. Keep unsupported choices editable.

## 6. Prove construction and appearance on an assembly

Use the assembly cards in [visual-craft.md](references/visual-craft.md). Produce actual sections or cutaways for important relationships: window and wall, roof edge, ground junction, and road passage. A list of components is not proof that they fit.

Before expanding an unproven kit, complete the smallest fragment exposing its difficult mechanism. Capture it at close and middle distance under neutral and intended lighting. Demonstrate a meaningful parameter adjustment and one localized appearance change.

Use `scripts/build_facade_study.py` through its guide when a bounded opening/wall/service study is useful. Its diagnostic materials and authored dimensions do not establish regional authenticity or captured-surface realism. Adapt accepted mechanisms into project operations with explicit host frames, attachment interfaces, parameter dependencies, and preservation checks.

Build middle-scale construction before decorative scatter: reveal and frame depths, sills, flashings, panel seams, soffits, parapets, balcony undersides, service supports and ground contacts where they read from the route. Reuse a coherent family with evidence-backed exceptions. Derive a short maintenance/use history for related variations instead of assigning unrelated random values to every element.

Retain source references, dimensions, parameters, dependencies, useful accepted renders, and specific rejected variants. These become project examples only after execution. Never describe the guide's templates as a prevalidated asset library.

Treat visual structural logic as architectural representation. Do not infer engineering verification from a convincing rendering.

## 7. Build physical surfaces with stable history

Apply [materials.md](references/materials.md) for asset intake, map interpretation, metric scale, surface recipes, wetness, and diagnostic lighting. Prefer documented captured bases for prominent surfaces; inspect actual map quality and reuse rights.

Separate base material, manufactured structure, broad variation, local history, and current wet state. Give weathering a cause and origin. Distinguish fading, dirt, coating damage, exposed substrate, corrosion, and moisture.

Follow material-research.md to establish substrate, finish, exposure and plausible deterioration before selecting textures. Approve actual source maps and a representative assembly specimen; do not infer a universal rust, crack or age treatment from a color photograph. Use architectural-condition-progression.md for partial repairs, replacements and renovations. Cleaning must preserve uncorrected cracks and coating loss; repainting does not rebuild missing construction or establish working services. Vegetation removal retains or explicitly repairs relevant attachment and moisture traces.

Preserve unaffected regions through every accepted transition. Use the condition planner only for its declared state labels, operation scopes, parent snapshots and variant interfaces. It does not generate masks, observe a building or mutate Blender/Unreal. Apply the richer project plan through condition-runtime.md and the existing scoped-candidate workflow. Keep actual spatial repair regions and material histories outside the helper schema, linked by component identity. The supplied-detail Unreal adapter remains a separate bounded candidate-placement tool, not a runtime renovation system.

Keep all channels aligned, with correct color/data interpretation and a tested normal convention. Preserve material feature size when changing resolution. Use geometry for required silhouette, contact, and parallax; use surface detail where appropriate to the target camera.

Preserve appearance through stable IDs, stored seeds, mapping anchors, coordinate frames, source hashes, and layer parameters. A seed alone cannot prevent stains moving after a UV or projection change. Decide explicitly whether relocation preserves object-local history or recalculates environmental exposure.

Before a local edit, follow all mutable shared dependencies. A copied material can still share a node group or image mask. Isolate only the branch that must change. Verify the visible effect: halving a slider may not halve corroded area.

For night scenes, build room or interior-proxy depth, window divisions, curtains/blinds and shared occupancy states at the level visible to the player. Keep deliberately dark rooms dark while preserving credible reflections and wall thickness. Separate visible emissive surfaces from the lighting needed to illuminate a space. Diagnose exposure, direct light, indirect light and reflection context independently in Unreal; emissive brightness alone cannot establish the intended result.

Place vegetation only through a plausible rooted/support relationship and reference or authored intent. Respect planters, soil, drainage, growth direction, hanging/climbing structure, maintenance, road clearance, openings and signage. Keep lush, sparse and absent states available where the brief allows them. Inspect leaf scale, alpha coverage, shadow cost and motion in the destination engine. Follow urban-detail.md before selecting or placing foliage assets.

Use the detail planner for deterministic selection among supplied asset/material variants at explicit world-space slots. Preserve stable IDs, building/group relationships, reference-fixed choices and allowed omissions. It produces a plan; it does not create missing meshes, source textures, infer attachment transforms or prove collisions. Use its evidence boundaries when moving the plan into Unreal.

## 8. Coordinate proposals and one canonical writer

Use up to four roles when useful: lead, geometry writer, material specialist, and visual reviewer. Combine or sequence them when fewer agents are available.

Give each task the base revision, contract version, permitted IDs and fields, protected state, expected artifacts, and required checks. Parallelize analysis and isolated candidates; serialize changes to the live canonical scene.

Require a proposal packet containing operation ID, input hashes, parameter patch, changed resources, evidence, and affected checks. Import separate material or geometry candidates deliberately. Revalidate a proposal whose base has changed.

Give the reviewer original references, the locked rubric, actual images, and relevant measurements. Withhold the builder's preferred result. For important choices, compare candidates in shuffled order and permit ties or insufficient evidence. Agent agreement does not establish physical truth.

## 9. Execute candidates without losing work

Capture the accepted live baseline, including accessible unsaved changes. Prefer idempotent target-setting operations and persistent identities. Do not clear the scene or overwrite user-owned objects as a shortcut.

Use an operation record with `prepared → running → evaluated → accepted/rejected` states. Save substantial changes into a candidate. A failed script or timeout can leave partial changes; inspect the state before retrying.

Reopen saved candidates independently when persistence matters. Before promotion, compare the expected base with current relevant state. Preserve subsequent user edits and resolve conflicts. A limited observer digest is only one part of this check.

Promote only after applicable evidence is fresh and accepted. Keep the prior accepted version. The package describes this protocol; it does not supply an automatic transaction manager.

## 10. Measure, judge, and verify readiness separately

Apply [verification.md](references/verification.md) before claiming a stage complete. Distinguish:

- `run.status`: did the operation execute?
- `check.status`: does its evidence satisfy this criterion?
- `stage.readiness`: have all required checks for this scope been established?

Bind checks to scene revision, contract version, dependency digest, method/version, declared tolerance or rubric, and retained artifact hashes. Unknown, stale, missing, failed, or blocked required evidence cannot produce readiness. Permit `not_applicable` only when the gate contract explicitly allows it.

Use `scripts/evidence_tools.py` for normalized landmark residuals, explicit binary silhouette IoU, and evidence-gate validation. See [runtime.md](references/runtime.md) for exact schemas and commands; route camera, clearance, assembly, and dependency work through their specialist guides. Metrics without a declared tolerance remain unverified. No bundled helper automatically segments photographs, identifies true landmarks, or judges photorealism.

Review whole composition, material scale, construction depth, contacts, repetition, local identity, and motion separately. Preserve original images beside overlays and diagnostic crops. Inspect images directly.

Diagnose with competing explanations and a cheap discriminating observation. Check depth in an oblique clay view, scale with a known-size pattern, and reflection context before repeatedly adjusting glass roughness. Change one coherent cause group and recheck its dependencies.

## 11. Advance only the relevant stages

Use G0 baseline, G1 spatial solution, G2 representative assembly, G3 integrated pilot, G4 expansion/movement, G5 target delivery, and G6 closeout. The detailed gates are in verification. Small edits can reuse unchanged earlier evidence and omit irrelevant stages with reasons.

Include intended lighting early; keep neutral checks active throughout. Test a camera route when motion belongs to the deliverable. Expand only after recurring assembly defects are corrected.

For engine delivery, retain editable sources and verify actual import, physical dimensions, axes, normals, mapping, masks, collision, and representative material response. Bake or rebuild unsupported Blender shaders. Verify look, streaming, reflections, and performance in the actual target engine when required.

For Unreal, read unreal-worldbuilding.md and use an actual representative route fragment before expanding. Establish ownership of Blender geometry, destination material instances, dressing and project settings so reimport preserves accepted changes. Require a documented material/texture manifest, correct data/color interpretation and physical scale. Existing Blender diagnostic shaders and manually added UVs that a generator replaces are not a production handoff.

The Unreal adapter consumes already existing meshes, textures and compatible parent materials. Perform host validation and live editor preflight before applying into a new candidate namespace. Inspect its change journal, actual actors/materials, and saved persistence through the project's normal workflow. The adapter is not a general importer, lighting builder, PCG generator, asset library or automatic rollback manager. Never represent its validation-only path as engine execution.

Verify route images under neutral and intended lighting, then actual movement with the project's relevant quality and hardware settings. Review nearby facade construction, occupied/dark windows, vegetation contacts, texture repetition, reflections, exposure adaptation, shimmer, popping and streaming. Set project-specific acceptance criteria from the brief and references. A renderer feature being enabled or a numeric helper passing does not establish visual quality.

A missing engine leaves required runtime checks blocked or unverified. Deliver useful verified assets with that boundary stated. Do not claim Lumen behavior or performance from a Blender still.

Keep work proportional to uncertainty and visibility. After three unsuccessful corrections to one defect, reconsider the model, evidence, or diagnosis. Stop optional refinement when requirements pass and another iteration has no concrete expected benefit.

## 12. Deliver evidence and reusable progress

Deliver the actual scene or scoped change, editable parameters or scripts used, required material dependencies, requested exports, representative views, and a concise report.

Verify portability by reopening an appropriately packaged project from another directory when file transfer is part of delivery. Track source assets and derived maps by hashes and dependency links; include fonts and linked resources where needed and permitted.

Report changes, reasons, executed checks, unresolved assumptions, and unverified stages. Distinguish the evidence levels: planning, helper arithmetic, controlled Blender fixtures, rendered architectural quality, and target-engine behavior. A pass at one level does not establish the next.

Keep communication in the user's language. Give concrete progress updates and explain visible improvements. Never call the package or a scene production-proven beyond the tests actually performed.
