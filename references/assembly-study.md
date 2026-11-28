# Parameterized facade construction study

Use `scripts/build_facade_study.py` to inspect and adapt a small, authored assembly before constructing a larger kit. Read architecture.md for reference fitting and materials.md for actual PBR intake. This specimen has no supplied district photographs or measurements. Its dimensions are design assumptions, its materials are diagnostic approximations, and its execution does not establish Japanese authenticity, scanned material fidelity, structural adequacy, or a finished hyperreal environment.

## Contents

1. Supported construction grammar
2. Candidate commands and outputs
3. Scoped updates and identity
4. Mapping and material replacement
5. Render and inspect
6. Executed exercise and remaining limits
7. Primary API references

## 1. Supported construction grammar

Work in meters with the facade facing negative Y and Z vertical. The active source scene must have `scale_length = 1`; the tool declines other scales instead of silently rescaling a project. Its default 4.8 m by 3.65 m fragment contains one rough opening, a bounded room proxy, a shallow roof, and a service route. Adapt this grammar only when the project calls for these relationships.

| Assembly | Construction and dependencies |
|---|---|
| Host wall | Four disjoint mesh regions surround a real rectangular opening. The opening is not a dark plane on a solid wall. Width, height, sill level and center drive the four regions. |
| Cladding | A fixed row/column grid is clipped against the opening. A partly intersected cell retains one semantic identity and contains its remaining solid regions. Joints have real width and depth. |
| Window | Separate jamb and head linings, outer frame, central mullion, two sash profiles, perimeter and glass seals, two 6 mm glass parts, and a shallow room proxy. Profile and setback parameters must fit inside the wall. |
| Water edges | A sloped sill has a modeled underside drip recess. The head flashing has an upstand and a projecting folded drip. A seal beds the frame onto the sill. |
| Ground | A plinth meets a paved patch at zero elevation. Pavers and their substrate contain a real inlet opening; a rim, basin, and small grate surround the downpipe outlet. |
| Roof and service | A shallow roof falls toward an open gutter. The gutter floor and walls fall to an outlet flange and collar; the downpipe continues through a bent shoe to the inlet. Three brackets have wall plates, stand-offs, and clamps. |
| Review section | Derived mesh copies are cut at an X plane and capped in a technical display color. Source meshes are not clipped. This reveals head, glazing, sill, wall depth, roof, floor, and interior proxy relationships. |

The dimensions and range checks define this specimen's useful operating range, not local building rules. Parameters include facade dimensions, wall thickness and plinth height, rough opening dimensions and position, frame profile/depth/setback, panel module and joint width, room depth, service margin, and diagnostic paint fading. Reject openings that eliminate the required piers, frames that cannot fit the wall, or panel modules leaving a tiny outer sliver. Do not present these authored limits as measurements or code requirements.

## 2. Candidate commands and outputs

Run in a background candidate process. Resolve the two variables below to real absolute paths. Use a new output, report, and render directory for each operation.

```bash
STUDY_SKILL=/absolute/path/to/build-japanese-worlds
STUDY_RUN=/absolute/path/to/project/study_001
blender --background --factory-startup --python-exit-code 1 \
  --python "$STUDY_SKILL/scripts/build_facade_study.py" -- \
  --mode candidate --operation-id facade-study-001 \
  --output "$STUDY_RUN/candidate.blend" \
  --report "$STUDY_RUN/execution.json" \
  --render-dir "$STUDY_RUN/renders" --resolution 800 --samples 64
```

To update a saved candidate, provide a partial JSON patch such as:

```json
{
  "assembly_id": "facade-study",
  "window_width_m": 2.60,
  "window_height_m": 1.75
}
```

```bash
blender --background "/absolute/project/study_001/candidate.blend" \
  --python-exit-code 1 \
  --python "$STUDY_SKILL/scripts/build_facade_study.py" -- \
  --mode candidate --operation-id facade-study-002 \
  --config "/absolute/project/window-change.json" \
  --output "/absolute/project/study_002/candidate.blend" \
  --report "/absolute/project/study_002/execution.json" \
  --render-dir "/absolute/project/study_002/renders"
```

For an existing assembly, a partial patch merges into the complete accepted configuration stored on its mapping anchor. For a new assembly ID, it starts from `assets/facade-study.json`. Unknown parameters and unresolved material bindings fail. Reuse the same assembly ID for an update; choose a new ID for a second independent specimen. An existing assembly's project seed is immutable. Create a new ID when reseeding is intentional.

