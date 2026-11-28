# Verification and acceptance

Use this reference to define acceptance, compare revisions, diagnose defects, and state what the evidence proves. Apply only checks relevant to the requested scope. Read construction and material rules in their specialist references; use this document to make their outcomes observable. See [runtime.md](runtime.md) for executable helper contracts and supported interfaces.

## Contents

1. Evidence records and status
2. Dependency invalidation
3. Measurement and uncertainty
4. Acceptance rubrics
5. Differential diagnosis
6. Scope-aware stage gates
7. Independent review and expansion
8. Stop and delivery criteria
9. Test ladder
10. Fresh task families

## 1. Evidence records and status

Keep execution, judgment, and readiness separate:

| Field | Values | Meaning |
|---|---|---|
| `run.status` | `completed`, `failed`, `not_run`, `unavailable` | Whether the declared operation actually executed successfully. |
| `check.status` | `pass`, `fail`, `unverified`, `blocked`, `not_applicable` | What its evidence establishes against the criterion. |
| `stage.readiness` | `ready`, `not_ready`, `not_applicable` | Whether the current scope satisfies the stage's required checks. |

A completed render can reveal a failed check. A computed metric without a previously specified tolerance remains `unverified`. Use `blocked` for an identified obstacle preventing evaluation; use `unverified` when proof is absent or insufficient. Require a reason for `not_applicable`; absence of access is not inapplicability. Never turn a successful plan, helper unit test, or file-existence check into proof of scene quality.

Use this minimal evidence envelope, with actual hashes replacing unknown values before acceptance:

```json
{
  "schema_version": "2.0",
  "run": {
    "id": "run-014",
    "status": "not_run",
    "tool": "landmark-comparison",
    "tool_version": null
  },
  "scope": {
    "scene_revision": "candidate-08",
    "contract_version": "3",
    "dependency_digest": null
  },
  "check": {
    "id": "facade-projection",
    "status": "unverified",
    "method": {"id": "normalized-landmarks", "version": "1"},
    "measurements": {},
    "tolerance": {},
    "reason": "Comparison has not executed; criterion remains unresolved."
  },
  "inputs": [
    {"path": "references/front.png", "sha256": null, "role": "reference"}
  ],
  "evidence": [],
  "limitations": ["Rear geometry is not observed in this reference."]
}
```

This is an unresolved example, not passing evidence. Record unknowns as null or explicit unresolved fields with reasons; never replace them with zero, an empty success result, or invented confidence. Add uncertainty, object IDs, view IDs, timestamps, and provenance when relevant. Record each evidence artifact's path, SHA-256 hash, and role. Include original images alongside annotations.

Hash the actual inputs consumed: references and crops, relevant scene state, camera settings, material dependencies, comparison settings, and method version. A saved `.blend` hash does not describe unsaved changes. Include the live observation's coverage and unsupported properties when constructing its dependency digest; a partial probe cannot certify everything outside its coverage.

Define a gate contract with `schema_version`, `stage_id`, the same `scope` fields, and `required_checks` entries containing `id`, `method_id`, a `tolerance` or rubric object, and `allow_not_applicable`. Report its result as `stage: {id, readiness, checks, reason}`. Default `allow_not_applicable` to false. The method and tolerance in accepted evidence must match the predeclared contract. A machine-valid record still requires credible measurements and direct visual inspection where specified.

## 2. Dependency invalidation

Maintain a directed acyclic graph from authoritative inputs through derived artifacts to checks and gates. Include only relevant dependencies, but include shared and nested resources. For example:

| Changed input | Invalidate dependent evidence |
|---|---|
| Reference crop, lens, or camera transform | Landmark fit, silhouettes, aligned comparisons, affected visual reviews |
| Evaluated geometry or route envelope | Contacts, clearance, related renders, affected exports |
| Mapping, shared masks, material parameters | Affected appearance checks and exported material checks |
| Lighting or display transform | Appearance comparisons using that setup |
| Validator, exporter, or renderer version | Results whose method or output can change |

