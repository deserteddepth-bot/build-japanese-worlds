# Supplied-cell volumetric clearance

Use `scripts/blender_clearance.py` to check a supplied union of closed convex volumes against a declared set of evaluated obstacles. Author the cells first. The helper does not generate a road envelope, infer a passage from images, or establish that arbitrary cells cover an actual curved route.

## Contents

1. Supported question and geometry
2. Input and execution
3. Connectivity and safety margin
4. Report and evidence
5. Limits and conservative outcomes
6. Primary sources

## 1. Supported question and geometry

The question is: **Does any selected evaluated obstacle occupy or touch any supplied cell, within numerical epsilon?** Treat the cells as a union, including their interiors. The method detects a beam wholly inside a cell and an obstacle that completely encloses a cell, even when their boundary surfaces never intersect.

Each named cell must be one connected, closed convex `MESH` object after evaluation. Obstacle meshes are separated into connected components. A supported component has finite, distinct vertices; nondegenerate edges; planar convex faces; consistent winding; exactly two faces per edge; a single manifold neighbor cycle at each vertex; a connected spherical boundary; and every vertex behind every outward face plane within epsilon. The helper validates these conditions without repairing, triangulating, convexifying, or changing the scene. Global reversed winding and mirrored or nonuniform transforms are supported. Open, nonconvex, collapsed, or malformed cells block the check.

For supported cell/component pairs, the separating-axis test projects all vertices onto both sets of face normals and every nonzero cross product of an edge direction from each solid. A separating projection interval establishes disjointness; checking face normals alone is insufficient in 3D. World-axis bounds are used only for conclusive disjointness and broad-phase pruning. They are not used to declare an intersection. See C1.

The helper obtains evaluated meshes with the current dependency graph and releases each temporary mesh with `to_mesh_clear()`. It applies the evaluated object's world transform for ordinary objects and the occurrence's own `matrix_world` for instances. This includes modifiers supported by the mesh conversion and the active dependency-graph mode. It copies instance iterator data immediately, as required by Blender. See C2–C3.

## 2. Input and execution

Use a saved candidate and a fresh background Blender process. Choose a new operation ID and a nonexistent output path for each attempt. Resolve the paths to the current environment.

```bash
blender --background "/absolute/project/candidate.blend" \
  --python-exit-code 1 \
  --python "/absolute/skill/scripts/blender_clearance.py" -- \
  --spec "/absolute/project/qa/clearance_spec.json" \
  --operation-id "op-027-clearance" --check-id "passage_cells" \
  --output "/absolute/project/qa/clearance_op027.json"
```

`--python-exit-code 1` must precede `--python`; the script checks for it. Require both the successful process and the fresh, matching JSON result. An exception otherwise need not produce a failing Blender exit status. See C4.

Supply this strict JSON format, replacing the illustrative names and values with the project contract:

```json
{
  "schema_version": "1.0",
  "cells": ["Passage_Entry", "Passage_Interior", "Passage_Exit"],
  "obstacles": {
    "scope": "view-layer",
    "collections": ["Architecture"]
  },
  "connectivity": "required",
  "numerical_epsilon": 0.000001,
  "declared_margin_already_in_cells": 0.15,
  "scope": {
    "scene_revision": "candidate-027",
    "contract_version": "passage-contract-3",
    "dependency_digest": "actual_digest_for_the_declared_project_dependencies"
  }
}
```

All numeric lengths are **world Blender units**, independent of the scene's displayed unit system. `numerical_epsilon` must be finite and positive. `declared_margin_already_in_cells` must be finite and nonnegative. Set them deliberately for the model's scale. The example values are not recommended engineering clearances. The report records nominal scene scale but does not verify physical dimensions.

`cells` contains unique exact object names in the active view layer. Each name must resolve uniquely. Cells are taken at their ordinary evaluated placements; instanced cells or cells emitting instances block the check. A supplied cell may not also be explicitly named as an obstacle.

`obstacles.scope` must be `view-layer` or `scene`. Omit `objects` to select all objects in that scope, or give a nonempty unique list of exact names. Optional `collections` intersects that selection with the named active-scene collections and all their recursive members; omit it for no collection filter. Explicitly empty `objects` or `collections` lists are rejected, as are missing named selectors and empty filtered selections. The direct cell objects are excluded and listed in coverage. An unfiltered scene containing only cells can therefore establish an empty supplied passage.

