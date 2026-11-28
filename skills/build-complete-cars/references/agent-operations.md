# Coordinated vehicle construction and preservation

Use one canonical writer for each live scene. Parallelize research and isolated candidates with explicit interfaces. Start from the actual user brief and project state; a narrow repair should not regenerate an accepted car.

## 1. Observe before proposing edits

Identify available Blender access, version, saved path, active scene/view layer, frame/pose, renderer, units and unsaved state where observable. Distinguish a live session from a background process reading a saved file. Identify target-engine access separately. Installing a skill does not install Blender, a connector, a shader library or a deformation solver.

Use supported APIs and inspect their actual properties before issuing writes. Prefer direct data operations where they avoid fragile active-object or selection context. Read subprocess exit status and fresh structured output together. In background Blender calls, place `--python-exit-code 1` before `--python`; a Python error can otherwise leave misleading process status.

Inspect relevant images as images. Console output, material names and polygon counts cannot establish the modeled result. Save requested candidates, reopen when persistence matters, and inspect their actual geometry, binding and appearance. Retain source data needed to reproduce consequential results.

## 2. Define agent responsibilities

| Role | Own decisions and outputs | Must hand off |
|---|---|---|
| Lead and integrator | Vehicle identity, metric frame, package, component registry, source conflicts, acceptance and dependency graph | Accepted revisions, hardpoints, protected resources and scope |
| Body and cabin builder | Primary surfaces, openings, closures, cabin package and their visible joints | Attachment frames, part boundaries, evaluated candidate and comparison images |
| Mechanical and deformation builder | Engine, drivetrain, suspension, brakes, structural representation, mass ownership and solver bindings | Interface contracts, sampled poses, runtime assumptions and actual checks |
| Appearance and independent review | Materials, reflection diagnostics, reference comparison, night/cockpit/damage views | Specific discrepancies with image evidence, scope and required corrective tests |

Combine roles when fewer agents are available. Sequence independent review after construction, using original references, explicit criteria and actual candidate artifacts. For important visual alternatives, withhold the builder's preferred choice and allow ties or insufficient evidence. Agent agreement does not add missing source measurements.

Give each task a base revision, permitted stable IDs and fields, protected state, source set, expected artifacts, verification requirements and interface definitions. A mechanical builder cannot move accepted wheel hubs to fit a guessed engine; propose a package change with its dependencies. A body builder cannot delete a structural proxy because it is hidden in a beauty view.

## 3. Make interfaces explicit

Define component hosts, mount frames, pivots, intended movement, contact/clearance regions, material ownership, mass ownership and exported identity. Keep units and handedness explicit. Do not depend on a Blender object's readable name alone as enduring identity; maintain the project's stable ID mapping and reject duplicates.

Keep render geometry, control cages, collision resources, suspension/closure rigs, deformation structures and bindings as separate resources with documented relationships. Shared meshes, node groups, images and linked collections remain shared dependencies even when the top-level object is copied.

Track changes through the actual dependency graph. A wheelbase edit can affect body proportions, cockpit package, driveshaft, floor, suspension anchors, physics and camera comparisons. A seat-material tint should not reseed panel damage or move mechanical hardpoints. Refresh only the affected checks while retaining evidence for unchanged dependencies explicitly.

## 4. Execute and recover candidates

Record operation identity, base revision, intended resource changes, new file paths and relevant input hashes before a substantial edit. Prefer target-setting operations over repeated additive changes. Keep the current accepted source and an independently inspectable candidate.

After an exception or timeout, inspect the scene and any partially written outputs before retrying. The package does not provide a general transaction or rollback manager. Do not broadly clear the scene, delete unnamed objects, apply all modifiers or overwrite a user's current file as a recovery shortcut.

Before integration, compare current relevant state with the candidate's base. Preserve later user edits and resolve conflicts deliberately. Verify the resulting scene after integration; individually accepted parts can still collide, duplicate mass, conflict in material ownership or bind to the wrong rig when combined.

## 5. Report evidence proportionately

Keep execution, a criterion's result and stage readiness separate. A script that runs has not passed a visual comparison; a constraint pass at five poses has not proved a continuous motion sweep; a complete evidence index has not validated a physical crash model.

Use the exact tool guides and [quality-gates.md](quality-gates.md). Hash retained artifacts and declared dependencies, preserve limitations and distinguish documented facts from editable assumptions. Unsupported and unavailable required checks remain unverified or blocked. Continue useful work in the verified scope without inventing a pass.

Stop optional refinement when the requested scope meets its criteria and another change has no concrete expected benefit. Reopen accepted outputs, package dependencies when transfer is requested, and state the remaining uncertainty in ordinary project language.
