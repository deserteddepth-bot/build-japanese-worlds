# Reusable architectural operations

Use this guide when turning a successful fragment into a controllable project kit. Prefer a small reliable architectural vocabulary over a generator that accepts an entire city in one opaque command. The bundled assembly study demonstrates a bounded implementation; it is not a regional building library.

## Contents

1. Expose architectural intent
2. Separate choices from deterministic construction
3. Make assembly interfaces explicit
4. Preserve surface history through edits
5. Allocate uncertainty and detail
6. Integrate specialist proposals

## 1. Expose architectural intent

Choose operations corresponding to relationships the agent can inspect: create a facade bay, form an opening in a host wall, place a frame in that opening, connect a drain to a receiving inlet, or allocate a route passage through an envelope. Specify world scale, local axes, host identity, anchoring, and outputs.

Useful parameters are opening width, reveal depth, sill projection, facade bay spacing, panel coverage, or maintenance state. A raw sequence of selected vertices and operator clicks is a fragile public interface. Keep low-level implementation inside the operation and check the installed Blender API before using version-sensitive behavior.

Prefer explicit data inputs and returned identities. Avoid hidden dependence on the active object, selection, cursor, current mode, global random state, or an inherited node socket ordering. If an operator requires context, set and restore it locally or run in an isolated candidate. Read [S18–S19](sources.md) for research on constraint-driven scene arrangement and explicit procedural interfaces; these are design foundations, not dependencies installed by this package.

An operation contract should identify:

| Part | Required content |
|---|---|
| Inputs | Typed parameters, units, accepted ranges, base revision, IDs and dependency fingerprints |
| Preconditions | Host exists, compatible scale/frame, space available, ownership and supported topology |
| Outputs | Managed objects/resources, persistent IDs, bounds, contacts, affected evidence |
| Preservation | Unchanged IDs, material branches, mapping frames, seeds and user-owned state |
| Failure | Observable reason and partial-state handling; no successful report after an exception |

## 2. Separate choices from deterministic construction

Let a planning or sampling layer choose an explicit parameter set. Persist that set. The builder should reproduce the same managed result from the same parameters, relevant inputs, and generator version. Do not draw new random values merely because a neighboring opening changed.

Expose random variation through explicit seeds or random-generator inputs. Distinguish a deterministic building operation from a sampler proposing a new district variant. Version the algorithm separately from the seed. A fixed seed does not stabilize a changed algorithm or mapping frame.

Choose discrete hypotheses before fine continuous fitting. Examples are facade system, bay count, roof type, and whether a visible dark region is an opening or glazing. Then fit dimensions and camera within that hypothesis. A numerical optimizer should not be expected to repair the wrong discrete interpretation by distorting unrelated dimensions.

Retain a small number of materially distinct candidates when evidence is ambiguous. Rank hard feasibility first, reference fit second according to the brief, and appearance through actual renders. Do not collapse these into one score that allows attractive shading to offset a blocked passage.

## 3. Make assembly interfaces explicit

Each reusable assembly needs a stable local frame and attachment interfaces. Examples: wall plane and outward normal; opening boundary and host depth; sill receiving edge and drip direction; pipe connection center and axis; road centerline, width frame, and elevation convention.

Represent contacts and permitted gaps explicitly. A facade panel may require a deliberate joint; a pipe may require an offset bracket; a frame must overlap its seal. Do not equate all visible separation with an error or allow arbitrary intersection because it is hidden in the main view.

For every accepted parameter change, identify which descendants must update. Widening a window affects the host opening, relevant panel clipping, head and sill spans, frame and glazing. It need not move the downpipe, shift the material anchor, or reseed all panels. Verify this distinction on the resulting scene and comparable images.

Provide a representation level appropriate to the task: near assemblies need real depth and contacts; distant repetition may use simpler geometry and baked detail. Change representation by a declared operation with retained identity and checked silhouette. Do not let an optimizer choose tiny dimensions or disappearing geometry merely to reduce image error.

## 4. Preserve surface history through edits

Attach manufactured structure to its assembly frame, local repairs to semantic regions, and environmental effects to explicitly chosen exposure coordinates. These are different dependencies. For example, enlarging a window should change the adjacent cladding boundary while leaving an unrelated old repair in place.

Record a compact ordered history when it matters visually: base/coating, local coating failure, deposit, replacement panel, then later runoff. An older stain may stop at a new panel; a later runoff path can cross it. The order determines which material channels are covered, exposed, or altered. See [materials.md](materials.md) for channel interpretation and causal masks.

Use an explicit event or layer ID, source region, receiving region, coordinate frame, seed, parameters, and affected channels. The operation should preserve these fields unless its scope includes changing that history. Migrating geometry may require remapping a local mask; a stable object name alone does not preserve the mask's location.

For runoff, record where water originates, where it travels, where a ledge sheds it, which surface receives it, and where it can accumulate. Choose a simple authored mask or a bounded surface-flow approximation according to visibility and evidence. Label that choice. A complete water/erosion simulation is not implemented by this package; geometry-aware procedural placement can still be useful when its assumptions are inspectable. The flow-weathering research in [S17](sources.md) motivates these causal relations.

## 5. Allocate uncertainty and detail

Record observed, constrained, and authored surfaces separately. A rear facade may repeat a structural bay rhythm while containing different service doors, equipment, and repairs. Symmetry is a hypothesis for the relevant system, not evidence that every unseen detail repeats.

An unobserved passage exit should follow the authored route and connect to the intended receiving road. Its exact real-world geometry remains unknown without additional evidence. Keep the route topology, authored exit, and photograph-derived envelope separately editable.

Choose the next render or measurement to distinguish important hypotheses. An oblique view can reveal missing recess depth; a section can reveal a blocked interior; a grazing light can expose inflated relief. Repeating the hero view may provide no new information.

Allocate detail by projected size, silhouette/contact influence, route exposure, and uncertainty. Estimate screen coverage before adding repeated tiny geometry, then verify in actual output. Give major masses, interfaces, material feature scale, and coherent aging priority over invisible fasteners. Treat this as an allocation decision, not a universal resolution formula.

## 6. Integrate specialist proposals

Use one canonical writer. Other agents can propose parameters, inspect references, construct isolated material/assembly candidates, or critique immutable captures. A proposal must include its input revision, explicit dependencies, output IDs, changed parameters/resources, and actual checks.

Integrate a geometry proposal before dependent material placement when host topology or mapping may change. Integrate materials against stable host interfaces and inspect their nested shared resources. The reviewer receives original references and the locked criteria; the integrator also checks declared preservation against the live candidate.

When adopting an external framework, first verify installed version, license, required Blender/runtime version, object ownership behavior, reproducibility, parameter access, and portability on one representative fragment. Do not convert a paper's benchmark into a performance claim for this skill. In particular, ProcFunc is a relevant research direction, not a tested bundled adapter or a required dependency here.