Compare current input hashes and dependency digests before reuse and before candidate promotion. Propagate invalidation through descendants. Preserve historical results, but mark their current applicability as stale and treat the current check as `unverified` until refreshed. Never retain a current `pass` merely because its old image still exists.

Use `scripts/dependency_graph.py` for a declared file/value DAG and attach its snapshot to the gate when recomputation is required. The exact contract is in [dependencies.md](dependencies.md). It separates direct changes from affected descendants and can exclude volatile observation metadata through a deliberate JSON pointer. Its scope depends on what was declared; it cannot discover omitted Blender properties or refresh a stale live observation.

Do not invalidate unrelated evidence automatically. A local material change need not repeat road-clearance analysis when its dependencies are unchanged. Conversely, duplicating a material does not isolate a mutable nested group; follow actual dependencies. Record why reused evidence remains applicable. Reject evidence referring to a different scene revision or contract unless an explicit compatibility mapping establishes unchanged inputs.

## 3. Measurement and uncertainty

Set tolerances before evaluating the candidate. Derive them from the user's requirement, reference uncertainty, camera distance, image resolution, and intended motion. Document their source. Do not widen a tolerance merely to accept a failed result.

For landmarks, specify coordinate normalization, correspondence IDs, excluded points, weights, aggregation, and tolerance. Report both aggregate error and conspicuous individual residuals. Keep ambiguous or occluded landmarks out of hard fitting. A small average can conceal one misplaced opening.

For binary-mask intersection over union, use aligned images, the same crop and resolution, explicit foreground semantics, and declared excluded regions. Report empty-mask and missing-mask cases explicitly. Good overlap demonstrates agreement in the tested projection; it does not establish depth, construction quality, or realism. Preserve the original silhouette images for inspection.

Measure dimensions in a declared frame using evaluated state where appropriate. Keep image-space measurements distinct from world-space dimensions. Perspective, lens shift, cropping, and occlusion affect inference; do not compensate for an uncertain camera by silently changing protected geometry.

Use [reference-fitting.md](reference-fitting.md) for the bounded seeded camera method. Its held-out residuals test correspondences under supplied geometry/intrinsics, not hidden-depth truth. Use [clearance.md](clearance.md) for supported cell/obstacle intersections, with a separate route-coverage requirement. A connected union of empty cells can still omit part of the required curved passage.

Link derived values to their inputs and assumptions. Propagate plausible intervals through sensitive decisions, or compare a small set of bounded camera/geometry hypotheses. If plausible inputs produce materially different outcomes, retain that uncertainty in the acceptance judgment. Avoid false precision and unsupported confidence percentages.

Choose the next information source by its likely effect on a decision relative to acquisition effort. One measured width, side photograph, or view of a passage exit may resolve more than many additional mood images. If new evidence would not change the decision, continue using the recorded reversible assumption.

## 4. Acceptance rubrics

Use observable anchors rather than adjectives or a single realism score. Separate requirement-breaking defects, major visible defects, minor defects, and unresolved judgments. Specify relevant views and reference crops before review. Keep hard failures outside any weighted visual summary.

| Task | Required evidence | Example acceptance anchors |
|---|---|---|
| Reference reconstruction | Locked reference views, annotated landmarks, silhouette comparisons, independent side/rear inspection, assumption record | Protected dimensions and routes pass; visible floor lines and openings satisfy declared fit criteria; additional views expose no contradictory massing; hidden sides remain labeled as authored where unobserved. |
| Environment craft | District-reference crops, near/middle/distant views, neutral and final lighting, representative material/contact details, motion where requested | Defining assemblies correspond to the selected reference family; important attachments and ground relationships read coherently; surfaces retain intended scale; obvious repetition or unstable details trigger specific corrections. |
| Local edit | Exact target IDs, before/after captures under identical settings, dependency comparison, protected-state check | Requested regions show the intended change; unchanged regions retain their prior appearance and state; effects are judged in the image or relevant surface measure, not inferred from slider values alone. |

