# Declared dependencies and current evidence

Use this guide when a project needs reproducible evidence reuse after local edits. `scripts/dependency_graph.py` fingerprints a declared directed acyclic graph and recomputes current input state. It does not discover Blender dependencies, execute generators, lock files, or certify complete scene coverage.

## Contents

1. Declare the relevant graph
2. Produce a snapshot
3. Compare an edit
4. Connect readiness to current inputs
5. Choose the right observation boundary

## 1. Declare the relevant graph

Use UTF-8 JSON with schema version `1.0`, a persistent `graph_id`, a nonempty `nodes` array, and optional `targets`. Every node has a unique `id`, `kind`, optional `depends_on` array, and the fields appropriate to its kind. Paths resolve relative to the graph definition.

| Kind | Required content | Fingerprinted content |
|---|---|---|
| `file` | `path` | Complete file bytes, resolved path, optional `value` parameters, parent digests |
| `json` | `path`, `pointer` | Selected JSON value, resolved path, pointer, optional parameters, parent digests |
| `value` | `value` | Canonical JSON value and parent digests |
| `derived` | Nonempty `depends_on` | Declared parameters and parent digests; no command executes |

Use `value` on a derived node for the generator/method version and relevant configuration. A derived node describes what an artifact depends on; its digest does not prove that the artifact was regenerated. Retain actual output hashes in the evidence record.

```json
{
  "schema_version": "1.0",
  "graph_id": "passage-pilot",
  "targets": ["projection"],
  "nodes": [
    {"id": "geometry", "kind": "json", "path": "probe.json",
     "pointer": "/covered_observation_sha256"},
    {"id": "reference", "kind": "file", "path": "front.png"},
    {"id": "camera", "kind": "file", "path": "camera.json"},
    {"id": "projection", "kind": "derived",
     "depends_on": ["geometry", "reference", "camera"],
     "value": {"method": "normalized_landmark_error", "version": "2.0"}},
    {"id": "coating", "kind": "file", "path": "coating-parameters.json"},
    {"id": "appearance", "kind": "derived",
     "depends_on": ["geometry", "camera", "coating"]}
  ]
}
```

This example is deliberately partial. Real appearance checks also need their actual map files, masks, relevant node parameters, lighting, color management, renderer version, and captures. Declare them before relying on reuse.

The JSON selection uses RFC 6901 pointers: an empty pointer selects the entire document; `/a~1b` selects key `a/b`; `~0` represents a literal tilde. Missing fields block the node. Duplicate JSON keys, duplicate IDs/dependencies, unknown schema fields/parents/targets, cycles, and nonfinite numbers are rejected. Node order and dependency order do not affect the digest. The supported limits are 10,000 nodes and 64 MiB per parsed JSON file; ordinary file nodes are streamed for hashing.

## 2. Produce a snapshot

Run with host Python 3.10 or later; no third-party package is required:

```bash
python "/absolute/skill/scripts/dependency_graph.py" \
  --graph "/absolute/project/qa/dependencies.json" \
  --scene-revision "candidate-014" --contract-version "3" \
  --output "/absolute/project/qa/dependencies-014.json"
```

Optional repeated `--target ID` overrides the definition's target array. Without either selection, the targets are all terminal nodes. Each target includes its complete ancestor closure. Unavailable inputs in an unrelated branch remain visibly blocked but do not block an independent selected target.

The output contains per-node own and recursive dependency digests, source paths/hashes, target closure, `status`, and a `scope` object usable by `evidence_tools.py --context`. A `ready` snapshot means its selected declared inputs were available for fingerprinting. It is not an accepted camera, material, clearance, or visual check.

Exit `0` means the selected dependency targets resolved; `3` means a selected target is blocked; `1` means invalid input or execution failure. Output must be a fresh `.json` path. Existing destinations, symlinks, and input collisions are refused. A missing result after exit `1` is expected; never reuse a previous path as fresh evidence.

## 3. Compare an edit

Pass `--baseline /absolute/project/qa/dependencies-014.json` and a new output path. The `comparison` distinguishes directly changed nodes, affected descendants, added/removed nodes, ready unchanged nodes, and blocked nodes. `same_target_digest` is false when the target could not be established.

If only the coating parameters change in the example, the appearance branch becomes different while the projection branch remains applicable at the dependency level. If geometry changes, both branches become different. Reusing unchanged evidence still requires compatible scene/contract identity and retained artifacts; do not relabel an old report to evade a changed revision.

Selected JSON fields can exclude volatile observation metadata such as a new run UUID. This keeps a repeated observation from invalidating identical geometry solely because it was measured again. The selected field must actually cover the property under review. The bundled probe's geometry digest excludes shader values, UVs, image pixels, and other documented properties; selecting it cannot verify those properties.

## 4. Connect readiness to current inputs

Add the optional `dependency_snapshot` field to an evidence gate contract:

```json
{
  "schema_version": "2.0",
  "stage_id": "projection",
  "scope": {
    "scene_revision": "candidate-014",
    "contract_version": "3",
    "dependency_digest": "REPLACE_WITH_ACTUAL_SNAPSHOT_DIGEST"
  },
  "dependency_snapshot": "dependencies-014.json",
  "required_checks": [
    {"id": "facade-projection", "method_id": "normalized_landmark_error",
     "tolerance": {"max_rmse": 0.01}, "allow_not_applicable": false}
  ]
}
```

The illustrative tolerance is not a default accuracy requirement. Resolve it from the task and annotation uncertainty before measurement. The digest placeholder is not usable evidence.

The gate now opens the snapshot's original graph definition, re-reads its declared sources, recomputes the selected closure, and compares the current digest with both the snapshot and required scope. A retained old successful report cannot hide a changed nested texture, camera, or geometry input that was declared in this graph. Missing or changed relevant inputs keep readiness `not_ready`.

Without `dependency_snapshot`, the gate retains its original narrower behavior: scope/method/tolerance consistency and hashes of directly retained artifacts. It does not recursively inspect arbitrary JSON contexts. Read `dependency_check.coverage` rather than assuming every gate invocation checks live dependencies.

## 5. Choose the right observation boundary

For a saved candidate, a complete `.blend` file node is conservative: any byte change invalidates dependent checks. For selective reuse, use explicit property snapshots with disclosed coverage, separate material/mapping manifests, and actual external files. Generating a snapshot from stale Blender observations does not make the live scene current.

Observe the relevant scene again before taking or validating a dependency snapshot when unsaved or later scene edits are possible. Keep compared candidates immutable while measurement runs. This helper detects current file changes at the time it reads them; it is not a transaction or concurrent-write detector. A ready result is not a lease on future state.

Use independent target snapshots for checks with genuinely different dependencies. When one gate requires a common scope digest, select the union of its required dependencies before producing the reports. Narrow reuse across scene revisions needs an explicit compatibility decision and fresh applicable evidence, not a rewritten label.
