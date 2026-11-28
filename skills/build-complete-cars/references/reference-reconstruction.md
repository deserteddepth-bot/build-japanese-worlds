# Vehicle identity, reference reconstruction, and camera evidence

Use this guide before committing to a vehicle's proportions or treating a photograph as a blueprint. The procedures are proposed production methods for this skill. Source links establish particular projection or software facts; they do not demonstrate that an agent has reconstructed a car correctly.

## Contents

1. Identify the vehicle and the intended claim
2. Build an evidence inventory
3. Establish a dimensional skeleton
4. Calibrate the comparison, not the desired answer
5. Fit proportions in a controlled order
6. Evaluate useful measurements
7. Handle missing information
8. Gate the reference solution

## 1. Identify the vehicle and the intended claim

Record make, model, generation, model year or facelift, body style, market, steering side, trim, powertrain, transmission, driven wheels, wheel/tire package, suspension state, and known modifications. Each field can be confirmed, provisional, or unresolved. Do not merge the bumper from a facelift, the track of an aftermarket wheel setup, and the cabin from another market into an exact reconstruction without declaring the combination.

Choose a task mode: evidence-led replica, coherent fictional vehicle, or explicitly specified modification. A replica claims only what its sources support. A fictional completion can resolve unavailable internals using a compatible mechanical architecture, but those decisions remain authored. A modification keeps the accepted source vehicle as its baseline and records changed dependencies.

Define how the vehicle will be used: parked exterior, close cinematic, open hood and doors, playable cabin, wheel/steering animation, suspension articulation, or a particular engine import. An exterior-only baseline can postpone hidden hardware; a whole-car request needs a completeness decision for every major system. Detail is allocated by actual views and interactions rather than by a generic polygon total.

## 2. Build an evidence inventory

For every source retain its location, original file/hash, provenance, vehicle identity, view, known date, useful regions, and limitations. Keep the untouched image beside every rectified, cropped, resized, or annotated derivative. Record those transforms and derived hashes. Prefer primary model-specific dimensions and technical images where available; treat third-party drawings as unverified until cross-checked. A service illustration may explain assembly without being metrically to scale.

Organize references by the question they can answer: overall proportions, glass and pillar layout, body sections, panel boundaries, lamps, wheel/tire fit, engine arrangement, underbody route, cockpit, door reveals, and material behavior. A collection of similar front three-quarter photographs may still provide little evidence about roof curvature or the rear suspension.

Do not assume a subject is stock, level, or unloaded because the source is a photograph. Check steering angle, tire pressure appearance, load, camera roll, road slope, ride-height changes, body kits, perspective correction, image stretching, retouching, and generated content. An image with uncertain geometry can remain a useful mood or material reference while being excluded from dimensional fitting.

Separate stable geometric landmarks from appearance-dependent marks. Wheel hubs, lamp corners, panel intersections, glazing boundaries and fixed trim junctions may be useful when visible. A moving reflection, shadow edge, flare, tire contact deformation, or specular highlight is not automatically a fixed 3D landmark. Keep uncertainty and occlusion labels with annotations.

## 3. Establish a dimensional skeleton

Use the project's explicit coordinate frame and units. Define the vehicle center plane, ground plane at the chosen load state, front and rear axle center references, and wheel centers. Record the meaning of every dimension before using it.

| Anchor | Resolve before comparison |
|---|---|
| Wheelbase | Which axle centers and which exact model/variant the source describes |
| Front and rear track | Front/rear distinction; wheel-center basis; stock or modified wheel/offset state |
| Overall width | Body-only, mirrors extended, or mirrors folded; do not use these interchangeably |
| Overall length | Bumper/attachment inclusion and exact body variant |
| Overall height | Ground/load state, roof attachments, and measurement convention |
| Wheel and tire | Front/rear fitment, nominal size, physical measured size when available, and rolling/static state |