Make each rubric task-specific. For replacing two panels, identify those panels and the views where their replacement must be readable. For a reconstructed facade, identify which features distinguish the building. Do not penalize an accepted design hypothesis as though it were a failed measurement of an unseen surface.

## 5. Differential diagnosis

For a defect, record the symptom, location, competing explanations, cheapest discriminating observation, result, chosen correction, and required rechecks. Prefer observations that separate causes before changing parameters.

| Symptom | Discriminating observation |
|---|---|
| Lower wall appears too dark | Compare a neutral material under the locked lighting and the original material under inspection lighting; examine display settings separately. |
| Window appears flat | Inspect the same opening in clay from an oblique view, then restore the material. |
| Surface grain appears oversized | Compare mapping coverage against a known-size checker and geometry measurement before changing texture resolution. |
| Front matches but another view looks wrong | Keep comparison cameras fixed; inspect alternative depth and camera hypotheses against independent evidence. |
| Unrelated objects change after a local edit | Compare ownership and dependency fingerprints, including nested masks and groups. |

Treat these as diagnostic options, not automatic diagnoses. Change one coherent cause group, rerun affected checks, and compare with the best accepted candidate. If the observation cannot distinguish the hypotheses, record that limitation and seek a better observation rather than claiming certainty.

## 6. Scope-aware stage gates

Use gates as readiness checks, not permission requests. Continue authorized work when ready; repair or collect missing evidence when not ready. Determine applicability from the brief, not from convenience.

| Gate | Required readiness evidence |
|---|---|
| G0: Scope and baseline | Capabilities observed; targets, protected state, evidence sources, assumptions, and relevant acceptance criteria recorded. |
| G1: Spatial solution | Applicable camera/massing fit and primary spatial constraints checked; consequential uncertainty remains explicit. |
| G2: Representative assembly | One relevant assembly demonstrates construction depth, contacts, controlled materials, and dependable local editing. |
| G3: Integrated pilot | Required assembly relationships and representative surface states survive neutral and intended lighting; major defects resolved. |
| G4: Expansion and movement | Added modules preserve accepted content; required views, connections, and motion are checked. |
| G5: Target delivery | Requested export/import behavior, engine appearance, and performance verified in the actual target where required. |
| G6: Closeout | Final evidence matches delivered revision; dependencies and editable sources are present; remaining limitations are reported. |

All tasks need G0 and G6 at appropriate scale. A local correction can reuse unchanged earlier evidence and mark unrelated expansion or engine stages inapplicable with reasons. An unavailable required engine makes G5 not ready, rather than inapplicable. Deliver verified work while stating that limitation.

A stage is ready only when every applicable required check has fresh, admissible evidence and passes. Accept `not_applicable` only where the gate contract permits it. A failed, blocked, unverified, stale, or missing required check keeps the stage not ready. Do not let cosmetic improvements compensate for a hard failure.

### Conditional requirements for maintenance and renovation

When abandonment, maintenance history, staged renovation or runtime condition changes are requested, add explicit required checks to the gate contract. Use [architectural-condition-progression.md](architectural-condition-progression.md), [material-research.md](material-research.md) and [condition-runtime.md](condition-runtime.md).

| Gate scope | Additional acceptance requirement |
|---|---|
| G0–G1 | Define source and target condition, affected assemblies/regions, observed versus authored history, permitted operations and protected state. Keep occupancy, weather and service function independent from facade appearance. |
| G2 | Prove one actual assembly through a relevant local transition. Inspect substrate/coating identity, repair boundaries, geometric depth, stable masks and retained adjacent history in neutral and intended lighting. |
| G3–G4 | Compare intermediate and final states from fixed route views. Verify that cleaning does not heal cracks, repainting does not replace missing construction, and partial repairs leave unrelated regions unchanged. Include exposed receivers, removed vegetation traces and changed attachment/clearance where relevant. |
| G5 | Apply and inspect actual target state changes; verify per-instance isolation, required collision/service changes, streamed textures and route performance. Runtime persistence and renovation behavior need actual engine execution when requested. |
| G6 | Reopen and, where applicable, save/load and reimport. Preserve assembly/part identities, masks, history, occupancy and engine overrides according to their owners; report unresolved runtime checks. |

