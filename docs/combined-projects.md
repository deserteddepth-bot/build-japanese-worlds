# Matterwright: combined world and vehicle projects

Use the two specialist skills together when a car and its surrounding road environment belong to the same game. This guide defines their shared interfaces and review responsibilities. It is documentation for coordinated work; it does not add an installable skill or an automatic orchestrator.

## Route work by ownership

| Work | Responsible workflow |
|---|---|
| Roads, buildings, passages, services, vegetation, architectural materials and level dressing | [Build Japanese Worlds](../skills/build-japanese-worlds/SKILL.md), adapted to the project's architectural references |
| Bodywork, cabin, engine/drivetrain, wheels, suspension, steering, closures, vehicle materials and deformation preparation | [Build Complete Cars](../skills/build-complete-cars/SKILL.md) |
| Shared scale, placement, driving camera, clearance interfaces and target-engine integration | Project lead, using evidence from both specialists |
| Canonical scene or level changes | One designated writer at a time |

Parallelize research, read-only review and isolated candidates. Give each contributor a base revision, permitted resources, protected state and expected evidence. A specialist can propose a change to the other domain; its owner reviews and implements that change. Keep the existing road authoritative unless the task explicitly changes it.

## Establish one spatial contract

Record project units, world origin, ground datum, world axes and the vehicle's local-to-world transform. Preserve an established valid world frame. Store interface dimensions in metres and record the actual conversion from each authoring tool's coordinates; a scene unit label alone does not verify physical scale.

The car skill's local frame is right-handed: +X forward, +Y left and +Z up. Left and right mean the seated occupant's left and right while facing forward. They remain vehicle-local labels as the car turns; world Y does not determine which wheel is left.

For an Unreal handoff, document the complete basis and unit conversion. Unreal's target convention is +X forward, +Y right and +Z up. With aligned origins, an aligned source frame in metres and a target expressed in centimetres, the position example is `(x, y, z) → (100x, -100y, 100z)`. Source-left therefore becomes negative target Y. Apply placement transforms and the actual importer configuration explicitly; do not apply this conversion again if the pipeline already performs it.

Convert rotations, joint frames, normals and other directional data consistently with the basis change. Inspect winding, wheel spin, steering and asymmetric features after import. Use a known dimension and a clearly marked left-side fixture to catch scale or handedness errors. The [vehicle handoff guide](../skills/build-complete-cars/references/rigging-and-handoff.md) provides the target-specific requirements and sources.

## Share references and assets deliberately

Maintain one compact integration record linking the accepted world revision, vehicle revision and target project. Include the intended camera, route, vehicle operating states, relevant dimensions and source references. Keep measured values, assumptions and permitted fictional completion distinguishable.

Assign ownership by resource and field. Blender may own mesh topology, UVs, attachment anchors and source collision geometry while the engine owns approved material instances, lighting, vehicle configuration and level placement. Record exceptions and what must survive reimport. Use stable, distinct world and vehicle IDs; map source objects to target assets without silently renaming established identities.

Identify shared textures, materials and node groups before editing them. A vehicle paint revision must not alter roadside props through a shared mutable resource. Retain reference provenance and distribution permissions for any transferred assets. Follow the [environment handoff guide](../skills/build-japanese-worlds/references/unreal-worldbuilding.md) for ownership and representative reimport checks.

## Share condition rules while keeping specialist meaning

Use the [material and progression workflow](materials-and-progression.md) when cars or buildings change through the game. Both packages carry identical copies of the bounded condition planner and its contract, so either remains independently installable. Keep material research and assembly-specific repairs in their specialist guides. A slot, installed part, condition snapshot and event have stable project identities; a scene material or mesh name alone is insufficient.

Separate persistent repairs and upgrades from shared weather, time of day and current lighting. Global wetness can affect both domains; repainting one fender must not reset another car or a facade. Record how runtime impacts and authored workshop/renovation states combine, and verify the real state-to-asset bindings.

An installation can invalidate interfaces across the domains. A wider vehicle package or loose panel changes the relevant road/passage and collision review; new roadside construction can change vehicle visibility and illumination. Carry the affected envelope and condition revision in the exchange. Plan consistency does not prove fit, physical behavior, material fidelity or saved-game reconstruction.

## Exchange bounded candidates

Each exchange should contain the changed collection or assets, base revision, operation ID, source hashes, units/frame, dependency list, intended changes, protected resources and relevant observations. Include the required external material files and an explicit placement transform. Export only the agreed scope.

The canonical writer imports the candidate into a separate review location, confirms its base is still compatible, inspects comparable views and checks protected state. Resolve newer user edits before promotion. Retain the prior accepted version. A failed import can leave partial work, so inspect before retrying.

For routine integration, share lightweight interface geometry: road contact surface, passage envelope, vehicle bounds, wheel centres, relevant suspension states and camera location. These proxies communicate constraints; they do not establish final collision or continuous motion clearance.

## Keep acceptance scopes separate

Keep architecture gates G0–G6 and vehicle gates V0–V8 attached to their respective assets. An accepted facade does not establish a working suspension, and a vehicle's sampled linkage check does not establish passage clearance. Refresh evidence affected by an integration change while retaining compatible evidence for unchanged resources.

Check the combined result in the actual target engine when runtime delivery is required. Inspect physical size, placement, render and movement collision, wheel contact, steering and suspension, camera visibility, materials, lighting and the requested performance conditions. Exercise deformation, mounts and damage only when those behaviors belong to the deliverable, using the selected solver. Verify a representative reimport and reopened persistence.

Record the tested engine version, settings, route, states and source revisions. Host validation, mocked engine tests and Blender renders retain their documented scope. If engine access is unavailable, deliver useful prepared sources and identify the required runtime checks that remain unverified.

## Integration examples

| Situation | Exchange and review |
|---|---|
| Car passes through a building or tunnel | Vehicle owner supplies dimensions and relevant motion states; world owner supplies the passage and collision sources. Review coverage of the route envelope and actual target movement, including close approaches. |
| Cockpit drive through a detailed street | Vehicle owner supplies the accepted eye/camera transform and allowed look motion. World owner uses that route to prioritize visible construction. Inspect the combined drive for occlusion, window appearance, exposure changes and streaming. |
| Wheelbase or ride height changes | Vehicle owner revises the package and dependent mechanisms. Integrator refreshes affected wheel contact, camera, passage and target-physics evidence; unrelated facade evidence can remain valid. |
| Night lighting or wet-road revision | World owner changes the agreed lighting or road material scope. Review vehicle paint, glass, lamps and visibility in that context, preserving separately owned vehicle materials and engine overrides. |

Deliver the accepted world and vehicle sources, their mapping to target assets, required dependencies and a concise record of what was observed together. Keep unresolved assumptions tied to the specific asset or interaction they affect.
