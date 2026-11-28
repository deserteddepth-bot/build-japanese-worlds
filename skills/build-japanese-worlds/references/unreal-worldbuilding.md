# Unreal city finishing and target-engine verification

Use this guide to carry accepted architecture into an Unreal project and finish its road-facing materials, rooms, lighting, services, and vegetation. Apply [urban-detail.md](urban-detail.md) for artistic decisions and [runtime.md](runtime.md) for evidence handling. The workflow is detailed guidance; the bundled adapter is a narrow candidate creator. This package has not been validated in an actual Unreal runtime and supplies no ready-import city kit or Blender-to-Unreal renderer equivalence.

For buildings that change condition during play or across authored stages, also use [architectural-condition-progression.md](architectural-condition-progression.md) and [condition-runtime.md](condition-runtime.md). Keep per-building repairs separate from global weather and room schedules. The condition planner validates declarations; the supplied-detail adapter creates separate candidates. Neither implements runtime renovation, persistent damage or SaveGame reconstruction.

## Contents

1. [Observe the project and assign ownership](#1-observe-the-project-and-assign-ownership)
2. [Lock the route and comparison controls](#2-lock-the-route-and-comparison-controls)
3. [Prove a small import and dressing pilot](#3-prove-a-small-import-and-dressing-pilot)
4. [Translate materials deliberately](#4-translate-materials-deliberately)
5. [Layer local surface history](#5-layer-local-surface-history)
6. [Diagnose night lighting and Lumen](#6-diagnose-night-lighting-and-lumen)
7. [Choose repetition and geometry systems](#7-choose-repetition-and-geometry-systems)
8. [Verify foliage as part of the street](#8-verify-foliage-as-part-of-the-street)
9. [Run the actual route and report readiness](#9-run-the-actual-route-and-report-readiness)
10. [Epic documentation](#10-epic-documentation)

## 1. Observe the project and assign ownership

Record the actual engine version, platform and RHI, enabled plugins, project renderer, tracing mode, lighting method, level organization, existing import workflow, target hardware, and available editor/runtime access. Open the matching documentation version before using a feature or API. Avoid changing an established renderer merely because a guide mentions another option.

Define ownership at the resource and field level. Keep Blender authoritative for accepted architectural mesh topology, UVs, dimensions, attachment anchors, and relevant collision sources unless the project already specifies otherwise. Let Unreal own its approved parent materials, instances, lighting, post process, level dressing, and runtime configuration. Record exceptions explicitly, including transforms or material assignments overridden in-engine.

Maintain a source-to-asset map with source revision, stable IDs, Unreal paths, import settings, material slots, pivot/frame conversion, and ownership. Before reimport, list what the importer may replace and what must survive. Reimport one representative changed source in a candidate, inspect slot assignments, transforms, collision, foliage attachment, and decals, then compare protected work. Do not assume all importers preserve the same overrides. Retain the accepted source and target revisions.

Keep generated dressing distinguishable from hand-authored exceptions. Do not regenerate a whole block to change one facade region. Read [unreal-adapter.md](unreal-adapter.md) for the exact executable boundary: `scripts/unreal_detail_apply.py` uses supplied existing meshes, textures, and parent materials to create new candidate actors and material instances; it does not overwrite accepted level content or existing assets. Read its contract before execution rather than inferring an API from this guide.

## 2. Lock the route and comparison controls

Record actual camera poses, FOV convention, aspect ratio, output and internal resolution, travel speed, allowed look directions, and exposure behavior. Include street-to-passage transitions and secondary views that reveal rooflines or reflective facades. Lock neutral inspection and intended presentation configurations separately.

Allocate detail by the near, middle, far, and indirect-influence readings in urban-detail.md. Use the sampled Blender visibility survey as planning evidence, then inspect Unreal visibility. Off-camera geometry can still influence shadows, reflections, skylight occlusion, and views around a bend. Unknown coverage remains a review item.

Bind comparison captures to camera, environment, post process, quality settings, scene revision, and streaming state. A changing exposure, different screen percentage, or editor viewport override can masquerade as a material improvement. Preserve original images and the settings used to produce them.

## 3. Prove a small import and dressing pilot

Choose the smallest fragment that exposes the intended pipeline: a road-visible corner or passage with representative opaque surfaces, a recessed window and interior, an attached service, and any consequential vegetation. Reuse a proven project fragment for a local revision instead of starting a new pilot mechanically.

Import an asymmetric diagnostic feature and a known project dimension through the selected route. Inspect physical size, axes, pivot, winding, normals/tangents, UVs, material slots, instance placement, and collision. Confirm the passage is open in both render geometry and movement collision. Use the importer's version-specific documentation; Epic's FBX pipeline has explicit material-transfer and collision limitations. [U1]

Rebuild or bake unsupported source shading. An exported mesh or automatically generated material does not prove the Blender procedural graph transferred correctly. Keep source files editable; export evaluated copies when appropriate. Capture neutral and intended-lighting comparisons in the target before expanding the city.

Exercise one scoped source revision and one Unreal dressing revision. Reimport the former, preserve the latter according to ownership, and verify the result. If engine access is unavailable, complete the source and manifest preparation, retain the unresolved checks, and report import and runtime behavior as unverified.

## 4. Translate materials deliberately

Use the intake manifest and channel rules in materials.md. Retain source URLs or supplied files, licenses, hashes, physical coverage, map interpretation, and derivative dependencies. Prefer suitable captured bases for prominent surfaces; inspect whether a source contains baked illumination before treating it as base color.

Bake only declared channels with explicit geometry, UV set, cage/projection, tangent basis, padding, and output settings. Inspect seams, grazing angles, and lower mips on the architectural pilot. Preserve the size of tiles, aggregate, coating defects, and grain through resolution changes. A higher-resolution image does not repair incorrect coverage in meters.

Inspect texture import settings rather than accepting filename detection. Use appropriate color encoding for base color and emission; interpret roughness, metallic, normal, height, and masks as data. Verify packed channels individually. Validate an asymmetric normal feature with a directional light and perform any convention conversion once. Epic documents texture color-space, compression, mip, and green-channel controls. [U2]

Create a restrained family of parent materials exposing the controls actually needed: physical tiling, map selection, broad region tint, roughness adjustment, local history masks, wetness, and emission where applicable. Keep paint, exposed metal, and corrosion responses distinct. Material instances can change exposed parameters; static switches introduce shader permutations, so avoid a separate switch combination for every building. [U3]

Compare the same material on a neutral swatch and the real assembly. For flat glazing inspect its reflected surroundings, opening depth, interior, normals, and reflection method. For dark walls substitute a neutral material and inspect lighting/occlusion, then inspect albedo under controlled illumination. Correct the identified cause before using color multipliers to disguise it. Expect matching artistic relationships across renderers, not identical pixels.

## 5. Layer local surface history

Use trims and tiling bases for manufactured repetition, region masks for broad exposure, and authored local patches for recognizable repairs or runoff. Preserve anchors and event order when the underlying mesh changes. Reference-visible marks and replacement boundaries outrank random distribution.

Choose decals when their projection and receiver behavior fit the feature. Epic documents receiver response, projection volumes, sorting, and platform-dependent decal paths. [U4] Keep volumes close to their intended surface; inspect accidental projection onto glass, signs, rails, or adjacent walls. Test overlap and fading at the route's oblique angles.

Use geometry or a fitted mesh detail when a feature needs silhouette, parallax, a material edge, or precise wrapping that a projection cannot supply. Do not stack many broad translucent or decal layers to compensate for a weak base material. Inspect the actual rendering cost before distributing a successful close-up treatment across a block.

## 6. Diagnose night lighting and Lumen

Start with the reference's value hierarchy and plausible source locations. Record source type, color, intensity and its units, size, orientation, and affected architectural region. Keep occupied rooms, dark rooms, curtains, recesses, and reflected exterior light distinct. Do not solve all windows with the same luminous rectangle.

Use a fixed exposure for controlled diagnosis, then test the intended auto-exposure behavior separately along the route. Record global exposure, local exposure, white balance, grading, and bloom. Epic documents manual metering, automatic adaptation, and local exposure as different controls. [U5] Preserve useful darkness and source detail; do not let a passing bright sign unintentionally flatten every shadow through adaptation.

Separate an emissive surface's visible brightness from the illumination required on its surroundings. Epic documents settings-dependent emissive lighting, and Lumen documents inconsistent contribution from small emissive sources. [U6, U7] Inspect the actual source and reflected result in motion. Where a practical light is needed for stable local illumination, align it to the visible fixture, contain spill, and check combined energy rather than blindly adding both contributions.

When Lumen is active, inspect Lumen Scene and Surface Cache views, and the relevant distance-field or hardware-tracing representation. Epic identifies missing cache coverage, unsuitable complex combined interiors, thin-surface distance-field problems, screen-trace dependence, and reflection tradeoffs. [U7] Split or adjust the responsible assembly, source, or representation only after observing the defect. Do not globally raise quality settings or darken albedo to mask leaking light.

Test window and sign reflections from the approach, closest encounter, and departure. Retain off-screen reflection context. Compare a suspected screen-trace-dependent defect using the engine's documented diagnostic controls, restore the intended configuration, and remeasure cost. Keep renderer choices project-specific; Lumen advice is inapplicable when a different lighting path is intentionally used.

## 7. Choose repetition and geometry systems

Treat the following as choices to test in the project, not capabilities provided by the bundled adapter.

| System | Documented purpose | Production decision and required check |
|---|---|---|
| ISM / HISM | Group repeated mesh instances; component-level properties and LOD/culling behavior affect their use. [U8] | Group compatible meshes and materials; inspect regional culling and edit ownership. Test the chosen implementation instead of claiming every group is one draw call. |
| Nanite | Virtualized geometry with automatic detail and streaming; practical limits and feature support remain. [U9] | Test suitable structural geometry on the target platform. Measure material, shadow, instance, and streaming costs; retain appropriate collision and fallback representations. |
| PCG | Build procedural generation from spatial data, points, attributes, filtering, and spawning. [U10] | Constrain generation to authored hosts and exclusions; retain stable identities, seeds, overrides, and repeatable rebuild behavior. Bounds checks do not establish exact mesh clearance. |

Represent variation through shared building and room conditions, not uncorrelated per-instance color. Test per-instance data only where the project material and chosen component actually support it. Keep visibility, reflection, and attachment-critical details out of overly broad culling groups.

The supplied [detail manifest](detail-manifest.md) plans variants for author-supplied slots in `unreal_world_cm`; it does not create placement slots, solve collisions, or generate assets. The adapter does not implement a PCG graph, Nanite conversion, instancing optimizer, foliage system, or automatic material authoring. Use an independently implemented and verified workflow for those features.

Check experimental or beta status against the installed version before adopting newer generation paths. In particular, Epic's GPU PCG documentation distinguishes its procedural-instancing path and associated persistence, collision, and rendering limitations. [U11] Do not infer CPU and GPU generation have equivalent output ownership or runtime support.

## 8. Verify foliage as part of the street

Use the root, support, climate, maintenance, and clearance procedure in urban-detail.md before choosing an engine distribution tool. For occasional hanging plants, authored assemblies may give better placement control than broad scattering. Use Foliage Mode or PCG where the inspected task benefits.

Epic distinguishes instanced Static Mesh Foliage from Actor Foliage and documents culling/LOD behavior, including Nanite-specific differences. [U12] Verify the actual asset path; do not assume all foliage obeys the same fading controls. Check opacity edges, normals, backlighting, shadows, wind bounds, motion stability, and the intended collision. Reduce hidden leaf complexity only after the plant's visible mass and shadow survive. New Nanite foliage features may require separate version-specific evaluation.

## 9. Run the actual route and report readiness

Review the route in the intended runtime configuration at target resolution and speed, including stops, turns, and exposure transitions. Inspect shimmer, moire, ghosting, emissive noise, LOD or culling pops, reflection changes, texture and geometry streaming, foliage motion, and collision. Capture evidence at the problematic timestamps; a beauty still cannot establish temporal quality.

Record hardware, build type, engine version, quality settings, internal resolution, route, capture duration, warm/cold streaming conditions, frame-time distribution, and consequential spikes. Use Unreal's profiling tools to distinguish CPU, GPU, material, shadow, reflection, lighting, and streaming costs; Unreal Insights provides trace capture and analysis. [U13] Derive budgets from the project and target hardware rather than a universal triangle count or frame-rate promise.

Accept expansion after the pilot's recurring defects are resolved. Accept delivery only for the scope actually observed. Retain the editable sources, asset mapping, material dependencies, candidate records, route captures, and measured limitations. Keep target-engine readiness blocked when its required evidence is missing, even if preparation and helper tests pass.

## 10. Epic documentation

These primary sources document engine behavior; the allocation, ownership, and art-direction procedures above are production recommendations. Checked on 2026-11-28. Select the project's engine version because support and defaults change.

| ID | Canonical documentation |
|---|---|
| U1 | [FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine) |
| U2 | [Texture Asset Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine) |
| U3 | [Material Instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine) |
| U4 | [Decal Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/decal-materials-in-unreal-engine) |
| U5 | [Auto Exposure](https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-in-unreal-engine) |
| U6 | [Emissive Material Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-emissive-material-input-in-unreal-engine) |
| U7 | [Lumen Technical Details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) |
| U8 | [Instanced Static Mesh Component](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-static-mesh-component-in-unreal-engine) |
| U9 | [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) |
| U10 | [Procedural Content Generation Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-framework-in-unreal-engine), [PCG Overview](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-overview-for-unreal-engine?lang=en-US) |
| U11 | [PCG GPU Processing](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pcg-with-gpu-processing-in-unreal-engine) |
| U12 | [Foliage Mode](https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine) |
| U13 | [Unreal Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine) |
