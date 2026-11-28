# What fails in agent-driven car modeling, and how to diagnose it

Use this guide to choose the next discriminating check when a result looks plausible but is wrong. These are workflow failure modes and mitigations. No controlled benchmark supplied here establishes an intrinsic, permanent inability of Codex to model cars or a measured success rate for this skill.

## Evidence boundary

OpenAI's [vision documentation](https://developers.openai.com/api/docs/guides/images-vision) describes limitations in precise spatial localization, visual accuracy, counting and image handling. Treat visual interpretation as a proposal that can be checked against explicit geometry and source information. A cropped image, resized preview or confident caption is not a metric measurement. Read the original asset's dimensions and processing history separately.

The remaining mechanisms below follow from project observability, graphics, geometric ambiguity and simulation representation. The linked specialist guides provide primary sources. The recommended gates are this skill's production design, not a claim that a language model has acquired a complete physical model of an unseen car.

## Diagnostic matrix

| Failure | Why it can happen | Required correction and evidence |
|---|---|---|
| Recognizable front, wrong whole-car proportions | Camera, depth and scale remain coupled; close details distract from the package | Establish variant-specific anchors, compare camera/mass hypotheses and retain a genuinely independent view before detail. See [reference reconstruction](reference-reconstruction.md). |
| A hybrid of several cars | Photos mix years, trims, markets, optional wheels, swaps or modified ride heights | Maintain a vehicle identity and source-conflict ledger; fix the requested configuration before using component dimensions. |
| Correct outline, lumpy body reflections | Vertex positions, curvature and topology are wrong even when normals look smooth | Review long moving light bands, broad highlights, silhouettes and reveals; repair the control surface before adding loops or texture noise. See [body surfaces](body-surfaces.md). |
| Wheel size makes the car look wrong | Rim diameter, tire outer diameter, track, offset and visible wheel face are confused | Resolve the complete wheel package and its measured or assumed dimensions; inspect hub centers and sidewall proportions in matched and oblique views. |
| A decorative engine with missing systems | Component recognition substitutes for an assembly and functional interface graph | Trace the chosen variant's torque, intake, exhaust, cooling, fuel/energy and electrical relationships; identify each required host and connection. See [engine and drivetrain](engine-and-drivetrain.md). |
| Suspension works in one picture only | Neutral-pose endpoints are not a movement model | Observe actual pose anchors; check declared link lengths, telescoping ranges, fixed hosts, joints and collision at combined steering/travel states. See [motion constraints](motion-constraints.md). |
| Detailed shell, empty or unusable cabin | Exterior authoring ignored floor, wheelhouses, occupants, controls or opening doors | Reserve the mechanical/cabin package; inspect seat, pedal, steering, partition and closure relationships with declared camera/manikin proxies. See [cabin and closures](cabin-and-closures.md). |
| Smooth car becomes a rubber object during impact | Render topology was mistaken for a material and structural model | Choose the target solver, physical representation, mass ownership, joints, plasticity/breakage and render binding; test actual damage behavior. See [soft-body game setup](soft-body-game.md). |
| Wrong mass or center despite a plausible mesh | Render origins, bounding boxes and overlapping aggregate/component masses were used as truth | Establish a disjoint mass budget, source conditions and component centers; compare actual solver mass properties. See [mass properties](mass-properties.md). |
| Python completed but the intended scene did not change | Wrong Blender context, saved file versus unsaved session, unsupported API, stale report or partial execution | Observe actual tool/file/scene state, require a fresh operation result, inspect the modified candidate and reopen saved outputs. See [agent operations](agent-operations.md). |
| The same defect returns after a local edit | Shared meshes/materials, modifier dependencies, unstable names or global rebuilds changed accepted work | Keep stable component/anchor identities, scoped ownership and dependency-based evidence invalidation. |
| Great still, broken playable asset | Runtime skinning, collision, materials, camera, LOD, damage or performance were never tested | Run the real target with the actual camera and configuration. A Blender render cannot pass an unavailable engine gate. |
| Every old surface gets the same orange rust | Color matching replaced substrate, coating and failure research | Identify the part's actual material stack and likely process; use [vehicle material research](vehicle-material-research.md) and a representative specimen. |
| Repaint straightens a dent or repairs the engine | All condition was derived from one health or restoration slider | Separate geometry, soil, coating, corrosion, attachment, function and equipment; review the exact scope of every event. See [condition progression](vehicle-condition-progression.md). |
| A hanging panel looks convincing only while stationary | Appearance was authored without receiving geometry, mounts, permitted motion or collision | Construct the exposed assembly and verify actual required motion/contact; distinguish an authored pose from simulated breakage. |
| A repair changes untouched panels or another car | A global/shared parameter, reseeded generator or rebake changed more than the intended part | Bind per-instance condition and stable spatial history; compare protected regions and another instance before accepting the transition. See [condition runtime](condition-runtime.md). |
| Damage drifts across the surface after motion or reimport | Mapping, projection, topology or material-slot identity changed without a transfer rule | Track persistent event anchors and their dependencies; test actual movement and reimport or invalidate affected marks explicitly. |
| Replacement looks right but handling or saves break | Old collision/mass/function remained, or the new part's identity/history was never persisted | Record installed versus removed ownership, compatible interfaces and runtime reconstruction; verify actual mass/collision and fresh-session restore where required. |

## Research by decision, not by image count

Ask what missing observation would change the next important decision. For wheelbase, seek a configuration-specific specification or credible dimension. For an ambiguous bumper corner, seek an oblique view. For a suspension connection, seek the matching service diagram. For a night cockpit, seek the actual trim's illumination and control layout. Hundreds of mood photos do not replace one decisive measurement or connection view.

Classify each assertion as observed, documented, derived or assumed; retain source identity, configuration and limitations. Multiple websites copying one claim are one evidence chain. A renderer-generated rear view is an authored hypothesis, not new evidence of the original car. A generic mechanical diagram supports a system family, not the exact target's dimensions or left/right layout.

For a fictional completion, keep a consistent donor architecture and explicit authored changes. Seek references for manufacturing vocabulary, interfaces and packaging. Do not mix incompatible systems simply because each component looks attractive. Keep unsupported decisions editable, and name the test that would resolve them.

## Diagnose one cause group at a time

When a roof highlight is wrong, compare an untextured body under a controlled band before changing paint. When glazing looks empty, inspect the environment, normals, thickness and interior before making the glass darker. When wheels clip, inspect the actual steering/travel transforms and contact geometry before shrinking all tires. When a crash model oscillates, inspect rest constraints, masses, timestep, damping and overlapping collisions before arbitrarily stiffening every connection.

Record the largest visible or functional defects, propose competing causes, choose a cheap distinguishing observation, then apply one coherent scoped correction. Recheck affected views and required gates. After repeated unsuccessful changes, revisit the geometric or mechanical interpretation rather than adding unmeasured complexity.

## What this package can establish

The bundled tools can inspect declared current Blender objects/anchors, fit a camera conditionally to supplied landmarks, check declared sampled linkage constraints, aggregate declared masses, validate bounded declared condition transitions, and check the completeness/freshness of evidence records. None independently proves photographic fidelity, physical truth of condition labels, real engineering correctness, structural crash behavior or a completed game integration.

Use their exact scopes to support the modeling loop. Construct real project geometry, view real renders and test real target behavior. A success flag from a narrow helper must never become a broader claim merely because several agents agree with it.
