# Japanese Worldbuilding for Blender and Unreal

Part of [Matterwright](../../README.md). This package remains independently installable as `build-japanese-worlds`. For a shared car and environment scene, use the [combined-project guide](../../docs/combined-projects.md).

This skill was developed to address the practical problems we encountered when using Codex to build architecture in Blender from 2D references: uncertain depth and proportions, missing construction logic, inconsistent materials, and changes that execute successfully but fail when the actual scene is inspected.

It gives the agent a repeatable process for researching references, making spatial assumptions explicit, building connected architectural systems, measuring geometry, inspecting renders, and correcting the result. The package combines that workflow with executable geometry checks, conditional camera fitting, dependency tracking, and a parameterized facade study. It now adds sampled road-view inspection, deterministic architectural detail plans, and an Unreal candidate adapter for supplied assets, supported by guides for physical materials, night lighting, inhabited windows, and plausible vegetation.

Material research and condition progression extend that workflow to the same building across maintenance, partial repair and renovation. The agent identifies substrates and finishes, preserves bounded repair history, and validates declared transitions without resetting unrelated geometry, surface marks or room use. Read the [suite analysis](../../docs/materials-and-progression.md), [material research](references/material-research.md), and [architectural progression](references/architectural-condition-progression.md).

**Japanese architecture is the starting specialization. The underlying method can be adapted to other architectural traditions.** Give the complete package to your preferred AI agent, supply relevant references, and ask it to research the target architecture and adapt the regional assumptions. Automated modeling requires an agent with file access, Blender execution, and image-inspection tools; the adaptation process is explained below.

The focus is buildings, roads, elevated passages, facades, drainage, services, and urban surroundings. Vehicle and character modeling are outside its scope.

![Authored facade construction study rendered in Blender](docs/images/facade-study.png)

*Actual Blender render of the included construction study. The dimensions are authored assumptions and the materials are diagnostic approximations. This image demonstrates an assembly, not a reconstructed Japanese location or a scanned-material realism benchmark.*

## Why this skill exists

In a reference-based modeling task, the agent has to connect what is visible in an image with how the place could work in three dimensions. A facade can match one camera while its building is too shallow. A road can appear to enter a tower while a floor slab blocks its passage. A convincing material can lose its scale or move its stains after a geometry edit. These are the kinds of failures this workflow is designed to address.

| Problem in the workflow | How the skill addresses it |
|---|---|
| Uncertain scale, proportions, and depth from a 2D image | Separate observed, measured, inferred, and assumed values; use credible dimensional anchors; compare camera and massing hypotheses before adding detail. See [architecture](references/architecture.md) and [reference fitting](references/reference-fitting.md). |
| Disconnected architectural parts or implausible hidden geometry | Define relationships between routes, envelopes, supports, floors, openings, facade systems, drainage, and services. Check how assemblies fit using sections and revealing views. See [architecture](references/architecture.md) and [visual craft](references/visual-craft.md). |
| Roads or openings that look connected but are obstructed | Establish entry, interior, and exit along a continuous route; check relevant obstacles and require separate evidence that the supplied clearance volumes cover that route. See [clearance](references/clearance.md). |
| A script succeeds, but the visual result misses the reference | Observe the actual scene, render comparable views, inspect visible discrepancies, and distinguish execution success from a passed check. See [verification](references/verification.md) and [runtime](references/runtime.md). |
| Generic surfaces, incorrect texture scale, or arbitrary weathering | Research material identity, preserve physical feature scale, and give fading, corrosion, runoff, and repairs a location, cause, and history. See [materials](references/materials.md). |
| Facades look flat or detail is spent where the player cannot see it | Survey authored route samples, preserve visible construction depth, and retain indirect shadow/reflection contributors. Unknown visibility remains a review priority. See [road visibility](references/road-visibility.md) and [urban detail](references/urban-detail.md). |
| Random windows, paint, repairs, or foliage destroy architectural coherence | Use explicit reference constraints, stable identities, correlated building/room states, and rooted vegetation declarations. The [detail planner](references/detail-manifest.md) selects only supplied alternatives at authored positions. |
| Night windows glow uniformly, darkness is lost, or Blender materials change in-engine | Separate room geometry, emission, actual illumination, reflections, and exposure. Verify texture conventions, source ownership, reimport, and motion in the actual target. See [Unreal finishing](references/unreal-worldbuilding.md). |
| A local revision changes unrelated geometry or appearance | Use scoped edits, persistent identities, stable mapping, protected state, and declared dependencies; refresh evidence affected by the change. See [procedural contracts](references/procedural-contracts.md) and [dependencies](references/dependencies.md). |
| Several agents overwrite each other's work or accept weak results | Separate proposals and review, keep one canonical scene writer, and judge actual images against references and explicit criteria. See [agent coordination](SKILL.md#8-coordinate-proposals-and-one-canonical-writer). |