`--mode candidate`, `--operation-id`, `--output`, and `--report` are required. Candidate and report must use `.blend` and `.json` extensions. Existing output files and render directories are refused, as are symbolic links in output-path components before path resolution. Resolved paths may not collide with a source, configuration, or defaults file. The tool verifies the loaded source file's SHA-256 after generation, stages a copy under a fresh temporary name in the destination directory, and publishes it with an exclusive filesystem link. A target created during rendering therefore causes failure rather than replacement. The temporary file and its Blender backups are cleaned up. This route requires hard-link support in the destination filesystem; it fails safely if that operation is unavailable. It does not promote candidates or overwrite a working source. Do not run it against an unsaved interactive session as a substitute for a candidate process.

The success report uses schema `1.0`, `status: executed`, the requested operation ID, a fresh run ID, generator and Blender versions, complete resolved configuration, created/updated/unchanged/removed part IDs, material roles and provenance, a covered snapshot, candidate hash, source preservation, and render paths and hashes. The report is an execution record, not a passed realism or construction gate. Require successful process exit and a fresh matching report. Input or runtime errors raise and exit nonzero with `--python-exit-code 1`; some failures happen before a report exists. Partial render files do not establish success. Report creation is also exclusive; a failure after candidate publication can leave a candidate without a complete report. Inspect partial outputs and start a fresh operation rather than accepting them as success or overwriting them automatically.

## 3. Scoped updates and identity

The generator tags its own collection, objects, meshes, materials, and review scenes with owner, assembly, and semantic role properties. Main objects also carry `persistent_id` and persisted deterministic variation seeds reserved for later part variants. The current diagnostic appearance uses material-role seeds and the shared spatial anchor. A part's ID follows its architectural role, such as `facade-study/window.sill` or `facade-study/cladding.r003.c007`. The row/column grid stays anchored when the window changes.

An unchanged source part keeps its object and mesh datablocks. Changed parts replace only their owned mesh; newly hidden cladding cells are removed only when they carry this generator's ownership and assembly tags. An unowned object is preserved even when it is inside the generator's collection or has a similar name. Duplicate owned identities are rejected. Manually edited owned source meshes and individual generated-part transforms are rejected rather than silently reconciled. Move or rotate the unit-scale mapping anchor to place the whole fragment; review cameras and lights follow that transform. Keep manual exceptions in separate, unowned objects or extend the grammar deliberately.

The dependency boundary is explicit:

| Change | Expected affected source content | Expected unaffected content |
|---|---|---|
| Window width/height/center/sill | Host regions, intersected panel cells, reveal/window profiles, room proxy, blinds | Roof, pipe route, brackets, ground inlet, paving, plinth, accepted material seeds and mapping frame |
| Facade width/height | Host and panel extent; dependent roof/service/ground dimensions | Existing semantic identities and seeds where the role still exists |
| `paint_fade` | Only the diagnostic paint material recipe shared by coated roof/service/flashings | All source mesh geometry and non-paint material recipes |
| Material binding | Assignments for the specified role | Supplied material node graph; geometry; other roles |

Review section copies are deliberately derived and rebuilt. Binary `.blend` equality is not an idempotence promise. The `snapshot()` helper covers source mesh geometry, identity, assignment, variation seed, source material recipe/seed, and mapping transform. It does not certify every Blender property, linked library, animation state, node graph, or external dependency.

## 4. Mapping and material replacement

The diagnostic materials use one stable Empty as their object-coordinate anchor. One coordinate unit is one meter; resizing an opening does not scale or reseed unrelated surfaces. Mild broad tint variation and submillimeter bump are deliberately restrained. Local corrosion is confined to eligible service hardware and is only a procedural look-development hypothesis. The seed and material role persist across parameter edits.

The glass recipe is an explicitly labeled thin-sheet Fresnel/transparency inspection proxy. The two separate 6 mm glass meshes remain present, but the diagnostic shader does not solve refraction, laminated construction, absorption, or caustics. Use it to inspect opening depth and interior geometry. Replace it for final material validation.

Load actual PBR recipes and their inspected dependencies into the candidate, then bind existing materials by exact name:

```json
{
  "material_bindings": {
    "cladding": "Supplied_Ceramic_Cladding_v3",
    "paving": "Supplied_Paving_v2",
    "glass": "Reviewed_Window_Glass"
  }
}
```

Supported roles are `core`, `cladding`, `plinth`, `frame`, `seal`, `glass`, `paint`, `bracket`, `interior`, and `paving`. Bindings are references: the generator does not rewrite supplied nodes, invent a license or physical coverage, download textures, or validate normal conventions. Follow materials.md for provenance, channel interpretation, physical size, normal basis, relief and packing. Retain the supplied manifest and source hashes separately.

