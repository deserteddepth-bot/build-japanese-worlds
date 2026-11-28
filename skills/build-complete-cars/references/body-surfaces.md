# Exterior surface construction and visual quality

Use this guide after establishing the vehicle's identity, dimensional skeleton and comparison cameras. It describes a proposed Blender production workflow, not a prevalidated whole-car generator. The same inspection principles can inform other modeling systems, but API and mathematical claims remain specific to the actual representation and tool.

## Contents

1. Separate the quality problems
2. Author the primary body surface
3. Resolve topology and modifiers deliberately
4. Build real boundaries, openings and thickness
5. Handle wheels, tires, glass and lamps
6. Inspect moving reflections and sections
7. Diagnose the cause of a defect
8. Gate the surface and its transfer
9. Prepare a render shell for a selected deformation system

## 1. Separate the quality problems

Track four independent questions: does the form match the reference; is the surface geometrically coherent; does its shading describe that geometry correctly; and does the exported or animated representation preserve the accepted result? A script completing without errors answers none of those by itself.

Do not diagnose every defect as a deficiency in the model's visual intelligence. Typical workflow failures are underconstrained references, wrong camera interpretation, no persistent dimensional skeleton, local edits that damage surrounding surfaces, missing mechanical envelopes, a modifier that changes the evaluated form, and insufficient visual feedback. Establish the observed cause in the current scene. No benchmark in this guide establishes an intrinsic Codex failure rate.

Cars make broad-surface errors conspicuous because their intended appearance often includes long coherent reflections. Smooth shading does not alter a polygonal silhouette; Blender documents that it interpolates shading normals while leaving geometry unchanged. [S1] Therefore a smooth viewport appearance cannot substitute for a shape check.

## 2. Author the primary body surface

Establish the main body volume and cabin envelope before panel gaps, badges, fasteners, treads, stitches or weathering. Resolve hood crown, fender shoulders, roof crown, beltline, wheel-arch relationship, front/rear overhang and bumper masses as connected design decisions. Retain separate named controls for width, height, depth, rake and section shape rather than applying untracked local scales.

Use a small number of useful sections and longitudinal guide curves to organize shape. Inspect whether each section contributes to the intended silhouette and highlight flow. Do not add oscillating control points just to trace every pixel of an uncertain image. A clean editable master surface makes later proportion correction possible without rebuilding all secondary detail.

Classify boundaries before construction: visually smooth continuation, deliberate styling crease, separate panel with a physical gap, trim interface, glazing seat, or open aperture. Do not demand smooth continuity through a real panel gap or soften a deliberate crease until it disappears.

Choose subdivision meshes, explicit polygon surfaces, curves/NURBS, or imported CAD according to the available tools and output. Do not call a polygon asset manufacturing-grade Class A because it has dense topology or clean highlights. Autodesk's Class A guide combines aesthetic, engineering and production requirements and uses several evaluations rather than one beauty image. [S2] This skill's default scope is a visual and optionally articulated asset.

## 3. Resolve topology and modifiers deliberately

Use topology that allows the intended form to be controlled. For subdivision bodywork, place edge flow around shape changes and keep density changes gradual where practical. Put unavoidable extraordinary vertices or irregular transitions where inspection shows they do not pinch a critical reflection region. This is a modeling decision to test, not an all-quad certification rule. A mesh made entirely of quads can still have poor proportions and rippled curvature.

Blender subdivision modifies the geometry; creases and support loops affect its response, and modifier order matters. [S3] Inspect the evaluated surface at the intended render/export level, not only the cage. Keep viewport and render settings explicit. Increasing levels does not remove a poorly designed low-frequency shape.

Use creases, support spacing and bevel profiles intentionally. A single global bevel amount is unlikely to represent every lip, crease, lamp edge and stamped feature. Tie visible edge radii and panel returns to measured or provisional construction dimensions. Check local and object scale before using dimensional modifier inputs. Preserve a source version before applying a topology-changing operation.