Generated obstacle occurrences are included when their source or immediate instancer is selected. Select the instancer when a collection source is not itself in the active scene. Occurrence keys identify a particular observed placement; they are not durable project UUIDs. `scene` selection does not magically evaluate excluded view-layer objects: these become unverified. Nested or unusual instance provenance remains bounded by the actual active-dependency-graph iterator and the stated source/immediate-instancer rule.

`scope` is optional for a standalone geometry query. Its three strings are copied as caller declarations, not authenticated. Supply all three, with an actual dependency digest, before using the result in a project gate. The top-level scope is deliberately separate from `obstacles.scope`.

## 3. Connectivity and safety margin

Set `connectivity` explicitly to `required` or `not-required`. For required connectivity, the helper builds a graph of cell pairs with a verified common interior point. It clips the segment between the two cells' vertex centroids against their inward-offset face half-spaces, then checks the resulting witness strictly inside both cells. A connected witness graph establishes a connected supplied union within numerical tolerance.

This witness method is conservative. Some intersecting convex cells do not share a point on that centroid segment. Face-, edge-, or point-only contacts also do not establish a strict witness. If no witness graph connects the cells but SAT still permits their connection, connectivity is `unverified`. If even the possible-intersection graph is disconnected, connectivity fails. Author a resolved overlap between adjacent cells when continuous volume coverage matters. The report retains witness coordinates and groups of connected cell indices.

With `not-required`, connectivity is still reported but does not control the supplied-cell clearance result. Use this only when the contract permits disconnected test regions. Neither setting proves that the union contains the required route, every curved segment, a swept cross-section, or a moving envelope. Keep that separate coverage check unverified until supported by independent construction and evidence. Both coverage and connectivity records explicitly set `route_coverage_verified: false`.

`declared_margin_already_in_cells` records the author's stated physical buffer. The tool **does not apply or verify that margin**. Construct it into the cells and retain the relationship to the required profile separately. Numerical epsilon handles geometric comparisons; it is not a substitute for authored safety margin. A gap at or below epsilon is conservatively treated as a conflict. Projection gaps reported by SAT are not a minimum Euclidean distance measurement.

## 4. Report and evidence

The report uses the existing `schema_version: "2.0"` envelope: `run`, `scope`, `check`, `inputs`, `evidence`, and `limitations`. `run.id` is a new UUID; `run.operation_id` must match the requested operation. `check.method` is `{"id":"convex_cell_union_sat","version":"1.0.0"}`. `check.id` defaults to `clearance` or uses `--check-id`.

The exact tolerance object for a matching gate is:

```json
{
  "numerical_epsilon_blender_units": 0.000001,
  "declared_margin_already_in_cells_blender_units": 0.15,
  "connectivity": "required"
}
```

The report also contains evaluated cell bounds and geometry hashes, obstacle occurrences and component classifications, separating axes where needed, conflict pairs, unverified items, connectivity witnesses, current scene/frame/dependency-graph mode, runtime version, and preservation observations. `inputs` hashes the source `.blend`, specification, and exact helper implementation; these are retained evidence inputs. No separate scene or mesh file is written. `computed_geometry_sha256` covers the declared evaluated geometry observation, and `result_sha256` supports repeat comparisons while excluding operation/run IDs and timestamps. Neither is a hash of every Blender property. Retain linked files, geometry-driving images, simulation caches, and other external inputs in the project's separate dependency evidence: this helper does not discover or hash every external dependency, and its saved-file hashes alone cannot invalidate a report after those files change.

| Result | Meaning |
|---|---|
| `run.status: completed`, `check.status: pass` | Every included obstacle is separated from every supplied cell, or conclusively excluded; required connectivity has witnesses |
| `completed` / `fail` | A supported pair contacts/overlaps within epsilon, or required cells are conclusively disconnected |
| `completed` / `unverified` | An overlapping component, generated-geometry coverage, numerical/complexity limit, or required connectivity remains unresolved |
| `completed` / `blocked` | Supplied cells are invalid/unsupported/instanced, or preservation could not be established |
| `failed` / `blocked` | Input, execution, or observation failed; inspect `run.error` |

A known conflict remains `fail` when other items are also unverified; inspect both lists. `pass` never means full route, rendering, engineering, or engine readiness. The evidence gate accepts this envelope directly when scope, method, tolerance, and retained artifact hashes match its contract. Do not invent a route-coverage pass from this report.

