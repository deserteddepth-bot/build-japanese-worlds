# Bind condition and progression to actual assets

Use this guide when an asset must retain wear, change condition, accept replacements or upgrades, or survive export and gameplay. Use the domain condition guide for physical meaning and [condition-progression-contract.md](condition-progression-contract.md) for the optional bounded planner. This is an implementation and acceptance protocol, not a supplied Blender mutation tool, Unreal gameplay component or physics solver.

## Contents

1. Separate persistent decisions from their presentation
2. Choose a representation for each change
3. Bind material parameters to the correct instance
4. Preserve surface history through movement and edits
5. Apply a transition as a verified candidate
6. Save, load, reimport and stream
7. Verify representative combinations
8. Sources and version boundaries

## 1. Separate persistent decisions from their presentation

Keep an authoritative project record for asset instance, component slot, installed part, variant, relevant condition fields and accepted events. Keep the renderer binding in a separate manifest: component ID, actual object/component, material slots and parameters, texture/mask paths and hashes, UV/rest frame, mesh variants, rig/attachment bindings, collision/mass owners and function implementation. Include units and artifact revision. A label such as repaired or running is a declaration until its required observations exist.

Distinguish persistent condition from transient environment. A repaired panel, replacement window or recorded impact belongs to the asset history. Current rain exposure, temporary wetness, room lighting schedule and camera exposure have separate owners and reset policies. Weather can affect appearance without rewriting a repair record. If accumulated dirt or water damage becomes persistent, create an explicit event with an affected region and cause.

Keep upgrade capability separate from condition. A performance part can be used, dirty or poorly mounted; a renewed facade can belong to an unoccupied building. Define which state combinations the actual design permits. Do not calculate every property from one age, health or upgrade-level scalar.

Store authored progression and runtime damage separately until an explicit reconciliation rule combines them. Specify whether servicing removes an impact, preserves remaining deformation, replaces a part, or blocks on an incompatible runtime state. A scripted workshop transition must not silently discard the latest crash or another edit.

## 2. Choose a representation for each change

| Required difference | Candidate representation | Required observations |
|---|---|---|
| Removable soil, fading, coating coverage or small surface marks | Material layers, anchored masks and parameters | Channel response, material identity, unchanged geometry and protected regions |
| Dent or bend with compatible topology | Authored shape/deformation, with appropriate binding | Silhouette, normals, UV behavior, interiors and contact in required states |
| Missing section, torn edge, open hole, different replacement form | Explicit mesh variant or a separately implemented topology change | Backside/edge thickness, revealed receivers, collision and material slot correspondence |
| Loose or detached element | Actual attachment/rig/constraint representation | Correct parent/frame, permitted motion, collision, retained connections and detached ownership |
| Mechanical or building-service function | Actual controller/service implementation where requested | Target behavior under declared inputs; appearance alone cannot satisfy it |
| Installed equipment upgrade | Compatible variant plus explicit installation interface and dependent changes | Fit, motion, power/service connections, relevant mass/collision and target behavior |

Blender shape keys store positions of an object's existing vertices; individual keys do not have independent vertex connectivity. Finalize compatible topology for shape-key variants, or choose a different representation for a hole or a replacement part. Inspect exported behavior rather than assuming Blender's mechanism transfers unchanged. [R5]

Make each disappearance explicit: hidden but installed, removed to inventory, discarded, or detached into the world. Update render, collision, function and mass ownership consistently. Do not leave an invisible old collider or count both installed and removed parts in the same assembly.

## 3. Bind material parameters to the correct instance

In Unreal, parameterize only the required controls and bind each mutable component/instance deliberately. Dynamic Material Instances permit parameter changes during play. Static switches produce shader variants and are not interchangeable with runtime scalar controls; budget the combinations actually used. [R1]

Use global Material Parameter Collections for genuinely shared inputs such as weather. A collection change propagates to referencing materials; it is therefore an unsuitable sole owner for one car's repair or one shopfront's repaint. Combine shared environment inputs with per-instance condition where appropriate. Verify the project-specific route for instanced geometry rather than assuming a material instance provides independent values for every occurrence. [R2]

Name and map parameters by physical role: soil coverage, coating loss, exposed substrate, polish variation, transient wetness. Define range, channel effects, layer order and ownership. Keep a separate inspection control that reveals the affected mask. A numeric parameter change is not proof of a specified visible area change.

Inspect base color, roughness, normal and metallic interpretation separately before the final composite. Do not make an intact painted region inherit the response of bare metal merely because metal exists underneath. Reuse the domain material-research guide to decide which layer is exposed.

## 4. Preserve surface history through movement and edits

Give each persistent mark an event ID, target part/region, mapping frame, dependencies and retention rule. Stable seeds preserve choices only while the relevant mapping and inputs remain compatible. Store the accepted mask or a deterministic recipe with its source hashes and generator version.

Choose part-local UV/rest-space anchors for marks that travel with moving or deforming parts. Use world-aligned inputs deliberately for environmental projection; record when exposure is evaluated and whether it is baked into persistent history. Blender exposes distinct UV, generated and object coordinate sources, so inspect the actual coordinate path rather than relying on a texture-node name. [R6]