Include current condition/catalog snapshots, transition plan, actual material/mapping dependencies and relevant runtime state in evidence bindings. The bounded condition planner validates supplied state labels and transitions. It cannot observe a building, identify a real failure mechanism or prove that a repaired facade and its services work.

## 7. Independent review and expansion

Give reviewers the original brief, source references, locked rubric, and immutable captures. Withhold the builder's explanation and preferred candidate. Randomize A/B order, permit ties or insufficient evidence, and require localized observations supporting each preference. Review hard constraints separately. Shared-model agreement is not independent physical evidence.

Reserve some source views or route segments for evaluation rather than fitting. Use them to expose overfitting to the main camera. If a held-out view informs a correction, disclose that it has become development evidence and use a fresh withheld view when available. An invented view can test consistency but cannot verify an unobserved real facade.

Start with the smallest assembly exposing the difficult mechanism: an opening with its adjacent surface, a roof edge, or a passage junction. Promote it into a representative pilot containing the important combinations. Expand only after recurring defects are corrected. Recheck repetition and module relationships at expansion scale; a convincing isolated assembly does not demonstrate a convincing district.

Use human review for consequential visual judgments when available. Record reviewer scope and limitations; do not convert a preference into a percentage of photorealism.

## 8. Stop and delivery criteria

Stop optional refinement when required checks pass, important rubric defects are resolved, and another iteration lacks a concrete expected improvement. Preserve the best passing revision. After three unsuccessful corrections to the same defect, revisit the diagnosis, parameterization, or missing evidence instead of increasing detail.

If execution or evidence is blocked, finish the useful authorized preparation and deliver the best verified state. State which stage remains not ready and why. Do not describe preparation as construction, a still image as motion verification, or an untested export as production-ready. Report unresolved assumptions separately from observed defects.

## 9. Test ladder

| Level | What it can establish | What remains unproved |
|---|---|---|
| Document/planning review | Instruction clarity, scope handling, plausible workflow, explicit uncertainty | Construction and visual quality |
| Synthetic helper tests | Correct metric arithmetic, schema handling, rejection of invalid/stale records | Correct scene sampling and credible appearance |
| Controlled Blender fixtures | Observed geometry, scoped edits, determinism, dependency handling within probe coverage | Generalization to complex architecture |
| Rendered assembly and pilot | Appearance under tested references, cameras, lighting, and detail scales | Untested views, larger environments, runtime behavior |
| Target-engine route | Observed import, motion, streaming, and performance under recorded conditions | Other hardware, settings, or routes |

Advance claims only to the level actually executed. Keep fixture expectations outside the task prompt. Use fresh artifacts and minimal task-local context for forward tests; do not supply suspected bugs or intended fixes. No benchmark result is implied by this ladder.

## 10. Fresh task families

Use these as unexecuted task families; vary artifacts and constraints between runs:

1. Reconstruct a small office from differently cropped photographs, a parcel sketch, and one supplied dimension. Request reference analysis and an implementation contract. Run without Blender to test preparation only.
2. Take over a previous contractor's package of renders, manifests, and check records. Determine current completion and the next concrete work. Test evidence interpretation without claiming scene execution.
3. Complete a corner commercial building from three photographs while retaining an existing ramp and terrain. Require actual Blender construction and reference plus additional renders.
4. Replace two damaged metal panels at a specified entrance. Supply a scene and marked target image. Require the local result, protected-state evidence, and comparable renders.
5. Prepare an existing service street shortly after rain using supplied surface references and a fixed final camera. Require rendered material and contextual evidence.
6. Extend a short residential segment for a supplied camera route and target-engine specification. Require scene construction, export, and actual route execution for runtime claims.

Keep known fixture defects and ground truth in an evaluator-only record. Judge resulting artifacts against the original request, not the agent's account of how well it worked.