For a tire notation such as `225/45 R17`, Michelin identifies section width in millimeters, aspect ratio as sidewall height relative to section width, and rim diameter in inches. [R4] The nominal undeformed outside-diameter estimate is therefore `25.4 × rim_inches + 2 × width_mm × aspect_percent / 100`; this example gives 634.3 mm. It is a derived starting estimate, not a measured loaded radius or a universal tire mesh. Rim designation refers to the tire mounting diameter, not the outer decorative lip. Do not equate tire section width with flat tread width. Use a product's measured dimensions and the intended rim/load state when available.

Build adjustable proxies for axle centers, tire envelopes, cabin envelope, engine or battery allocation, and primary exterior dimensions. Check these together before sculpting the final shell. Do not deform a confirmed wheelbase to make an uncalibrated image look better. When anchors conflict, resolve source identity, convention, or measurement uncertainty before averaging them.

## 4. Calibrate the comparison, not the desired answer

A perspective image does not uniquely determine a complete 3D vehicle. In the pinhole model, points along one viewing ray share an image location; OpenCV documents this projection and scale ambiguity. [R1] Single-view measurement techniques obtain additional structure from supplied geometric constraints, rather than recovering every hidden surface from appearance alone. [R2] These are properties of the evidence, not a demonstrated diagnosis of Codex's internal reasoning.

Record image dimensions, pixel origin, crop, resize, orientation, lens model, focal/sensor information when known, distortion treatment, and any perspective correction. A crop changes the principal-point location relative to the new image. For a crop origin `(x0,y0)` followed by scaling `(sx,sy)`, consistent pixel coordinates are `(sx(u-x0), sy(v-y0))`; apply the same transform to annotations and camera intrinsics. Do not repeatedly rescale source images by eye to force agreement.

OpenCV separates intrinsic parameters, camera pose, and lens distortion. Blender's camera has perspective/orthographic types, sensor and focal controls, aspect-dependent framing, and lens shift. [R1, R3] Match the actual interpretation. A distant telephoto photograph is not automatically orthographic, and a focal-length value without its sensor/crop context is incomplete. Distortion correction needs justified parameters; an arbitrary distortion fit can conceal a wrong body shape.

For an unknown camera, develop a small set of plausible camera-and-shape hypotheses. Use well-distributed visible anchors and known physical dimensions; avoid fitting only nearly collinear landmarks on one side. A pose solution for supplied geometry does not establish that the supplied geometry is true. Keep substantial focal/depth ambiguity explicit instead of presenting a single optimizer result as ground truth.

Lock the selected comparison camera, distortion treatment, crop, resolution, and landmark set before detailed revisions. If a later finding requires camera recalibration, create a new baseline and explain why. Never improve a reported fit by silently changing the reference interpretation or dropping difficult landmarks.

## 5. Fit proportions in a controlled order

Work from large constraints toward local ones: wheelbase and track; tire envelopes and ride height; overhangs and body width; cabin location and roof envelope; windshield/rear-glass rake; shoulders and wheel-arch placement; then lamp openings, trim, and panel boundaries. Preserve accepted independent anchors during each adjustment.

Keep overall silhouette and body cross-sections editable. Examine front, side and rear proportions in explicit orthographic review views while using perspective cameras for photographic comparison. Orthographic reviews expose internal consistency; they do not convert a perspective source into an orthographic measurement.

Use independent reference views or withheld landmarks to expose overfitting. At least one comparison should challenge the direction of depth that the fitted image leaves weakly constrained. A newly invented rear view is a coherence check, not evidence of the real rear design. When no independent source exists, label the unseen result as provisional even if the model looks convincing.

Before proceeding, inspect axle centering, left/right stance, tire contact, wheel-arch clearance, roof crown, glass opening shape, bumper mass, front/rear overhang, and cabin placement together. A locally accurate grille cannot compensate for the wrong wheelbase or greenhouse.

## 6. Evaluate useful measurements

