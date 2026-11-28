# Declared mass ownership, center of mass and inertia

Use `scripts/vehicle_mass_properties.py` to aggregate supplied component masses and mass properties in one identified vehicle pose. Run it in host Python with the standard library. This is arithmetic over declared inputs, not mass inference from a photograph, automatic solver setup or crash validation.

## Contents

1. Establish one mass owner for each physical contribution
2. Supply the contract
3. Compute and inspect the result
4. Integrate with the game representation
5. Tests and sources

## 1. Establish one mass owner for each physical contribution

Separate an assembly's visual inventory from its mass inventory. If an engine entry represents the entire dressed engine, its included block, head, manifolds and accessories cannot also contribute their full mass in independent entries. If those parts are modeled as independent physics bodies, partition the engine total deliberately. Use the same rule for seats/rails, wheels/tires/brakes, body shell/structure, fuel/tank, battery enclosure/cells and other aggregates.

Give each represented physical contribution a stable `owned_mass_id`. The helper rejects repeated labels, including case-only changes. It cannot detect one physical mass described under two different names. Review the actual inventory and solver before treating the labels as disjoint ownership.

Keep the reference condition explicit: dry, curb, laden, fuel level, occupants, cargo, aftermarket parts and configuration. A published vehicle weight with an unspecified convention cannot establish the sum of a different assembly state. Use source values where available, bounded estimates where necessary, and expose the largest unresolved contributions. Do not turn a guessed number into a documented value through repetition.

Take a component's center from its represented mass distribution, a documented datum, or a declared approximation. A render object's origin or bounding-box center is not automatically its center of mass. For a game proxy, label the approximation and compare the final engine's actual mass display and handling. Preserve heavy powertrain and battery contributions even when the camera cannot see them.

## 2. Supply the contract

Use schema version `1.0` and the exact coordinate system `right_handed_x_forward_y_left_z_up_m`. Units are kilograms, meters and kilogram meter squared. Identify the vehicle frame and the pose represented by the operation. The script performs no Blender/Unreal axis or unit conversion.

Top-level fields are `schema_version`, `project_id`, `operation_id`, `frame_id`, `coordinate_system`, `components`; optional `total_mass_range_kg` supplies an inclusive `[minimum, maximum]` comparison. Identifiers begin with an ASCII letter and contain up to 128 letters, digits, dots, underscores or hyphens. Unknown fields are rejected.

Each component requires:

| Field | Meaning |
|---|---|
| `id` | Unique component identity |
| `owned_mass_ids` | Nonempty list of exclusive physical mass contributions |
| `mass_kg` | Supplied positive mass |
| `center_m` | Supplied mass center `[x,y,z]` in the identified vehicle frame |
| `provenance` | `kind`, `source`, `scope`; kind is measured, documented, derived, assumed or synthetic |
| `principal_inertia_kg_m2` | Optional three principal moments **about this component's mass center** |
| `principal_frame_xyzw` | Required with principal moments: unit quaternion rotating the component's principal axes into the vehicle frame, ordered `[x,y,z,w]` |

Do not use moments about a remote origin, area moments in length-to-the-fourth units, or inertia expressed in centimeters squared without conversion. Blender's quaternion constructor commonly uses a different component order; transcribe named fields deliberately. The supplied principal moments must be nonnegative and satisfy the physical triangle inequalities. These checks detect unsupported inputs, not the correctness of the physical model.

The helper accepts 1–4096 components, at most 20000 declared mass owners, input up to 4 MiB, mass up to `1e6 kg` per component, center components within `±1e6 m`, and principal moments through `1e12 kg m²`. Those are numerical support limits, not credible vehicle defaults. A supplied quaternion within its small normalization tolerance is normalized for computation.

See [mass-properties.example.json](../assets/mass-properties.example.json) for two synthetic cubes with analytically known properties. These are calibration objects, not recommended engine or car masses.

## 3. Compute and inspect the result

```bash
python /absolute/skill/scripts/vehicle_mass_properties.py \
  --input /absolute/project/mass-contract.json \
  --output /absolute/project/qa/mass-review-001.json
```

Use a fresh output file. Existing files and symlinks are refused. The CLI binds the report to the exact input-byte SHA256. Duplicate JSON keys, invalid numbers, unknown fields and repeated owner IDs are rejected. Exit 0 means computation and report writing completed; inspect `check.status` and the separate total-mass-range check. A valid computation outside a supplied mass range reports failure without pretending the computation itself did not run. Exit 2 means input or output handling was blocked.

The center is the mass-weighted average of supplied component centers. When every component supplies inertia, the tool rotates each principal tensor into the common frame and adds its parallel-axis contribution about the aggregate center:

`I_total = sum(R_i diag(I_i) R_i^T + m_i ((d_i dot d_i) Identity - d_i d_i^T))`.

Here `d_i` is the component center relative to the aggregate center. The tensor convention includes negative products in the off-diagonal parallel-axis terms. The calculation follows standard rigid-body inertia and the parallel-axis theorem; see the [MIT rigid-body dynamics notes](https://ocw.mit.edu/courses/8-09-classical-mechanics-iii-fall-2014/6fe39e8d5ce4ce746ca256dfea665eda_MIT8_09F14_Chapter_2.pdf).

If any component omits intrinsic inertia, the aggregate tensor is `null`, `inertia_status` is `incomplete`, and the missing component IDs are listed. The tool still reports total mass and center. It never silently substitutes zero intrinsic inertia for an unknown engine or chassis. Explicit zero moments can represent supplied ideal point masses; that is a declared approximation, not a volumetric component estimate.

`check.status` covers supplied arithmetic and declared-owner uniqueness. `stage.readiness` always remains `unverified`. Inspect provenance counts, missing inertia, the chosen frame and source conditions as well as the numbers.

## 4. Integrate with the game representation

Treat this tensor as an aggregate of the supplied configuration. Articulated wheel assemblies, moving suspension, deforming structures and detached pieces have their own evolving states. Do not set the intact aggregate tensor on every part, then also include those parts' full masses in the solver.

For a node/beam model, account for node masses and represented rigid contributions exactly once. For rigid bodies, compare the runtime body's mass and tensor conventions with the supplied component records. For tetrahedral or other volume solvers, establish how density, rest volumes and attached bodies produce the reported total. This helper imports none of those formats and configures none of those systems.

After importing, inspect the actual engine mass, center and inertia display, rest pose, suspension response and prescribed damage states. Changes to component masses, centers, dimensions, node distribution, collision-driven auto-mass, attachments or solver settings invalidate relevant evidence. Keep artistic handling adjustments separate from source-derived mass properties. See [soft-body-game.md](soft-body-game.md).

## 5. Tests and sources

Run `python tests/test_vehicle_mass_properties.py`. The suite covers analytic uniform cubes, unequal point masses, rotated anisotropic moments, off-diagonal parallel-axis terms, translation and order invariance, missing inertia, repeated ownership, invalid inputs, source hashes and output preservation. These tests do not establish actual vehicle properties.

The linked MIT notes support the mathematical aggregation. Epic's [Vehicle Center of Mass guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/vehicle-center-of-mass-in-unreal-engine) describes engine mass-property inspection and configuration. Consult the installed engine's conventions before transferring a tensor. The ownership and source-review procedures here are production recommendations, not an implemented physical-design validator.