These meshes do not include production UV layouts. Use the recorded meter-based anchor for a compatible object projection, or author and verify UVs in a separate mesh derivation. A supplied UV-dependent shader is not validated simply because its material name resolves. Directional tile patterns, pipe mapping, tangent-space normals, and export baking need explicit checks. A later parameter regeneration replaces an owned changed mesh, including manually added UV data; incorporate persistent UV generation into the grammar before relying on it.

## 5. Render and inspect

`--render-dir` produces four actual PNGs and leaves four locked review scenes in the candidate. Select `JW::<assembly_id>::neutral`, `intended`, `oblique`, or `section` in Blender to inspect them; the original scene and its camera are retained. Without `--render-dir`, the review scenes are still prepared but rendering is unexecuted.

| File | Inspect |
|---|---|
| `neutral.png` | Opening proportions, panel continuity, frame fit, sill/head edges, mounting and ground contact under diffuse neutral lights |
| `intended.png` | The same camera with warmer directional lighting; assess readability and response without changing the geometry contract |
| `oblique.png` | Reveal depth, pipe offset and brackets, gutter/roof thickness, room containment and ground inlet |
| `section.png` | A real capped cutaway through the opening; the cap color is technical display notation, not a proposed finish |

Review settings use Cycles CPU, AgX, fixed exposure, and controlled area lights. Denoising is disabled because the executed Blender 4.3.2 build lacks OpenImageDenoise. Judge the PNGs at native size; raise samples only when remaining path noise prevents a decision. Use a separate close view when a 6 mm joint, sill drip recess, or bracket attachment is not sufficiently resolved in an overview. The prepared orthographic cameras suit construction inspection and do not replace a project's route camera.

Keep a useful rejected render with a cause-and-correction note. During development, the initial refractive glass produced severe sampling grain that obscured interior depth; the inspection proxy made that depth assessable without changing the window geometry. The early oblique camera also cropped the roof and was widened. Do not describe the cleaner inspection shader as a validated final glazing material.

## 6. Executed exercise and remaining limits

The accompanying development exercise was run in actual Blender 4.3.2. It generated a candidate, repeated the same configuration, enlarged the rough opening from 2.20 × 1.55 m to 2.60 × 1.75 m, saved a second candidate, and rendered the locked views. It compared source mesh records, stable IDs, material/variation seeds, mapping transform, and unrelated object/mesh datablock identities. A user-owned sentinel mesh was placed inside the generated collection to test preservation. The source file was hashed before and after the candidate operation.

The exercise also sampled rays through the actual host-wall and cladding meshes, repeated the variant to check idempotence, changed only the diagnostic paint-fade parameter, and bound an existing synthetic material without rewriting its graph. Retain the actual operation report and exercise evidence with each project; this description does not turn an unexecuted future run into a pass.

Focused file-preservation checks exercised output, report and render-directory symlinks; source-path collision; a target arriving after initial preflight; a report arriving after preflight; temporary cleanup; and exclusive candidate publication. A partial configuration retained the saved opening dimensions. These cases verify the implemented no-clobber behavior; they are not a cross-process project lock or a promotion system.

The specimen is useful for construction depth, assembly dependencies, local changes, and diagnostic material assignment. It does not model a full occupied building, waterproofing system, window operability, thermal breaks, engineered fasteners, tested drainage capacity, local code compliance, or a verified regional typology. Its small capped section is a visual construction check. Its simplified interior, sparse reflection context, absent production UVs, and procedural surfaces prevent a claim of finished architectural realism. There are no vehicles or character models.

## 7. Primary API references

Consult the installed runtime first. The implementation was exercised against Blender 4.3.2; the following Blender sources informed the data construction, mapping and section operations:

- [Mesh.from_pydata and Mesh.validate](https://docs.blender.org/api/4.3/bpy.types.Mesh.html): build explicit geometry and validate it; `from_pydata` does not itself reject all invalid mesh data.
- [ShaderNodeTexCoord.object](https://docs.blender.org/api/4.3/bpy.types.ShaderNodeTexCoord.html): use a specified object as the texture-coordinate anchor.
- [BMesh operations](https://docs.blender.org/api/4.3/bmesh.ops.html): recalculate normals, bisect derived meshes and fill their cut boundaries.
- [Blender's mesh-validation tests](https://projects.blender.org/blender/blender/src/branch/main/tests/python/mesh_validate.py): examples of `Mesh.validate` behavior. The live development branch is contextual, not the tested runtime version.

These are API sources, not evidence for Japanese building dimensions or the physical accuracy of the authored assembly.
