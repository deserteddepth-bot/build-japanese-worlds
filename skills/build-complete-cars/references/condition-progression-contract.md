# Declared damage, maintenance and upgrade progression

Use `scripts/condition_progression.py` to make a small, reviewable plan for changes to an existing car or building. It keeps authored condition states separate, binds each proposal to a supplied state, and checks declared variants and interfaces. It runs in standard Python and produces JSON. It does not read Blender or an engine, generate meshes or textures, execute scripts from a contract, load assets, access a network, or apply a plan.

A car's fender can be dented, muddy, chipped, rusty and hanging at the same time. Repairing its mounts changes attachment condition. Washing changes dirt. Repainting changes its coating. None of those operations straightens the fender or repairs an unrelated misfiring engine. A building's facade finish, cracked panel, loose fixing and leaking service have the same separation. Model a separate service as its own component; a coating operation on its host cannot repair its function.

The packaged [condition-progression.example.json](../assets/condition-progression.example.json) is synthetic, with invented identities, condition labels, defaults and interfaces. It is an executable contract example, not an inspected asset or a repair recommendation. The same helper and contract work in the car and architecture skills; each package supplies a domain example.

## Contents

1. [Capture and bind the declared source](#1-capture-and-bind-the-declared-source)
2. [Declare the catalog and interfaces](#2-declare-the-catalog-and-interfaces)
3. [Order transitions and branches](#3-order-transitions-and-branches)
4. [Use narrow operations](#4-use-narrow-operations)
5. [Make replacement and upgrade explicit](#5-make-replacement-and-upgrade-explicit)
6. [Run a new-output-only plan](#6-run-a-new-output-only-plan)
7. [Read verification obligations proportionately](#7-read-verification-obligations-proportionately)
8. [Run the portable contract tests](#8-run-the-portable-contract-tests)

## 1. Capture and bind the declared source

Establish the actual source scene and revision using the skill's existing observation and preservation workflow. Author or export a state snapshot for the scoped components, retaining the project's stable identity mapping. Inspect that mapping and the condition in the actual scene. This helper contains no snapshot exporter or scene-state observer.

A standalone state contains exactly:

| Field | Meaning |
|---|---|
| `project_id` | Stable project identity. |
| `revision_id` | Identity of this supplied state revision. |
| `seed` | Project seed, retained by every transition. |
| `components` | Complete scoped component list; a plan cannot add or remove entries. |

Each component contains exactly:

| Field | Meaning |
|---|---|
| `id` | Persistent component slot, such as a particular fender or facade panel. |
| `instance_id` | Stable instance mapping to the scene, retained even when its installed part changes. |
| `part_id` | Current physical part identity, distinct from its persistent slot and instance. |
| `variant_id` | Selected declared variant for this component. |
| `state` | All seven independent condition fields listed below. |
| `appearance_seed` | Per-component appearance seed. Ordinary condition operations retain it. |
| `mapping_id` | Declared material/UV mapping identity, required to match the selected variant. |
| `part_history` | Ordered, append-only part identities, ending in the current `part_id`. |
| `event_history` | Ordered, append-only event IDs for this component, including every planned operation. |

`state` requires `geometry`, `soil`, `coating`, `corrosion`, `attachment`, `function` and `equipment`. Their values are project-authored identifier labels, not numerical health scores. For example, geometry `dented`, coating `chipped_blue` and attachment `hanging` can coexist. Keep dirt, coating and corrosion separate so cleaning cannot erase damage or rust. Use explicit labels such as `unknown` or `not_applicable` where justified and declare them in the catalog; do not omit a required field or turn uncertainty into a healthy state.

All identifiers and condition labels match `[A-Za-z][A-Za-z0-9_.-]{0,95}`. Case-only duplicates are rejected in identity and choice lists. References use the exact declared spelling. Component and instance IDs are unique; every historical part identity belongs to one component. Event IDs are unique across source components and all planned branches. Source history is accepted as supplied, not reconstructed or authenticated.

Calculate the source digest:

```sh
python3 "/absolute/skill/scripts/condition_progression.py" digest \
  --input "/absolute/project/source-state.json"
```

This command checks standalone snapshot structure and returns `state_sha256`. It does not have a catalog, so it cannot check declared state choices or variant compatibility. Copy the exact snapshot into the proposal's `source_state`, and copy its digest into `source_state_sha256`. Retain the source separately for later comparison.

State digests use SHA256 of UTF-8 JSON with sorted object keys, compact separators, ASCII escaping and no nonfinite numbers. They include every state field, identity, history and seed. Object key order and whitespace are insignificant; array order remains significant. A digest binds supplied JSON values. It does not bind an unobserved live scene, authenticate a producer, establish a condition label's meaning, or prove that a revision name identifies the correct `.blend` or engine asset. Preserve actual source-file and observation identities in the surrounding project evidence.

## 2. Declare the catalog and interfaces

The proposal contains exactly `schema_version` set to `"1.0"`, `source_state`, `source_state_sha256`, `catalog` and `transitions`. Catalog component IDs must match the scoped snapshot exactly.

Each catalog entry requires:

| Field | Meaning |
|---|---|
| `component_id` | Existing component slot to which this entry applies. |
| `interface_id` | Fixed authored mating interface for this slot. |
| `states` | All seven condition fields, each containing its allowed labels. |
| `depends_on` | Other component IDs whose changes invalidate this component's verification. |
| `variants` | Explicit allowable replacement or upgrade choices. |

Each variant requires `id`, `interface_id`, `defaults`, `mapping_id` and `requires`. Its interface must equal the slot's interface. `defaults` supplies all seven condition fields and uses declared allowed values. `mapping_id` is the mapping identity expected for this variant. `requires` maps other component IDs to nonempty lists of their allowed variant IDs; use `{}` when no such restriction is declared.

For a car example, a flared-fender variant can require a particular wheel package:

```json
"requires": {
  "wheel_fl": ["wide"]
}
```

`equipment` must equal the selected variant's default equipment label. Changing equipment therefore requires an explicit variant installation. A new variant must already be declared; a planner cannot choose an unlisted asset, improvise a mount or silently substitute a module. Changing the slot's actual interface is outside this progression contract: resolve the upstream assembly and a new observed source first.

Defaults are authored replacement conditions, not automatic claims of factory-new health. A donor part can have damaged defaults if that is what the source supports. A declared match between interface labels or variant IDs is only a compatibility assertion. Observe actual mounting geometry, clearances, resource availability, material mapping and functional connections separately.

Declare dependencies deliberately. `depends_on` means that a change to a listed component invalidates checks on this dependent component, transitively. The helper treats these edges conservatively without field-specific filtering. `requires` checks selected variant combinations; it does not discover all physical, material, mass, service, rig or collision dependencies. Missing real dependencies remain an observation problem.

## 3. Order transitions and branches

Each transition requires `id`, `parent`, `parent_state_sha256` and a nonempty `operations` list. The parent is the reserved ID `source` or an earlier transition's ID. Each transition binds the digest of its exact parent snapshot, receives its own ID as `revision_id`, and appends its ID to the reported lineage.

Transitions are processed in supplied order. A forward reference, cycle, missing parent or duplicate transition ID is rejected. Two transitions can have the same parent, making distinct branches. A child begins from its named parent's full state; it never inherits a sibling's dirt removal, repairs, part installation or seeds. Merging branches is unsupported. Author a new sequential transition against the selected parent when combining work is intentional.

Bind each new transition to the source digest or to a previous plan record's `state_sha256`. Start with an empty transition list to validate a baseline, then add a stage against a known digest. The emitted `state` is a standalone snapshot and can be retained and passed to `digest`. Do not bypass a digest mismatch by blindly replacing the hash: compare the changed source, preconditions and scope, then re-author and review the proposal.

Operations in one transition run in order. Their `from` values or `from_part_id` must match the state at that point. Every operation appends a globally unique ID to its component's `event_history`, including successive repairs and repainting in a single transition. Reusing an event ID from the source or another branch is rejected. This preserves declared event identity; it does not prove that a repair actually happened.

Compatibility is checked on the source and at the end of every complete transition. This permits a coordinated package installation to change two mutually related components in one transition. The intermediate operation order is not a verified safe physical assembly sequence. Inspect installation access and intermediate support separately when those matter.

## 4. Use narrow operations

Every operation requires `id`, `kind` and `component_id`. An operation changes only one named component. The following non-replacement forms also require `from` and `to`, which must differ and refer to declared labels:

| `kind` | Additional field | Allowed change |
|---|---|---|
| `clean` | None | `soil` only. |
| `repaint` | None | `coating` only. |
| `repair` | `field` | Exactly one of `geometry`, `corrosion`, `attachment`, `function`. |
| `damage` | `field` | Exactly one of `geometry`, `soil`, `coating`, `corrosion`, `attachment`, `function`. |

For a car attachment-repair example:

```json
{
  "id": "repair_fender_mounts",
  "kind": "repair",
  "component_id": "fender_fl",
  "field": "attachment",
  "from": "hanging",
  "to": "secure"
}
```

There are no arbitrary patch dictionaries, expression fields, command hooks or scene-asset paths. Unknown fields are errors. A repaint cannot also name geometry, mapping or a new seed. An attachment repair cannot also set function. A combined repair requires separately named operations, with separate history entries and verification obligations.

The hard scope limits are enforced; the physical meaning of supplied labels is not. Calling a damaged mesh `straight`, or hiding an entire mesh change behind a coating label, remains a false or incomplete author declaration. Observe the implementation to establish that only the allowed resources changed. Real coupled damage can affect several fields or components; record each effect explicitly. Do not infer the direction or severity of damage from the operation's name alone.

All non-replacement operations retain component and instance IDs, part identity and history, variant, global seed, appearance seed, mapping and unrelated fields. Components with no operations are copied unchanged. A targeted material correction cannot reseed the rest of a car or street.

## 5. Make replacement and upgrade explicit

`replace` and `upgrade` require `from_part_id`, `variant_id`, `new_part_id`, `reset` and `retain`. An upgrade must choose a different declared variant. A replacement may install another part of the same variant. Both require a fresh part identity that has not appeared in any source history or other planned branch, while retaining the existing component and instance IDs.

`reset` and `retain` must be disjoint and together cover exactly these nine fields:

```text
geometry, soil, coating, corrosion, attachment, function, equipment,
appearance_seed, mapping_id
```

Each reset condition field receives the selected variant's authored default. Reset mapping receives that variant's mapping ID. Reset appearance seed requires an explicit integer `appearance_seed` on the operation; providing it while retaining the seed is rejected. Retained values are copied exactly from the removed part's declared state. Retaining a mapping or equipment value incompatible with the new variant is rejected. Retention never means the helper transferred a UV layout, painted surface, physical fastener or runtime state.

The replacement appends the new part to `part_history` and the installation event to `event_history`. No prior identities or events disappear. The output records both reset and retain choices so a reviewer can see whether a finish, wear condition or seed was deliberately carried forward. For a fresh replacement, explicitly reset the relevant damage and finish fields; for a donor or re-used part, use source-supported defaults and retention rather than an unexplained reset to pristine.

Removal, storage, disposal, resale or continued presence of the old part is outside this helper. Record its disposition in the project. Update actual mass ownership, collision ownership, transforms, attachment resources, service connections and simulation bodies when applying a replacement. Do not leave both the removed and installed part contributing the same mass or function. Runtime mutable damage, detachment and save-game state remain separate implementation and verification responsibilities.

Reinstalling a previously recorded physical part, moving it between slots, or adding/removing component slots is outside this bounded contract. Use the project's inventory/state implementation and preserve that part's true identity; do not mint a new identity for the same part to evade the fresh-part rule. Observe the resulting configuration before authoring a new scoped baseline for this helper.

## 6. Run a new-output-only plan

Validate the packaged example using the actual resolved skill directory:

```sh
python3 "/absolute/skill/scripts/condition_progression.py" validate \
  --input "/absolute/skill/assets/condition-progression.example.json"
```

For project work, compare against a separately retained current authored snapshot and write a new candidate:

```sh
python3 "/absolute/skill/scripts/condition_progression.py" plan \
  --input "/absolute/project/condition-proposal.json" \
  --current-state "/absolute/project/current-state.json" \
  --output "/absolute/project/condition-plan-001.json"
```

`--current-state` is optional so a self-contained example or proposal can be inspected. Without it, the report says `current_state_comparison: "not_supplied"`; only the embedded source and its declared binding were checked. With it, the supplied standalone snapshot must match `source_state_sha256` exactly under canonical JSON hashing, and the report says `matched`. The helper does not know whether that external snapshot was freshly captured or whether the live scene has since changed.

The CLI's `input_sha256` hashes the exact proposal file bytes. Programmatic `build_plan(contract)` uses canonical JSON and reports `input_digest_mode: "canonical_json"`. A CLI report uses `file_bytes`. Neither mode signs or authenticates a producer. The report retains the supplied source and each derived snapshot, source/parent/result digests, lineage, operation changes, unchanged component IDs and verification obligations.

`plan` requires a new `.json` output. Existing paths, including dangling or ordinary symlinks, are refused. A temporary file is published with an exclusive filesystem link, so a concurrent destination creator cannot be overwritten. Contract or file failures exit with code 2 and a JSON `blocked` error on stderr; no failed plan is published. `validate` writes no file. `digest` accepts only a standalone snapshot and writes its summary to stdout.

Inputs must be UTF-8 JSON at most 4 MiB. Duplicate keys, unknown fields, NaN/Infinity, floating-point overflow, booleans in integer fields and malformed or out-of-range values are rejected. Both project and appearance seeds are integers in `0..2^53-1`. Bounds are 256 components, 16 variants per component, 64 allowed labels per condition field, 64 transitions, 128 operations per transition and 1,024 new operations across the proposal. Each component permits at most 128 part-history IDs and 1,024 event-history IDs. Dependency and requirement maps are bounded by 256 components. These are supported contract limits, not production asset budgets.

## 7. Read verification obligations proportionately

`run.status: "completed"` means planning finished. `check.status: "pass"` covers only `declared_state_transition_consistency`. `stage.readiness` remains `unverified`, and every verification obligation remains `unverified`. A valid proposal proves no built geometry, repair quality, structural safety, engine behavior, material match or rendered result.

Direct condition changes request relevant check categories. Geometry changes include shape, clearance, collision and binding; surface changes include appearance and material mapping; attachment changes include interfaces, motion and clearance; function changes require functional observation. Geometry, corrosion and attachment changes also require mass and runtime review because the applied repair can change physical resources, mass or centers. Replacement and upgrade request the full categories plus part identity and scene resource mapping. Declared downstream dependencies are followed transitively and conservatively invalidate the full check set, including when a dependent also receives a direct change. These category names are a review queue, not executable tests or mandatory applicability claims for every asset.

Resolve the categories through the existing scene, dependency, mass, motion, material and runtime workflows. State why a category is inapplicable to a particular component rather than claiming it passed. Preserve unaffected evidence only after establishing that its actual dependencies did not change. Compare the accepted source and candidate in the same useful views; verify geometry, attachments, materials and function independently. Reopen the saved candidate and confirm protected identities, seeds and mappings. Do not convert this JSON report into a renderer or engine readiness certificate.

## 8. Run the portable contract tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s "/absolute/skill/tests" -p "test_condition_progression.py" -v
```

Tests use synthetic declarations and temporary files. They cover separate condition scopes, unchanged components and seeds, sequential event history, exact source/parent/current-state binding, branch isolation, replacement retention, fresh part identity, incompatible variants/interfaces, dependency invalidation, strict JSON and exclusive CLI output. They establish helper behavior only. Actual assets, visual repairs, service behavior, vehicle operation, renderer output and engine persistence require their own observations.