Mirror only regions intended to be symmetric. Blender mirrors around the object origin or a specified mirror object and can merge vertices near the plane. [S4] Record the center plane, merge conditions and scope. Inspect the evaluated seam for doubled surfaces, a ridge or a trough. Model fuel/charge ports, exhaust routing, steering-side components, badges and other supported asymmetries separately. A mirror modifier does not prove the source vehicle is symmetric.

Use Booleans where their topology is suitable for the intended representation, with explicit cutters and inspected results. Blender documents solver and manifold limitations. [S5] After cutting a body opening, inspect the rim, resulting faces and highlight flow, especially if subdivision follows. Do not hide a damaged region under trim while leaving a required visible transition broken.

Weighted or custom normals can be useful for particular shading goals, but Blender's Weighted Normal modifier changes custom normals, not the underlying form. [S6] Review the actual geometry with a neutral material and a diagnostic copy using geometric normals when necessary. Keep intentional normal treatment documented and verify it survives export.

## 4. Build real boundaries, openings and thickness

Use an accepted shared body surface to establish neighboring panel shapes, then create controlled separation and appropriate returns. Maintain dependency between panel boundaries and their host form. Record the source of gap width and the intended variation; do not impose one global millimeter value on every vehicle and joint.

For doors, hood and trunk, establish the outer skin, visible edge/return, seal or shut boundary, relevant inner surface, hinge axis and latch interface to the detail level required by the task. When opening is required, a closed-state gap alone is insufficient. Inspect intermediate and extreme poses for collision, exposed missing surfaces, and impossible hinge motion.

For wheel arches, model the opening edge and visible wheel-house depth. Check the tire and suspension envelope rather than treating the front-facing arch outline as sufficient. For grilles and vents, define whether they are open, backed or decorative from evidence; give a visible opening a plausible receiving cavity without inventing an entire hidden system.

Thickness must be observed in evaluated geometry where it matters. Blender's Solidify uses local coordinates, so nonuniform object scale affects the result; its thickness behavior is also topology-dependent. [S7] Inspect tight corners and offset self-intersections instead of treating a Thickness field as proof of a uniform shell. Do not blindly apply scale to a rigged or shared object; make a controlled candidate and recheck dependencies.

Retain required interior light-blocking surfaces and contact geometry. A dark material can conceal an opening from one camera without actually closing it. Use section, underside and open-panel views to expose these shortcuts.

## 5. Handle wheels, tires, glass and lamps

Keep tire, rim, hub, brake rotor and caliper as distinct semantic parts. Use the dimensional conventions in the reference guide. Establish the rotational axis, contact state, rim/tire interface, offset, brake clearance and mounting relationship before spoke detail. Inspect both left and right wheels in the declared pose; mirroring an asymmetric spoke or directional tread may need an explicit orientation decision.

Separate the tire's nominal dimensions from its modeled loaded shape. Do not squash an entire wheel assembly to create a contact patch. Use a controlled tire deformation when required and preserve the rigid rim and hub. Mark its relation to actual tire deformation as a visual approximation unless supported by measured or simulated data.

For glazing, fit the surface to the opening and body curvature. Determine the visible edge, seals, border/frit where supported, and appropriate thickness representation. Check transmission, reflection, interior visibility and grazing angles. A highly reflective shader cannot repair a wrong windshield crown or eliminate an impossible intersection with the dashboard.

Build lamp assemblies as visible layers where close views require depth: outer lens, housing, reflector/projector or other supported internal form, opaque boundaries and lighting elements. Preserve the observed arrangement. An emissive plane may be an accepted distant representation, but must be evaluated at its intended view and motion before being used for a close asset.

Blender's Principled material has separate transmission and coat controls, including a coat layer applicable to lacquer or car paint. [S8] Use these as material mechanisms, then verify them on the actual surface. A default material recipe does not establish a particular paint finish, optical assembly or glass thickness.

## 6. Inspect moving reflections and sections

Retain a fixed diagnostic setup separate from the intended beauty lighting. Use a neutral body material, broad soft illumination, and a simple set of long bright/dark strips that reveal surface flow. Preserve exposure, camera, color-management settings, source dimensions and positions between candidates. Review both broad bands and narrower bands, since they reveal different scales of irregularity.