A single photograph can fit several different 3D solutions. For an unseen rear facade, the agent should seek useful additional evidence, use construction logic to propose a coherent completion, record its assumptions, and keep them editable. Apparent symmetry is a hypothesis to check. For a road passing through a building, continuity constrains where an exit and its connecting geometry must go; it does not establish the exact appearance of the real building's hidden side.

The improvement comes from explicit reasoning, suitable tools, and feedback from the actual scene. The package operates through instructions and bounded helpers around the model. The development checks and limits below describe what has been tested.

## Adapt it to another architecture

You can give this complete skill directory to another AI agent and ask it to adapt the skill for a different place, period, or building tradition. Examples include Mediterranean coastal streets, European industrial districts, or a fictional city built from a coherent family of references. Keep the guides and scripts with `SKILL.md`, so the agent can follow the workflow and inspect the helpers it intends to use.

The adaptation needs architectural research as well as visual references. Define the target context, then establish its parcel patterns, building uses, massing, facade systems, openings, roof edges, road relationships, drainage, services, materials, and maintenance history. Replace the Japanese defaults where they do not apply. Preserve the methods for handling uncertainty, checking geometry, inspecting renders, and protecting accepted work.

Give the agent photographs and detail crops, plus plans, measurements, material references, or construction documentation when available. Ask it to explain what each source establishes and which decisions remain assumptions. Prove one representative assembly in actual Blender geometry and renders before expanding the environment.

A starting prompt for another agent:

```text
Read this skill's SKILL.md and the guides relevant to my task.
Adapt the worldbuilding workflow to [place, architectural tradition, period]
using the attached references and my existing scene.

Research the local construction logic, building types, street relationships,
materials, and weathering. Replace the Japanese defaults that do not apply.
Identify observed, measured, inferred, and assumed dimensions. Resolve camera,
scale, and depth ambiguities where the evidence allows; keep the rest editable.

Build one representative assembly in Blender. Inspect reference-matched,
neutral, oblique, and section views. Correct the largest visible discrepancies
before expanding. Preserve protected geometry and stable material mapping.
Report actual checks, unresolved assumptions, and tool limitations.
```

An agent that only reads text can help prepare an adapted skill and project brief. Executing and verifying the scene requires suitable tools, and research requires supplied sources or research access. Compatibility with every AI runtime and architectural tradition has not been established.

## What is included

| Component | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | Main agent workflow and routing into the specialist guides |
| [Architecture](references/architecture.md) and [visual craft](references/visual-craft.md) | Reference analysis, spatial relationships, assemblies, local identity, and useful inspection views |
| [Materials](references/materials.md) | PBR intake, physical scale, fading, corrosion, deposits, wetness, and stable mapping |
| [Material research](references/material-research.md) and [condition progression](references/architectural-condition-progression.md) | Substrate/finish evidence, material-specific deterioration, local repairs, replacements and coherent renovation variants |
| [Condition contract](references/condition-progression-contract.md) and [runtime binding](references/condition-runtime.md) | Bounded declared-state planner, persistent identities/history, per-instance state and actual runtime acceptance |
| [Urban detail](references/urban-detail.md) and [road visibility](references/road-visibility.md) | Reference obligations, road-facing construction, inhabited rooms, supported vegetation, and a read-only Blender camera-sample survey |
| [Detail manifest](references/detail-manifest.md) | Deterministic variant and material selection in supplied slots, shared room states, fixed references, stable identities, and explicit omissions |
| [Unreal finishing](references/unreal-worldbuilding.md) and [candidate adapter](references/unreal-adapter.md) | Target-engine material/lighting workflow and a bounded script that creates new actors and material instances from existing assets |
| [Camera fitting](references/reference-fitting.md) | Bounded pose refinement from supplied 3D/2D correspondences, known intrinsics, and a plausible seed |
| [Clearance](references/clearance.md) | Read-only intersection checks between supplied convex volumes and supported evaluated obstacles |
| [Facade study](references/assembly-study.md) | Deterministic opening, wall, cladding, frame, sill, roof edge, gutter, downpipe, and ground inlet |
| [Dependencies](references/dependencies.md) | Declared dependency snapshots and selective evidence invalidation after changes |
| [Verification](references/verification.md) and [runtime](references/runtime.md) | Scoped evidence, acceptance, candidate preservation, and engine handoff |
| [Procedural contracts](references/procedural-contracts.md) | Explicit parameters, attachment interfaces, stable identities, and coordinated agent work |
| [Sources](references/sources.md) | Primary documentation and research behind the methods |