On UV edits, topology replacement, rebakes or changed projection frames, either demonstrate a valid transfer or explicitly invalidate affected marks and reviews. Recompute geometry-dependent maps when necessary while retaining approved hand-authored events. Do not rebake a random wear generator and describe the changed stains as the same history.

Unreal decal actors affect receiving surfaces intersecting their projection volume; receiving settings and material response matter. Mesh decals provide another representation. Test the chosen method on the actual movable, skeletal or deforming receiver and rendering path. A decal that follows a rigid actor may still fail to follow panel deformation or a removed part. [R3]

Inspect one distinctive mark through translation, rotation, opening, deformation, removal and replacement when those states are in scope. Check for projection onto unrelated parts, double application, z-fighting, disappearing marks and LOD changes. A screenshot at rest cannot establish adhesion during motion.

## 5. Apply a transition as a verified candidate

1. Observe the actual current source and target state. Bind the proposal to the relevant scene, asset, condition and runtime-damage revisions. The planner's digest covers supplied JSON, not unsaved scene state.
2. Resolve every changed component and dependency. Load required replacement assets and verify interface, mapping, material-slot and representation compatibility before changing the canonical asset.
3. Build a separate candidate or use the project's established reversible transaction. Apply the declared sequence; stage related geometry, material, attachment, collision and function changes together. Do not show a half-applied repair as accepted.
4. Inspect the requested difference and protected state. Refresh the affected domain gates. If application is partial or fails, inspect what actually changed before rollback or retry; the package provides no automatic rollback engine.
5. Promote only the accepted candidate. Record the event and old-part disposition once. Repeated loading or an interrupted retry must not spawn duplicate replacements, debit inventory twice or append the same repair repeatedly.

For multi-agent work, assign stable component IDs and allowed fields, and keep one canonical writer. A material specialist may propose paint restoration while a mechanical specialist repairs a mount; the integrator checks both against the current revision before combining them. Independent proposals are not implicit authorization to overwrite each other.

## 6. Save, load, reimport and stream

Persist the minimum authoritative state needed to reconstruct the accepted result: schema/revision, instance and part IDs, selected variants, condition/event history, stable mappings/seeds, approved exceptions and runtime damage representation where supported. Decide whether dynamic masks are serialized or reconstructed deterministically. A reference to a transient in-memory render target is not a saved mask.

Unreal's SaveGame workflow stores game-defined data; the project must choose its data and restore it into actual game objects. Implement reconstruction of meshes, materials, attachments and behavior as part of the project, then verify it in a fresh session. Do not claim that creating a SaveGame object automatically preserves a damaged vehicle or district. [R4]

Define a schema migration or explicit incompatibility result when catalogs, meshes or mappings change. Never silently convert an unknown variant into an unrelated pristine default. On reimport, preserve approved engine overrides and revalidate affected material slots, skeletons, collision and anchors.

Unreal texture streaming selects available mips using visibility, texel size and memory budget. Inspect actual streamed quality and transition latency on the target hardware and camera route. A source 8K file does not establish displayed detail. [R7]

Budget active variants, texture sets, material slots, shader permutations, decal coverage, collision bodies and physics cost. Preload only what the intended transition needs under the project's memory budget. For a sequence of restoration stages, share compatible bases and masks; do not duplicate a complete texture set for every numeric progress value without a measured reason.

## 7. Verify representative combinations

Choose a coverage matrix from actual risks rather than testing every possible combination or only pristine/ruined endpoints. Include an intermediate repair, an unchanged neighboring component/instance, a replacement branch, relevant articulation or damage, neutral and intended lighting, and the actual player distance/motion. Include save/load and reimport when promised.

Retain comparable captures and actual observations for before/after and protected regions. Compare geometric, material, attachment, functional and persistence outcomes independently. A freshly painted dent should remain a dent when no geometry repair was requested. A repaired mechanical system need not acquire pristine cosmetics. A replaced part may reset its own history while adjacent parts retain theirs.

If gameplay transitions are required, exercise the actual transition, interruption/retry behavior and fresh-session restore. If runtime access is absent, deliver the verified source assets and binding plan while leaving those checks unresolved. Plan validation, Blender inspection, visual review and target-runtime acceptance remain separate evidence levels.

## 8. Sources and version boundaries

These are primary documentation sources checked on 2026-11-28. Select the documentation matching the installed version and observe the actual project. The binding, ownership and acceptance protocol above is authored workflow guidance.

- **R1:** Epic, [Material Instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine): parameterization, dynamic instances and static parameter permutations.
- **R2:** Epic, [Material Parameter Collections](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine): shared parameters and propagation.
- **R3:** Epic, [Decal Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/decal-materials-in-unreal-engine): projection, receivers, material response and mesh decals. Prefer the version-matching material guide over older decal pages with different limitations.
- **R4:** Epic, [Saving and Loading Your Game](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine): custom data and explicit save/load workflow.
- **R5:** Blender, [Shape Key Workflow](https://docs.blender.org/manual/en/latest/animation/shape_keys/workflow.html): vertex positions and shared topology.
- **R6:** Blender, [Texture Coordinate Node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/texture_coordinate.html): coordinate-source semantics.
- **R7:** Epic, [Texture Streaming Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-overview-for-unreal-engine): mip selection and memory constraints.
