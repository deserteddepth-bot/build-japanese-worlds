# Automotive materials, lighting and appearance verification

Use this guide after the relevant surface shape and assembly are credible. Match the specific vehicle, finish, condition and lighting references. Keep manufacturing structure, material response, use history and current wet/damaged state distinct.

Use [vehicle-material-research.md](vehicle-material-research.md) to establish the substrate/coating/process evidence and acquire suitable maps. Use [vehicle-condition-progression.md](vehicle-condition-progression.md) for wrecks, repairs and upgrades, and [condition-runtime.md](condition-runtime.md) to bind persistent appearance to actual assets and gameplay. This guide owns shading and comparison, not the physical meaning of a repair.

## Contents

1. Lock appearance comparisons
2. Build a material manifest
3. Resolve material families
4. Preserve physical scale and stable mapping
5. Check night, motion and damage
6. Transfer to the target renderer
7. Primary sources

## 1. Lock appearance comparisons

Retain neutral diffuse, broad studio reflection, narrow moving light-band and intended scene views. Match camera, crop, exposure, white balance, view transform and background before attributing every pixel difference to the material. Photograph colors include illumination, reflections and image processing. Record whether a sampled color is display-encoded or scene-linear.

Start by classifying the error: silhouette/depth, normal orientation, material identity, reflection environment, texture scale, light intensity, exposure or grading. Substitute a neutral diagnostic shader when helpful, then restore the material and compare. Do not conceal waviness with extreme roughness or reduce glass transmission solely to hide a missing cabin.

Use the installed Blender version's actual shader sockets and renderer. Query available properties before scripting. Current documentation describes the feature; it does not establish that every historical version or target engine implements the same inputs or visual response.

## 2. Build a material manifest

For every consequential material, retain its stable ID, host parts, source images or asset URLs, permitted use, physical coverage, color/data interpretation, channel packing, normal convention, UV/projection frame, source hashes, derived maps and intended runtime representation. Give small critical parts deliberate materials instead of inheriting the nearest body shader.

Use suitable captured textures where they improve fidelity, and inspect them for baked illumination, seams, inconsistent scale and unusable glare. A scan of the wrong process is not automatically better than a controlled procedural material. Keep reference-visible marks fixed; restrict procedural variation to allowed regions and parameters.

## 3. Resolve material families

| Family | Questions to resolve | Diagnostic view |
|---|---|---|
| Body paint | Pigment/flake appearance, coating layers, local roughness, repaired region, orange peel scale, exposed substrate if damaged | Long highlight sweep plus diffuse color comparison |
| Painted or molded plastic | Surface finish, grain, mold separation, edge treatment and contrast with adjacent metal | Grazing light and close silhouette |
| Bare, anodized or plated metal | Actual coating and directional finishing, machining/casting detail, polished versus rough zones | Directional light moved around the part |
| Tire and rubber | Sidewall versus tread, lettering, bead/shoulder profile, contact wear and nominal size | Wheel package at player distance and a close reference crop |
| Glazing | Curvature, thickness/proxy convention, tint/absorption, seals, interior and reflected surroundings | Exterior through-glass, cockpit and oblique views |
| Lamps | Outer lens, internal housing/reflector, source geometry, emissive area, apparent color and surrounding light | Unlit construction view and intended lit/night state |
| Upholstery and trim | Panel patterns, grain/weave, seams, padding transitions, piping and attachment | Cockpit scale with a revealing side light |
| Engine bay and underside | Casting, heat shields, hoses, painted parts, fasteners, labels and localized use history | Open hood and underside inspection with neutral light |

The word "metallic" in a finish name does not by itself specify the shader's metal parameter. Resolve the coating and flake model from the material and target renderer. Preserve the different responses of intact coating, exposed metal, oxide and deposits. Blender's Principled shader exposes coat, transmission and other layers; use those documented controls intentionally rather than stacking unexplained brightness multipliers. [M1]

Keep flake, orange peel and fine grain below their appropriate physical and screen scales. Verify that a high-frequency normal does not turn the whole car into glitter or produce crawling highlights. Large dents, panel returns and thick tread features need an appropriate geometric representation when they change silhouette or parallax. Blender distinguishes shading-only bump from actual geometric displacement; using bump does not move collision geometry. [M2]

