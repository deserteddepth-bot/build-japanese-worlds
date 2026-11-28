# Material research, damage, repair and progression

Matterwright now treats a changing car or building as an asset with persistent identity, material construction and explicit intervention history. The workflow connects researched surfaces to geometry, attachments, function and equipment. It supports coherent authored stages and prepares their implementation in a game.

This analysis audits the previous workflow and describes the additions. It is not a controlled benchmark of Codex, a claim of perfect image reconstruction, or a demonstrated complete repair simulation. The new executable component validates declared plans; actual meshes, materials and runtime behavior still need project evidence.

## What was missing

The existing skills already addressed reference ambiguity, construction or mechanical logic, physical texture scale, stable seeds/mapping, scoped edits and destination-engine checks. They needed a stronger connection between those mechanisms when the same asset changes over time.

| Gap | Why it matters | Added workflow |
|---|---|---|
| Material names without enough construction evidence | A grey exposed patch can be primer, polymer, bare metal, contamination or reflection | Per-part/assembly research from substrate and finish through observed failure to actual maps and a representative specimen |
| One broad damage or age value | Cleaning, refinishing, straightening and mechanical repair have different consequences | Separate geometry, soil, coating, corrosion, attachment, function and equipment |
| Independent before/after assets | Each stage can drift in dimensions, mappings, identity and unrelated details | Stable slots and installed-part identities, explicit parent snapshots and retained history |
| Cosmetic hanging or missing parts | Displacement exposes the backside, receiving structure and failed attachments | Assembly geometry, mount frames, motion ownership, collision and detachment obligations |
| Replacement without provenance | A new part can accidentally inherit the removed part's unique damage or duplicate its mass | New part identities, explicit reset/retain decisions and external disposition records |
| Upgrade selected by appearance | A wider wheel or deeper facade assembly can break neighboring interfaces | Declared variant requirements followed by actual fit, motion and service checks |
| Repair masks that move or regenerate | UV edits, topology swaps, world projections or shared resources change accepted history | Event anchors, mapping dependencies, scoped mutable resources and migration/review rules |
| Material parameters mistaken for a gameplay system | Visual changes can leave old collision, function or save state in place | Explicit state-to-asset bindings, candidate application and actual save/load/reimport tests |

These are production workflow gaps. The skill cannot recover unseen factual information merely by adding more instructions. It instead records useful assumptions and makes consequential decisions inspectable.

## Research the surface before choosing a texture

Use a short evidence chain: identify the part or assembly; determine its likely substrate and manufactured finish; identify the observed change and competing explanations; acquire suitable source maps with scale and reuse information; construct a representative specimen; inspect it under controlled and intended lighting.