## Install for Codex

Follow the [Matterwright installation and migration instructions](../../README.md#installation). Install this complete `skills/build-japanese-worlds` directory so its own `SKILL.md`, guides, scripts and default asset configuration remain together. The suite repository root is not this skill's installation directory.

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

Run the relative commands below from `skills/build-japanese-worlds` in the suite checkout.

Blender-facing tools run inside Blender. The host tools run in ordinary Python. Installing the skill does not install Blender, provide a live Blender connection, or install a target game engine.

| Tool | Runtime |
|---|---|
| `blender_probe.py` | Blender Python; read-only observation |
| `blender_clearance.py` | Blender Python; read-only supplied-volume checks |
| `blender_route_visibility.py` | Blender Python; read-only sampled camera projection and opaque first-hit rays |
| `build_facade_study.py` | Blender Python; creates a new candidate file |
| `dependency_graph.py` | Host Python standard library |
| `detail_manifest.py` | Host Python standard library; plans supplied detail variants |
| `condition_progression.py` | Host Python standard library; validates declared condition transitions and compatible variants |
| `unreal_detail_apply.py` | Host Python for schema validation; Unreal Editor Python for live preflight and candidate application |
| `evidence_tools.py` | Host Python; Pillow additionally required for image-mask comparison |
| `camera_fit.py` | Host Python with NumPy and SciPy |

Development checks were executed with Blender **4.3.2**. The host environment used Python **3.12.14**, NumPy **2.3.5**, SciPy **1.17.0**, and Pillow **13.0.0**. [requirements.txt](requirements.txt) records those tested Python package versions. The scripts' narrower runtime and input contracts are documented in their guides.

An isolated host environment can be prepared with:

```bash
python -m venv .venv
# Activate .venv using the command for your operating system, then:
python -m pip install -r requirements.txt
```

The standard-library dependency, detail-planning, and Unreal validation helpers do not require that package installation. Unreal application requires existing project assets, supported exposed material parameters, the relevant Editor scripting capabilities, and a standalone non-World-Partition review map. The adapter checks Unreal 5.4+ within major 5 and every API it uses; this capability gate is not a claim of testing those engine versions. **The adapter has not been executed in a real Unreal Editor in this development environment.**

## Finish a road-facing Unreal environment

Start with the actual references and player route. Match the defining silhouettes, openings, material boundaries, color relationships, and visible exceptions. Concentrate detail on the parts that survive the intended camera distance, angle, speed, and resolution. Preserve the silhouettes, shadows, reflections, and light blocking of other regions. A rear wall that is absent from sampled views may still affect the scene.

The finishing guides require middle-scale construction such as window reveals, frame setbacks, panel terminations, balcony undersides, drainage, equipment supports, and ground contact before decorative scatter. Related changes follow building use and maintenance history. Windows and their interior proxies share room states; visible reference arrangements can remain fixed. Occasional hanging or climbing plants need a root, support, credible growth path, and reviewed exclusions around roads, openings, signs, and services.

Use the [route survey](references/road-visibility.md) for its declared Blender observations. Author the asset slots and their allowed variants, then run the portable planner and adapter validation:

```bash
python scripts/detail_manifest.py validate --input /absolute/project/detail-contract.json
python scripts/detail_manifest.py plan --input /absolute/project/detail-contract.json \
  --output /absolute/project/detail-plan-001.json
python scripts/unreal_detail_apply.py --manifest /absolute/project/detail-plan-001.json \
  --namespace /Game/DetailCandidates/Review001 --validate-only \
  --report /absolute/project/qa/detail-contract-001.json
```

The [example contract](assets/road-detail-contract.example.json) demonstrates the schema with synthetic transforms and placeholder asset paths. It does not provide those meshes or materials. The planner preserves authored transforms and selects supplied options; it does not infer mounting positions, generate a texture library, place real lights, or test physical collision.

Continue with the [Unreal adapter's live dry-run and apply instructions](references/unreal-adapter.md) once the project contains the required assets. It independently checks the current level, available APIs, asset types, material slots, parameters, and supported texture flags before creating new candidates. It records partial work, reads back requested properties, and leaves new content unsaved for normal project review and saving. A successful application remains visually unreviewed.

Use the [Unreal finishing guide](references/unreal-worldbuilding.md) to complete actual lighting, material authoring, dressing, reimport checks, and runtime verification with the project's tools. Test the road in motion for exposure transitions, window depth, foliage contact, shimmer, popping, reflections, and streaming. The bundled adapter is only one step in that workflow.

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

## Run the included checks

From this skill directory (`skills/build-japanese-worlds` within the suite):

```bash
python tests/test_dependency_graph.py
python tests/test_evidence_tools.py
python tests/test_detail_manifest.py
python tests/test_unreal_detail_apply.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_condition_progression.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/condition_progression.py validate --input assets/condition-progression.example.json
```

The first four suites cover **25 dependency scenarios**, **22 evidence scenarios**, **26 detail-planning scenarios**, and **24 Unreal adapter host/mock scenarios**. The condition suite adds **18 shared contract tests**, with a separate four-transition facade/gutter/window example. They create temporary fixtures and can be repeated without placing generated reports in the checkout. The evidence suite requires Pillow; these host suites require neither Blender nor Unreal. An injected fake engine is explicitly reported as mock evidence and cannot serve as a real Editor preflight. Condition plans leave actual scene/runtime readiness unverified.

The sampled-route suite runs inside a fresh background Blender process:

```bash
blender --background --factory-startup --python-exit-code 1 \
  --python tests/test_route_visibility_blender.py
```

Its **18 Blender tests** cover projection, occlusion, additional views, metric scaling, evaluated geometry, unsupported/unknown coverage, source preservation, input validation, and exclusive output creation. Planner output also passed the actual adapter's schema validation. These checks establish their bounded helper behavior, not photorealism or real Unreal compatibility.

The specialist guides also describe earlier development checks performed with Blender and the camera fitter, including instance transforms, containment, crop conventions, scoped assembly edits, and candidate preservation. Those earlier larger fixture suites are not included. The portable suites do not stand in for scene-level checks.

## Scope and limitations

The camera helper requires supplied correspondences, known pinhole intrinsics, a plausible seed, and supported noncoplanar geometry. It does not detect landmarks, calibrate an unknown lens, or recover hidden building depth from one photograph.

The clearance helper checks supported obstacles against supplied convex cells. Actual coverage of a curved road sweep, authored margins, render-only geometry, and target-engine collision need their own evidence. Unsupported overlap is reported as unverified.

The dependency helper covers explicitly declared inputs. It does not automatically discover every Blender material, external image, or unsaved GUI change.

The route survey samples authored cameras and target surfaces using projected bounds and opaque first-hit rays. It does not prove continuous route visibility, transparency, reflections, or all indirect influences. Unknown coverage retains priority; an unobserved result never authorizes deletion.

The detail planner validates author-supplied declarations and chooses permitted assets and parameters. Vegetation support is an explicit author assertion, not a geometric test. The Unreal adapter creates only new ordinary static-mesh actors and compatible material instances from existing assets. It does not implement PCG, a foliage system, automatic material graphs, lights, Nanite conversion, World Partition application, or an asset importer. Its host/mock tests cannot establish actual Editor, rendering, persistence, or performance behavior.

The facade study is a bounded construction specimen with diagnostic materials and no production UV layout. This repository contains no captured PBR library, district photography, or finished Japanese environment kit. Actual Unreal project validation remains required.

An executed operation, a passing check, and a ready project stage have distinct meanings throughout the workflow. Use actual renders and scene evidence before making visual-quality claims.

## Feedback

Useful reports include the Blender/Python version, the invoked helper, a minimal input or reproduction, expected behavior, actual report status, and a relevant render when appearance is involved. Keep scene-quality observations separate from numerical or file-handling defects.

Developed by [Šime Bilić](https://github.com/deserteddepth-bot) with AI-assisted implementation and review. The source guides credit external documentation and research; no third-party textures, photographs, or dependency code are bundled.

## License status

A reuse license has not yet been selected for this initial publication. No open-source license is implied by the repository being public.