Only a written pass exits zero. Other outcomes raise after writing the structured report and exit one under the required Blender flag. Argument or output-path errors may prevent a report; inspect the console result and process status. The output must be a fresh `.json`, cannot be a symlink, and cannot replace any existing file. Publication is atomic through a temporary file in the same directory and an exclusive hard link. A failed or repeated attempt needs a new output path; old reports are never overwritten.

The helper does not invoke save or geometry-edit operators. It checks the saved input's full SHA-256 before and after, records the initial and final dirty flags, and blocks on a detected change. Blender can already report a dirty flag after loading in a fresh process; its initial value alone does not establish an edit. Unchanged file content and unchanged dirty flag are bounded observations, not proof of every in-memory property or the user's separate unsaved GUI session.

## 5. Limits and conservative outcomes

Supported obstacle conversions are `MESH`, `CURVE`, `SURFACE`, `FONT`, and `META`, followed by the same closed-convex component validation. If an open, nonconvex, or otherwise unsupported mesh component's complete world-space vertex bounds are disjoint from every cell by more than epsilon, it is safely excluded. If those bounds overlap a cell, it remains unverified; no convex hull or surface-only approximation is silently substituted.

`EMPTY`, `CAMERA`, `LIGHT`, `ARMATURE`, `LATTICE`, and `SPEAKER` are explicitly excluded as nonsurface helpers; their generated obstacle instances are considered separately. Other types remain unverified. Objects with Geometry Nodes or particle systems remain unverified even when their returned mesh is far away: mesh conversion alone does not establish that all nonmesh output was observed. Author and validate suitable explicit mesh proxies in a declared scope when the actual representation is unsupported, and keep proxy fidelity as its own check.

The limits are 512 vertices and 1,024 faces per convex component, 200,000 candidate axes per SAT pair, 1,000,000 vertices per evaluated mesh snapshot, and 10,000 selected direct objects plus 10,000 generated occurrences. Disjoint component bounds can be excluded before convex-complexity validation. A limit never silently truncates into a pass. Use appropriately scoped convex architectural pieces; this is a bounded Python helper, not a high-throughput general collision engine.

Face planarity, convexity, distinctness, and interior tests use the supplied epsilon. Extremely small or ill-conditioned cells and epsilon below the world-coordinate floating-point guard are unsupported. The implementation uses floating-point arithmetic, not exact predicates or interval-certified geometry. Treat borderline conflicts conservatively and inspect the authored geometry. Do not describe a pass as engineering certification.

The observation covers only the current frame, active dependency-graph mode and declared selection. Viewport evaluation does not certify render-only modifiers, shader displacement, other frames, hidden/excluded collections, simulation paths, or target-engine collision. Run separate required checks for those scopes.

The implementation was exercised in Blender 4.3.2 on 21 controlled geometry fixtures: empty cells, containment in both directions, transformed instances, mirrored transforms, evaluated Solidify, touching/gaps, overlapping open/nonconvex geometry, disjoint unsupported geometry, disconnected mesh components, invalid cells, explicit connectivity, and a separated pair requiring an edge-cross-product axis. Repeated runs preserved deterministic geometry/result digests and byte-identical inputs. Separate checks exercised operation IDs, malformed input, output/input collisions, symlink refusal, missing-exit-flag refusal, and direct evidence-gate acceptance. These tests establish bounded helper behavior, not architectural route fidelity or production scene quality.

## 6. Primary sources

- **C1:** David Eberly, [Intersection of Convex Objects: The Method of Separating Axes](https://www.geometrictools.com/Documentation/MethodOfSeparatingAxes.pdf), section 4. Supports the full convex-polyhedron axis set and projection test; no arbitrary nonconvex guarantee is inferred.
- **C2:** Blender 4.3 API, [Dependency graph](https://docs.blender.org/api/4.3/bpy.types.Depsgraph.html). Supports evaluated meshes, modifier evaluation, temporary mesh ownership, cleanup, and instance-iterator constraints.
- **C3:** Blender 4.3 API, [DepsgraphObjectInstance](https://docs.blender.org/api/4.3/bpy.types.DepsgraphObjectInstance.html). Defines evaluated occurrence objects and generated world matrices.
- **C4:** Blender 4.3 manual, [Command-line arguments](https://docs.blender.org/manual/en/4.3/advanced/command_line/arguments.html). Defines `--python-exit-code` and order-sensitive background execution.