Autodesk's diagnostic shading uses highlight and zebra-like patterns to reveal inconsistent surface transitions, while its continuity evaluation distinguishes positional, tangent and curvature conditions. [S9, S10] A practical Blender reflection rig is an analogous visual inspection method. It does not automatically measure exact G1/G2/G3 continuity, and a polygonal approximation must not be presented as a certified parametric surface.

Inspect the body while moving the light pattern and while moving the camera. Use a deliberately controlled change so the source of a highlight movement remains understandable. Track each defect in a named region: an unintended kink, ripple, isolated pinch, abrupt width change or mirrored seam. Compare the same feature in wireframe, silhouette and cross-section before choosing a correction.

Keep at least these complementary captures when relevant: reference-matched perspective; orthographic front/side/rear; front and rear three-quarter; grazing flank and hood; roof and wheel-arch reveal; underside or section; and the requested open-panel or articulated poses. Use actual target resolution for the final review and diagnostic crops for local work. A single attractive three-quarter view is insufficient coverage.

Keep color management and exposure explicit. Blender documents that these transforms affect how scene values are displayed. [S11] A brighter exposure, different HDRI, stronger coat or added surface noise must not silently become the reason that a geometry defect appears to disappear.

## 7. Diagnose the cause of a defect

| Observed symptom | Discriminating observation | Correct the responsible layer |
|---|---|---|
| Wrong side silhouette | Locked side/profile view with dimension anchors | Primary shape, camera interpretation or identity mismatch |
| Reflection kink but correct outline | Moving strip lights, section and geometric-normal diagnostic | Surface flow, topology, modifier or normal treatment |
| Center seam ridge | Mirror-plane section and evaluated mesh | Center plane, merge, tangent shape or duplicate geometry |
| Gap pinches or changes unexpectedly | Gap sections and open-panel poses | Panel derivation, return, local thickness or hinge relation |
| Wheel looks plausible but stance is wrong | Axle/track/offset dimensions plus front/rear views | Wheel placement, tire dimensions or ride/load state |
| Glass appears black or flat | Neutral lighting, interior visibility and reflected environment | Geometry, normals, thickness, material or reflection context |
| Reimport changes the accepted highlight | Same camera/light comparison before and after import | Export triangulation, normals/tangents, material translation or scale |

Change one coherent cause group and recapture its affected views. Preserve accepted dimensions and unrelated work. If repeated edits alternate between two failures, revisit the surface layout or evidence instead of adding more local fixes. Prioritize the largest perceptual discrepancy before increasing detail.

## 8. Gate the surface and its transfer

For primary form, require accepted dimensions, reference comparisons and independent reveal views. For surface quality, require actual neutral, highlight and silhouette inspection with named defects resolved to the project's criteria. For construction, require the visible gap, thickness, opening and interface checks appropriate to the requested poses. For transfer, require the real destination representation to preserve the accepted appearance and articulation.

Numerical checks can catch nonfinite coordinates, degenerate geometry, inconsistent orientation, duplicate identities, dimensions and specified clearances. Their coverage must be stated. A closed manifold is not a correct car; an open intended panel surface is not automatically a defect. Topology rules must follow each part's representation contract.

Retain the source cage and modifier stack, the evaluated candidate, useful review renders, material dependencies, and a record of changes. If a target import alters triangulation or shading, diagnose it on a small representative fragment before exporting the whole vehicle again. A passed Blender inspection does not establish the game-engine result.

The package may implement bounded helpers for some checks. Do not imply that this prose itself computes curvature, fits cameras, checks continuous collisions, creates a complete vehicle, or certifies automotive engineering. Record unavailable checks as unverified and deliver the evidence that was actually obtained.

## 9. Prepare a render shell for a selected deformation system

Maintain distinct resources for the visible surface, collision representation, mechanical articulation and solver structure. Their relationships must be explicit, but they need not share topology. A body with attractive reflections is not automatically a good collision mesh or a stable deformable structure. Apply manifold, shell thickness, element quality or node-spacing rules only when required by the selected solver and the particular resource's role.

