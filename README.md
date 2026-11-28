# Matterwright: Blender AI Skills for Worlds and Cars

**Reference-driven 3D modeling workflows for AI agents, with architectural world building, complete car modeling, and Unreal Engine preparation.**

Matterwright addresses practical problems encountered when using Codex to model in Blender from 2D references: uncertain depth and proportions, disconnected construction or mechanical logic, inconsistent materials, and edits that execute successfully but fail when the actual scene is inspected. It combines researched instructions, explicit assumptions, executable checks, visual review, and controlled iteration.

The suite contains **two independent skills**. Use one for environments, one for complete vehicles, or coordinate both for a shared game scene. Each keeps its own instructions, guides, scripts, examples, and tests. The suite grew from the `build-japanese-worlds` repository; the architecture skill retains that invocation name.

## Choose a skill

| Skill | Work it covers | Start here |
|---|---|---|
| **Build Japanese Worlds** | Buildings, roads, facades, passages, urban surroundings, physical materials, corrosion and fading, road-view detail, night lighting, inhabited windows, vegetation, and Unreal finishing | [Skill](skills/build-japanese-worlds/SKILL.md) · [Full worldbuilding guide](skills/build-japanese-worlds/README.md) |
| **Build Complete Cars** | Body surfaces, full engine and drivetrain models, suspension, steering, brakes, wheels, cabin, opening panels, materials, articulation, mass properties, and soft-body game preparation | [Skill](skills/build-complete-cars/SKILL.md) · [Complete-car guide](docs/complete-cars.md) |

Japanese architecture is the first environment specialization. The worldbuilding method can be adapted to other places, periods, and construction traditions by researching appropriate references and replacing regional assumptions. The vehicle workflow supports researched replicas, coherent fictional designs, and scoped modifications.

![Actual Blender render of the included architectural construction study](skills/build-japanese-worlds/docs/images/facade-study.png)

*An authored facade specimen rendered in Blender. Dimensions are assumed and materials are diagnostic. This is an architectural construction example; it is not a finished city, a photographic reconstruction, or a vehicle demonstration.*

## Why two skills work together

Worldbuilding and vehicle modeling share reference analysis, units, materials, and verification. Their construction decisions differ: a facade opening needs a coherent wall and drainage detail; a wheel assembly needs valid joints, travel, steering, and brake clearance. Separate entry points keep those instructions relevant to the task and make each package independently installable.

Skills are reusable instructions and tools, not separately trained models. ChatGPT and Codex first use a skill's name and description to identify relevant work, then load its full instructions when selected. The guides are organized for further reading as needed. See the [official skill documentation](https://learn.chatgpt.com/docs/build-skills).

One capable agent can use both skills in sequence. Parallel agents can specialize in world geometry, vehicle mechanics, appearance, and review, with one designated writer integrating canonical scene changes. This repository does not launch an agent team automatically.

For a car driving through a built environment, read [Combined world and vehicle projects](docs/combined-projects.md). It defines shared scale and coordinate frames, asset ownership, candidate exchanges, and actual target-engine integration checks. There is no need to load every mechanical guide while editing a building material, or every architectural guide while checking a suspension.

## Problems the workflows address

| Common failure | Required response |
|---|---|
| A shape matches one photograph but has implausible depth | Establish credible dimensions; compare camera and geometry hypotheses; inspect other views; retain uncertainty in hidden geometry. |
| Components look plausible but do not form a coherent assembly | Define hosts, interfaces, connections, movement, and dependencies before fine detail. |
| Fine texture hides weak construction or body surfaces | Inspect silhouette, sections, depth, neutral lighting, and revealing reflections before accepting detail. |
| Random wear, windows, or material variation look arbitrary | Use reference constraints, physical feature scale, stable identities, and plausible use or maintenance history. |
| Every old material receives the same damage treatment | Research substrate, finish, exposure and failure mechanism, then prove an appropriate material specimen and actual texture maps. |
| Repairs change the whole asset or erase unrelated history | Track geometry, soil, coating, corrosion, attachment, function and equipment independently; validate scoped transitions and preserve unaffected components. |
| A model works only at rest | Observe required motion states, measure supported constraints, and separately inspect collision and continuous-motion risks. |
| A local edit breaks accepted work | Preserve scoped candidates, track dependencies, and refresh only affected evidence. |
| An export is described as a working game asset | Verify actual import, materials, rigging, collision, persistence, and requested runtime behavior in the target. |

The workflows support coherent completion from incomplete references. Exact hidden geometry still requires appropriate evidence. A passing script does not establish visual quality, real mechanical performance, or whole-project readiness.

## Materials, damage and progression

Both skills now include material research and persistent condition workflows. A wrecked car can retain its dents while its mounts are repaired, receive a replacement panel with its own history, or gain a compatible equipment package while the cabin remains worn. A building can receive a local facade repair while adjacent surfaces, room occupancy and older runoff marks remain unchanged.

Read the [materials and progression analysis](docs/materials-and-progression.md) for the gaps addressed, the shared state model, practical car/building examples and remaining implementation boundaries. The [car progression guide](skills/build-complete-cars/references/vehicle-condition-progression.md) covers hanging panels, repairs, replacement identities and upgrades. The [architectural progression guide](skills/build-japanese-worlds/references/architectural-condition-progression.md) covers maintenance, partial repair and renovation.

Each package contains its own copy of the same bounded condition planner. It validates supplied state snapshots, operation scopes, branch lineage and declared variant compatibility, then lists checks still required. It neither creates textures nor applies a repair in Blender or Unreal. Its report deliberately leaves actual asset/runtime readiness unverified.

## Installation