For a car, the distinction between paint, its protective layers and the underlying material matters. BASF describes an automotive coating example with electrocoat, primer, basecoat and clearcoat, each serving a different role. That is a useful construction reference, not a universal stack for every vehicle or repair. [BASF coating example](https://www.basf.com/gb/en/media/science-around-us/car-finish-higher-gloss-and-fewer-scratches)

PPG describes corrosion-related paint disturbance. 3M distinguishes cosmetic plastic repair, through-part damage and failed tabs. These sources justify asking different questions about a painted steel fender and a painted plastic bumper; they do not identify an unknown photographed part automatically. [PPG corrosion](https://www.ppg.com/en-GB/automotive-refinish/common-paint-defects-guide/corrosion) · [3M plastic damage](https://www.3m.com/3M/en_US/collision-repair-us/applications/bumper-and-plastic-repair/)

For architecture, Nippon Paint distinguishes fading/gloss loss, chalking, cracking and peeling. The American Galvanizers Association distinguishes wet-storage deposits, transferred rust and corrosion of exposed steel. These distinctions stop every old surface from receiving the same orange-noise treatment. [Nippon Paint deterioration](https://www.nipponpaint.co.jp/nippelab/beginner/deterioration/) · [AGA rust distinctions](https://galvanizeit.org/about-aga/news/article/evaluating-rust-on-hot-dip-galvanized-steel)

The domain guides extend this research to aluminum, concrete, render, wood, glass, rubber, plastics, cabin surfaces and concealed faces. They keep material loss, deposited contamination, finish changes and current wetness distinct. They also require source-map inspection, physical coverage, aligned channels, known normal interpretation, retained source files and appropriate acquisition rights.

Texture quality is judged on the relevant assembly and camera, including oblique views and motion. Increasing image resolution does not establish correct grain size, depth, coating behavior or visible engine detail. Reference photographs also contain lighting and reflections that must be separated from material identity.

## One asset, several independent conditions

The common planner represents seven authored condition fields. Richer project records retain exact spatial masks, material sources, measurements, occupancy, weather and runtime damage.

| Field | Vehicle example | Architectural example |
|---|---|---|
| Geometry | Dented or straight fender | Spalled or patched facade region |
| Soil | Mud or cleaned surface | Runoff deposit or cleaned work boundary |
| Coating | Chipped finish, primer or repaint | Faded finish or local recoat |
| Corrosion | Exposed-steel corrosion or treated region | Corroded fixing or exposed reinforcement |
| Attachment | Hanging or securely mounted panel | Loose or secured gutter |
| Function | Misfiring or operating engine declaration | Blocked or draining service declaration |
| Equipment | Stock or compatible upgraded part | Original or coordinated replacement assembly |

Labels describe intended states. A function label must be backed by real implementation and observation before the corresponding behavior is accepted. Material appearance, mechanical condition and equipment capability can change independently.

Persistent identity has several levels: the vehicle/building, a component slot, the particular installed part, and its history. Replacing a fender preserves the car and slot but creates a new part identity. The removed part can remain a separate inventory object with its former condition. A new part does not silently inherit its predecessor's unique dents, stains or cracks.

## An example vehicle restoration progression

An appropriate authored design can begin with a damaged car, a displaced bumper cover and a fender retained by a documented or explicitly fictional surviving attachment. The damaged opening exposes inner surfaces and receiving structure. Each visible defect has a material and assembly explanation.

| Milestone | Concrete difference | State that can remain |
|---|---|---|
| Found wreck | Creased panel, damaged mount, missing/displaced pieces and established wear | Explicitly limited or failed mechanical capabilities |
| Temporarily stabilized | Retainer, repaired support or deliberate removal changes the loose-panel behavior | Dent, old paint, corrosion and cabin wear |
| Mechanical service | Specified engine, cooling, braking, steering or lighting work changes actual game behavior | Rough exterior appearance |
| Panel work | Straightening or replacement changes shape and alignment; receiving interfaces are checked | Unrelated roof, cabin, wheel and engine history |
| Refinishing | Selected preparation, primer, paint or blending changes coating | Geometry and mechanical state outside the repair |
| Upgrade branch | Compatible equipment changes its interfaces, configuration and required behavior | Any accepted old appearance on retained parts |

This is a design example, not a real repair instruction or a prescribed economy. The player can choose function before appearance, use a mismatched donor panel or preserve a worn exterior. The asset structure should support those decisions without regenerating the whole car.

A hanging fender needs more than a rotated outer surface. The guide requires returns/backside, surviving and failed mounting sites, relevant wheelhouse and receiving structure, a defined motion driver and one transform authority. Actual game tests must check required steering/suspension states, contacts, loose motion, optional detachment and ownership of collision, mass and markings. Authored animation, constrained rigid motion and a deformation solver are distinct implementation choices.

## The same discipline for architecture

Maintain the building's massing, opening rhythm, road relationship and retained material regions while changing selected components. Cleaning one bay leaves its unfilled missing volume and unrelated surface history intact. Repairing a gutter changes the future water path without automatically erasing the old stain below it. Replacing a pane need not alter the room's occupancy or lighting schedule.

The included architectural declaration has four transitions: gutter maintenance, washing a damaged facade region, a local patch-repair branch, and a coordinated cladding/window-renovation branch. An adjacent facade remains unchanged. The gutter keeps its authored bent shape even when its function is declared draining; actual fit, outlet and service observations remain required. This deliberately preserves the difference between a plausible plan and a verified building.

Separate retained backing from the replaceable facade package. New cladding does not heal concealed damage in an old wall. The component scope and any necessary substrate work must be resolved before applying replacement defaults to actual assets.

Vegetation has its own support, root/container and contact history. Removal can expose retained marks, brackets, holes or previously hidden construction. A refurbished building can retain maintained vegetation, and an abandoned building can have none. Japanese context is researched through the actual locality, period, building system and references rather than a shared grime preset.

## What the executable planner enforces

Each independently installable package contains identical copies of the standard-library planner, its contract and tests, with a domain-specific example. The entry points remain separate so a car task loads vehicle research and an architecture task loads architectural research.

The planner binds source and parent snapshots by canonical JSON digests. It preserves stable identities and appends named events. Cleaning can change only soil; repainting only coating; a repair names one supported domain. Replacement and upgrade require declared variants, fresh part identities and an exhaustive decision about which fields reset or remain. The final combination must satisfy the supplied interface and variant requirements.

Sibling branches start from their named parent. They cannot silently inherit a repair performed in another branch. A separately supplied current snapshot can detect a stale proposal against that snapshot. Changed components and declared downstream dependencies receive unverified review obligations. Existing output files cannot be overwritten by plan generation.

These are declaration checks. The helper does not discover live scene edits, inspect whether a label is true, generate a texture, fit a replacement, change a mesh or implement Unreal gameplay. Reinstalling previously recorded parts or moving them between slots belongs to the project's inventory/state implementation, which must preserve the true identity rather than fabricate a new one.

## Bind the plan to Blender and Unreal

Use a separate project binding manifest for actual mesh variants, material slots/parameters, masks, mappings, attachment frames, collision/mass owners and functional components. Apply a substantial transition to a candidate, observe its result and protected state, then promote the accepted change.

Unreal Dynamic Material Instances allow runtime parameter updates. Global Material Parameter Collections propagate shared values to referencing materials. The workflow therefore uses per-instance condition ownership for a local repair and reserves global controls for genuinely shared inputs such as weather. Static material switches and their shader permutations also need a deliberate budget. [Epic material instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine) · [Epic parameter collections](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine)

Persistent scratches, repair boundaries and corrosion belong to explicit part or region anchors. Movement, topology changes, UV edits and reimport need a retention or migration decision. The actual receiver/decal method must be tested through required movement and deformation. Coating and normal changes cannot stand in for required missing volume or attachment behavior.

Game saves must retain the data needed to reconstruct the chosen assets, identities, condition and supported runtime damage. Unreal's SaveGame workflow supports game-defined data; it does not define this project's state reconstruction. Test a fresh-process load, a relevant source reimport and any required interrupted transition. [Epic saving and loading](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine)

Inspect actual streamed detail at player distance and speed. Unreal's texture streamer selects mips using view information and available memory. A high-resolution source file does not guarantee that resolution is displayed during play. [Epic texture streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-overview-for-unreal-engine)

## Verification in this update

The new planner's **18 automated contract tests passed** on the development host. They cover operation scope, preserved independent state, stale source/parent/current snapshots, branch isolation, event history, replacements, declared compatibility, downstream obligations, invalid input and exclusive output. The packaged car and architecture examples validate with **five** and **four** transitions respectively. Their reports retain **readiness: unverified**.

Two fresh agent tasks used the completed workflows to author a workshop proposal and a facade/gutter renovation proposal and ran the bundled CLI. Both produced valid declared-state plans with a matched separately supplied authored snapshot. Their outputs retained unresolved asset and engine observations. These are workflow/planning exercises, not visual or runtime benchmarks.

Skill structure and local documentation links were checked. The shared helper, contract, runtime guide and tests are identical in both packages. Existing Blender fixtures and other tool coverage remain documented in the specialist overviews; this update does not claim a newly built production car, a restored building, or a real Unreal transition.

From either skill directory, run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_condition_progression.py -v
python3 scripts/condition_progression.py validate --input assets/condition-progression.example.json
```

## Where to start a real project

Supply the actual source scene/reference set and identify the important starting, intermediate and target states. Resolve the nearest gameplay/workshop views and chosen runtime. Prove one exposed damaged assembly, one scoped material intervention and one actual transition before expanding to the full asset.

For a car, a useful first specimen is the hanging fender plus its receiver, wheel envelope, backside and material history. For architecture, use a facade/opening/drainage junction with a bounded repair region. These small scenes expose the high-risk interfaces while preserving a clear comparison against the references.

Use the [car material guide](../skills/build-complete-cars/references/vehicle-material-research.md), [car progression guide](../skills/build-complete-cars/references/vehicle-condition-progression.md), [architectural material guide](../skills/build-japanese-worlds/references/material-research.md), [architectural progression guide](../skills/build-japanese-worlds/references/architectural-condition-progression.md), and the relevant package's condition contract/runtime guide. Keep specialized research separate and share explicit state and asset interfaces when both domains meet in the same game.