Model glass as the selected renderer expects. A thin approximation may be appropriate for a tested distant asset; inspect close windshield curvature, seals, edge visibility and interior reflections separately. Do not infer safety-glass layer construction from appearance alone. Separate required damage pieces and bindings according to [soft-body-game.md](soft-body-game.md).

For headlights and instrument lighting, separate the visible source, lens response, illumination, bloom and exposure. Build readable unlit housings before turning on emission. Match source placement and shape, then test surrounding light and reflections in the intended renderer. An emissive texture alone does not establish the intended local illumination.

## 4. Preserve physical scale and stable mapping

Choose texture density from the intended cockpit, chase, inspection and damage views. Maintain the size of grain, weave, tread, flakes and labels when changing image resolution. Use repeatable measured or authored mapping frames. Inspect UV stretching on the fender crown, windshield, seat bolsters and hose bends rather than only on a flat swatch.

Store layer masks, accepted seeds, component IDs and mapping dependencies. A random seed cannot prevent a dirt mask sliding after a UV re-layout. Define which layers follow the part, which represent world exposure and which are generated by runtime damage. Recheck their ownership when a panel moves, detaches or changes topology.

Use manufacturing and use history to correlate variation: a replacement panel, refinished wheel, steering-wheel contact region, seat ingress zone or local fluid staining. Follow the reference's actual cleanliness. Do not add dirt everywhere as a default realism technique. Keep damage-related fresh exposed surfaces distinct from long-term wear.

## 5. Check night, motion and damage

Review the same material in the intended light and a neutral setup. Lock a controlled exposure for diagnosis, then test gameplay adaptation and grading separately. Preserve useful shadow structure inside the wheelhouse and cabin; blanket black fill or uniform ambient lift can erase the modeled depth.

Play the actual vehicle/camera motion at target resolution. Inspect specular shimmer, normal-map aliasing, tire moire, translucent sorting, window reflections, emissive noise and temporal ghosting. Compare different roughness and geometry causes before increasing global render quality. Keep frame timestamps and relevant crops for repeatable review.

For damage, inspect intact, intermediate and severe required states. Check stretched UVs, smoothed normals across broken seams, floating decals, glass binding, newly exposed inner surfaces, reversed faces and detached-part material ownership. A material that works on the intact body is not automatically acceptable on deformed or separated parts.

## 6. Transfer to the target renderer

Retain editable Blender material sources and bake or rebuild unsupported graph operations deliberately. Record bake geometry, tangent basis, UV set, cage/projection, padding, color space and map packing. Inspect an asymmetric normal test under directional light and perform any convention conversion exactly once.

Prove one body panel, wheel/tire, glazing/cabin region and engine-bay assembly in the actual destination before transferring the complete car. Check material slots and reimport ownership. Keep runtime material overrides stable when changing the source mesh. Shader appearance, transparency, displacement, reflection and deformation capabilities need target-specific evidence; a successful FBX import is not a material match.

Use [rigging-and-handoff.md](rigging-and-handoff.md) for runtime resources and [quality-gates.md](quality-gates.md) for acceptance. This guide supplies procedures, not a captured PBR library, automatic shader converter or photorealism classifier.

## 7. Primary sources

Checked 2026-11-28. Match the documentation to the installed version.

- **M1:** [Blender 4.3 Principled BSDF](https://docs.blender.org/manual/en/4.3/render/shader_nodes/shader/principled.html), for documented material layers and inputs.
- **M2:** [Blender displacement](https://docs.blender.org/manual/en/latest/render/materials/components/displacement.html), for bump versus actual geometry displacement and its costs.
- **M3:** [Epic physically based materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine), for destination material-input interpretation.
- **M4:** [Epic Texture Asset Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine), for actual texture import, color and data settings.

The diagnostic, source-management and art-direction procedures above are recommendations to execute and verify on the actual asset. These pages do not establish the exact properties of a photographed paint or interior material.