Choose tolerances from source uncertainty, deliverable resolution, visible importance, and allowed reconstruction scope before measuring. There is no universal number of pixels or silhouette score that establishes vehicle fidelity.

For supplied corresponding landmarks, record per-point residuals in original or explicitly transformed image coordinates; retain the maximum and a high-percentile statistic as well as the mean. State whether normalization uses image width, height, diagonal, or a known reference region. Separate uncertain annotations, occluded points, and independently held-out observations.

Compare silhouettes only with explicit, inspected masks. Report false-positive and false-negative regions and inspect them directly. A high whole-car overlap can conceal a distinctive error in a roof corner, lamp or wheel arch. Use region-specific overlays and contour distances when those regions control recognition. A mask score says nothing about engine placement, surface curvature, or interior construction.

Compare relevant 3D dimensions in the declared frame, not arbitrary object-axis bounds after rotation. Record whether a bound includes mirrors, tires, spoilers, sensors, or export helpers. Keep source and evaluated geometry observations separate when modifiers change the result. Never call a numerical report a visual review unless the actual images were inspected.

Use simple discriminating diagnostics when the cause is unclear. If the silhouette fits but window depth looks wrong, inspect an oblique clay view. If near and far wheels cannot both match, revisit pose, lens, steering and track before nonuniformly scaling wheel meshes. If panel highlights differ while boundaries align, move to surface-quality diagnosis rather than shifting the camera.

## 7. Handle missing information

For each consequential unknown, list the decision it affects, existing evidence, compatible alternatives, chosen temporary assumption, uncertainty, and what would change if a better source appears. Prefer the next reference that resolves a real branch: an engine-bay view for engine orientation; a rear three-quarter for haunch depth; an underbody diagram for drivetrain routing; an open-door view for sill and cabin construction.

Continue with an editable compatible completion when the exact internal arrangement is unavailable and the task permits invention. Preserve physical interfaces and the requested interaction. Do not describe a plausible completion as a recovered OEM design. If exact replication of an unseen assembly is required, mark that claim blocked until evidence exists while completing the supported work.

## 8. Gate the reference solution

Accept the reference stage only for its observed scope. Retain the identity record, source inventory, dimensional anchors, uncertainty ledger, comparison cameras, annotations, overlays, and actual review findings. Require no unresolved contradiction in the anchors being treated as fixed. Require both reference comparisons and reveal views; mark missing coverage explicitly.

A camera-helper pass means its declared fitting problem was solved within declared bounds. A dimensions pass means supplied measurements agree under their declared convention. Neither establishes exact hidden geometry, finished surface quality, real mechanical functionality, or production readiness. Those require their own gates.

For the bundled conditional pose fitter, read [camera-fitting.md](camera-fitting.md) before using `scripts/camera_fit.py`. Its supplied geometry, intrinsics, correspondences and seed are prerequisites, not information recovered automatically from one photograph. Use [blender-audit.md](blender-audit.md) for current-pose anchor and mesh observations; that helper does not fit a photograph.

## Primary sources

Checked 2026-11-28. Select documentation matching the installed software before using an API.

- **R1:** [OpenCV camera calibration and 3D reconstruction](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html). Pinhole projection, intrinsic/extrinsic parameters, distortion, coordinate conventions and scale ambiguity.
- **R2:** Criminisi, Reid and Zisserman, [Single View Metrology](https://www.microsoft.com/en-us/research/publication/single-view-metrology/), IJCV 40, 2000. Measurements under explicit single-view geometric assumptions and uncertainty.
- **R3:** [Blender cameras](https://docs.blender.org/manual/en/latest/render/cameras.html). Camera type, focal length, sensor framing and shift.
- **R4:** [Michelin tire markings](https://www.michelinman.com/auto/auto-tips-and-advice/tires-101/tire-markings-explained). Tire notation and nominal dimensions; the diameter example above is an arithmetic derivation.
