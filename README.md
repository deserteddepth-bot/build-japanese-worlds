# Japanese Worldbuilding for Blender

An agent skill for building and revising Japanese architectural environments in Blender from reference images, existing roads, and scene files. It combines architectural and material workflows with executable geometry checks, conditional camera fitting, dependency tracking, and a parameterized facade study.

The focus is buildings, roads, elevated passages, facades, drainage, services, and urban surroundings. Vehicle and character modeling are outside its scope.

![Authored facade construction study rendered in Blender](docs/images/facade-study.png)

*Actual Blender render of the included construction study. The dimensions are authored assumptions and the materials are diagnostic approximations. This image demonstrates an assembly, not a reconstructed Japanese location or a scanned-material realism benchmark.*

## What is included

| Component | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | Main agent workflow and routing into the specialist guides |
| [Architecture](references/architecture.md) and [visual craft](references/visual-craft.md) | Reference analysis, spatial relationships, assemblies, local identity, and useful inspection views |
| [Materials](references/materials.md) | PBR intake, physical scale, fading, corrosion, deposits, wetness, and stable mapping |
| [Camera fitting](references/reference-fitting.md) | Bounded pose refinement from supplied 3D/2D correspondences, known intrinsics, and a plausible seed |
| [Clearance](references/clearance.md) | Read-only intersection checks between supplied convex volumes and supported evaluated obstacles |
| [Facade study](references/assembly-study.md) | Deterministic opening, wall, cladding, frame, sill, roof edge, gutter, downpipe, and ground inlet |
| [Dependencies](references/dependencies.md) | Declared dependency snapshots and selective evidence invalidation after changes |
| [Verification](references/verification.md) and [runtime](references/runtime.md) | Scoped evidence, acceptance, candidate preservation, and engine handoff |
| [Procedural contracts](references/procedural-contracts.md) | Explicit parameters, attachment interfaces, stable identities, and coordinated agent work |
| [Sources](references/sources.md) | Primary documentation and research behind the methods |

## Install for Codex

Keep the complete package together; the skill references its guides, scripts, and default asset configuration by relative path.

For a user-level Codex installation:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/deserteddepth-bot/build-japanese-worlds.git \
  ~/.agents/skills/build-japanese-worlds
```

For a project-local installation, place the repository in `.agents/skills/build-japanese-worlds` inside that project. Start a new agent session after installation. See the [official skills documentation](https://developers.openai.com/codex/skills/) for the discovery behavior of your current Codex surface.

Then invoke it by name and supply the actual scene and references:

```text
Use $build-japanese-worlds with my reference images and existing road.
Preserve the road, identify measured and assumed dimensions, and build one
representative architectural fragment. Inspect neutral, intended, oblique,
and section views before expanding. Report the actual checks and unresolved
assumptions.
```

Other agents can use the Markdown workflow and Python helpers if their environment exposes the necessary file, Blender, and image-inspection tools. Compatibility with every agent runtime has not been established.

## Runtime requirements

Blender-facing tools run inside Blender. The host tools run in ordinary Python. Installing the skill does not install Blender, provide a live Blender connection, or install a target game engine.

| Tool | Runtime |
|---|---|
| `blender_probe.py` | Blender Python; read-only observation |
| `blender_clearance.py` | Blender Python; read-only supplied-volume checks |
| `build_facade_study.py` | Blender Python; creates a new candidate file |
| `dependency_graph.py` | Host Python standard library |
| `evidence_tools.py` | Host Python; Pillow additionally required for image-mask comparison |
| `camera_fit.py` | Host Python with NumPy and SciPy |

Development checks were executed with Blender **4.3.2**. The host environment used Python **3.12.14**, NumPy **2.3.5**, SciPy **1.17.0**, and Pillow **13.0.0**. [requirements.txt](requirements.txt) records those tested Python package versions. The scripts' narrower runtime and input contracts are documented in their guides.

An isolated host environment can be prepared with:

```bash
python -m venv .venv
# Activate .venv using the command for your operating system, then:
python -m pip install -r requirements.txt
```

The standard-library dependency helper does not require that package installation.

## Build the included construction study

The following example uses a fresh output directory. Replace the two paths with real absolute paths. Keep `--python-exit-code 1` before `--python` so script errors propagate to the process status.

```bash
STUDY_SKILL=/absolute/path/to/build-japanese-worlds
STUDY_RUN=/absolute/path/to/new-study

blender --background --factory-startup --python-exit-code 1 \
  --python "$STUDY_SKILL/scripts/build_facade_study.py" -- \
  --mode candidate --operation-id study-001 \
  --output "$STUDY_RUN/candidate.blend" \
  --report "$STUDY_RUN/execution.json" \
  --render-dir "$STUDY_RUN/renders" --resolution 800 --samples 64
```

The generator writes a candidate, an execution report, and four rendered views. Existing destination files are refused. See the [assembly guide](references/assembly-study.md) for partial parameter updates, ownership, material binding, and failure handling.

![Capped cutaway of the facade assembly](docs/images/facade-section.png)

*The section uses derived mesh copies and a technical cap color. The source assembly remains intact. Glazing uses an explicitly documented inspection proxy; final material validation is separate.*

## Run the portable checks

From this repository:

```bash
python tests/test_dependency_graph.py
python tests/test_evidence_tools.py
```

The included suites cover **25 dependency scenarios** and **22 evidence scenarios**. They create temporary fixtures and can be repeated without placing generated reports in the checkout. The evidence suite requires Pillow; neither suite requires Blender.

The specialist guides also describe development checks performed with Blender and the camera fitter, including instance transforms, containment, crop conventions, scoped assembly edits, and candidate preservation. Those larger development fixture suites are not included in this initial publication. The two portable suites do not stand in for those scene-level checks.

## Scope and limitations

The camera helper requires supplied correspondences, known pinhole intrinsics, a plausible seed, and supported noncoplanar geometry. It does not detect landmarks, calibrate an unknown lens, or recover hidden building depth from one photograph.

The clearance helper checks supported obstacles against supplied convex cells. Actual coverage of a curved road sweep, authored margins, render-only geometry, and target-engine collision need their own evidence. Unsupported overlap is reported as unverified.

The dependency helper covers explicitly declared inputs. It does not automatically discover every Blender material, external image, or unsaved GUI change.

The facade study is a bounded construction specimen with diagnostic materials and no production UV layout. This repository contains no captured PBR library, district photography, finished Japanese environment kit, or verified Unreal integration.

An executed operation, a passing check, and a ready project stage have distinct meanings throughout the workflow. Use actual renders and scene evidence before making visual-quality claims.

## Feedback

Useful reports include the Blender/Python version, the invoked helper, a minimal input or reproduction, expected behavior, actual report status, and a relevant render when appearance is involved. Keep scene-quality observations separate from numerical or file-handling defects.

Developed by [Šime Bilić](https://github.com/deserteddepth-bot) with AI-assisted implementation and review. The source guides credit external documentation and research; no third-party textures, photographs, or dependency code are bundled.

## License status

A reuse license has not yet been selected for this initial publication. No open-source license is implied by the repository being public.