Choose which parts bend, remain rigid, articulate, detach, fracture or only change material. Separate joints and materials according to those chosen behaviors. Preserve visible jambs, inner panel returns, underside and engine-bay boundaries that become exposed after movement or damage. Give each detachable part a defined attachment to its host, and retain the mapping between solver IDs and visual parts.

BeamNG provides one concrete example: its flexbodies bind visual mesh vertices to groups of physical nodes, and the mapping can produce missing or stretched regions when the support is unsuitable. [S12] Its mesh-splitting guidance separates detachable or independently moving parts and supports distinct damage-material behavior. [S13] These are BeamNG-specific mechanisms, not a universal Blender-to-Unreal recipe. The same scene cannot be declared ready for a different deformation solver merely because it follows those conventions.

For the chosen system, test a small representative panel/attachment assembly before building the whole damage model. Evaluate deformation in the actual solver through moderate bending, severe deformation, relevant joint motion and any allowed break event. Check binding coverage, spikes, inverted folds, gaps that should stay connected, parts that should separate, exposed backs, shading-normal behavior, stretched UVs, labels and material transitions. Record whether geometry is actually damaged or only displaced by an artistic effect.

Design density and edge flow to retain the required deformed silhouette and material reading. Extra subdivisions do not automatically improve a node-bound result; BeamNG's modeling guidance explicitly connects mesh density and edge flow to deformation behavior. [S14] Do not impose its exact conventions on another solver. Use solver-specific evidence and controlled deformation tests to choose density, structure, binding and collision representation.

Treat glass, painted panels, elastomer seals, tires, rigid lamp internals and structural members as separate behavior decisions. Do not assign every material the same soft-body response. A breakable-glass material swap, mesh fracture, rigid detachment and deforming shell are different outputs and require different tests. After deformation, recheck both the visual shell and the collision/solver state rather than accepting a convincing still frame.

## Primary sources

Checked 2026-11-28. These sources establish software mechanisms and surface-inspection concepts; the proposed vehicle workflow above still requires project execution and review.

- **S1:** [Blender shading](https://docs.blender.org/manual/en/latest/scene_layout/object/editing/shading.html).
- **S2:** [Autodesk, Understanding Class A Modeling](https://help.autodesk.com/cloudhelp/2022/ENU/Alias-Tutorials/files/GUID-64611955-D2CC-44F2-98F0-D4F1FE931D8B.htm).
- **S3:** [Blender Subdivision Surface](https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/subdivision_surface.html).
- **S4:** [Blender Mirror](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/mirror.html).
- **S5:** [Blender Boolean](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/booleans.html).
- **S6:** [Blender Weighted Normal](https://docs.blender.org/manual/en/5.0/modeling/modifiers/normals/weighted_normal.html).
- **S7:** [Blender Solidify](https://docs.blender.org/manual/en/5.0/modeling/modifiers/generate/solidify.html).
- **S8:** [Blender Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html).
- **S9:** [Autodesk diagnostic shading](https://help.autodesk.com/cloudhelp/2026/ENU/Alias-Reference/files/Visualization-menu/GUID-9827166C-1FEC-4C74-A41D-DA808D5EA511.html).
- **S10:** [Autodesk surface continuity](https://help.autodesk.com/cloudhelp/2026/ENU/Alias-Tool-Palette-Reference/files/Evaluate-palette/GUID-28B3968E-BD93-408C-8ACC-2639D55ABA52.html).
- **S11:** [Blender color management](https://docs.blender.org/manual/en/4.3/render/color_management.html).
- **S12:** [BeamNG flexbodies](https://documentation.beamng.com/modding/vehicle/sections/flexbodies/).
- **S13:** [BeamNG final mesh splitting](https://documentation.beamng.com/modding/vehicle/vehicle-art/final-mesh-splitting/).
- **S14:** [BeamNG vehicle modeling](https://documentation.beamng.com/modding/vehicle/vehicle-art/modeling/).