Install the **complete directory for each selected skill**. Keep its relative `references/`, `scripts/`, `assets/`, `agents/`, and `tests/` paths together. The repository root is a suite landing page, not a standalone skill.

For Codex environments with the skill installer, a starting request is:

```text
Use $skill-installer to install these two skill directories from
https://github.com/deserteddepth-bot/build-japanese-worlds:
skills/build-japanese-worlds
skills/build-complete-cars
```

For a manual local Codex setup, clone the repository outside your skill-discovery directory:

```bash
git clone https://github.com/deserteddepth-bot/build-japanese-worlds.git matterwright
cd matterwright
```

Copy `skills/build-japanese-worlds` and/or `skills/build-complete-cars` into your user-level `~/.agents/skills/` directory, or a project's `.agents/skills/` directory. Each destination must contain its own `SKILL.md`. Preserve any existing customized installation before replacing it, and avoid duplicate installations with the same skill name. The [official documentation](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) describes current discovery locations and invocation for each surface.

Other AI agents can read either complete package and follow its Markdown workflow. Automated modeling also needs file access, Blender execution, and image inspection; research and engine validation need their respective tools or supplied evidence. Compatibility with every AI runtime has not been established.

### Existing worldbuilding users

The architecture package has moved from the repository root into `skills/build-japanese-worlds/`. Its skill name remains `build-japanese-worlds`.

If the previous repository was cloned directly into a skill directory, preserve local changes and move that checkout outside the discovery directory before updating. Install the nested specialist directory using the instructions above. A repository-name redirect does not repair old root-level script paths or make the new suite root an installed skill.

## Example requests

### A reference-led environment

```text
Use $build-japanese-worlds with my reference images and existing road.
Preserve the accepted road and resolve measured and assumed dimensions.
Build one representative architectural assembly, inspect neutral, intended,
oblique and section views, then expand the accepted construction language.
Prioritize detail visible from the driving camera, including materials,
night windows, drainage and supported vegetation.
```

### A complete car

```text
Use $build-complete-cars with these references and the identified vehicle variant.
Include the applicable engine internals and installed systems, drivetrain,
suspension, steering, brakes, cabin, underbody and opening panels.
Establish dimensions and interfaces before surface detail. Inspect reflections,
mechanical poses and materials. Use game_soft_body when deformation is required,
and prove the selected runtime implementation before claiming it works.
```

### A shared scene

```text
Use both skills for this vehicle and road environment. Read
docs/combined-projects.md, establish one spatial and asset-ownership contract,
and keep world and vehicle candidates separate until integration review.
Use one canonical scene writer and verify the combined result in the actual
target engine, including camera, contact, lighting and required damage behavior.
```

### A car that changes through the game

```text
Use $build-complete-cars to develop this same vehicle from a damaged starting
state through scoped workshop repairs and optional upgrades. Research each
prominent part's substrate, finish and damage. Include the hanging fender's
backside, receiving mounts, required motion and collision representation.
Keep washing, refinishing, geometry repair, attachment repair and mechanical
function separate. Preserve retained parts and their surface history, validate
the declared transition plan, and prove actual target behavior before acceptance.
```

## Tools, requirements, and validation

The worldbuilding package includes Blender observation, supplied-volume clearance, sampled route visibility, a facade generator, camera fitting, dependency/evidence checks, deterministic detail planning, and a bounded Unreal candidate adapter for supplied assets. Its [runtime table and test commands](skills/build-japanese-worlds/README.md#runtime-requirements) document their individual scope.

The car package adds current-pose Blender observations, sampled linkage checks, supplied mass/CG/inertia aggregation, conditional camera fitting, and evidence-ledger validation. Both packages also contain the standard-library condition planner. The [complete-car guide](docs/complete-cars.md) describes its six tools and commands. Camera fitting requires NumPy and SciPy; most other car host helpers use Python's standard library. [Car requirements](skills/build-complete-cars/requirements.txt) and [worldbuilding requirements](skills/build-japanese-worlds/requirements.txt) record tested host dependencies. Blender-facing scripts run inside Blender.

Published development coverage includes the existing 97 architecture host scenarios, 18 architecture Blender tests, 63 vehicle host unit tests, 23 vehicle Blender tests, and 19 vehicle camera scenarios, plus 18 shared condition-planner tests available in each package. These counts describe bounded helper tests with controlled inputs. They are not a photorealism score or a full-car/city benchmark. The actual Blender runs used 4.3.2; host dependency versions and narrower contracts are documented in each package.

**Real Unreal Engine and BeamNG validation remains project work.** The architectural Unreal adapter has host/mock coverage, and the vehicle package supplies preparation workflows and checks. Neither establishes a tested end-to-end game implementation in this development environment. A complete soft-body vehicle needs an actual solver, structure, bindings, collision, mass, mounts, damage behavior, and observed runtime tests.

This repository supplies no captured texture library, reference-photography collection, finished vehicle kit, complete city, automatic full-car generator, or universal crash solver. Supply suitable references and project assets, then retain actual visual and numerical evidence throughout construction.

## Contributing and feedback

Report the skill and helper involved, Blender/Python/engine version, smallest useful input, expected result, actual report, and an image when appearance is the issue. Keep new guides and helpers scoped to the relevant specialist. Preserve independent installation and distinguish real runtime observations from synthetic or mocked fixtures.

Developed by [Šime Bilić](https://github.com/deserteddepth-bot) with AI-assisted implementation and review. Specialist guides credit the technical documentation and research behind their methods. The reference images and third-party assets for a user's project are not bundled here.

## License status

A reuse license has not yet been selected. No open-source license is implied by this repository being public.
