#!/usr/bin/env python3
"""Fit a bounded camera candidate to supplied 3D/2D landmarks. Never edit a scene.

Requires Python 3.10+, NumPy and SciPy. Read references/reference-fitting.md for
the schema, conventions, local-solver limitations, and acceptance semantics.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import uuid

VERSION = "1.0"
MAX_INPUT_BYTES = 5 * 1024 * 1024
MIN_FIT = 8
MIN_HOLDOUT = 3
PLANAR_RATIO = 0.01
IMAGE_SPAN = 0.10
IMAGE_RANK_RATIO = 0.05
SCOPE_KEYS = ("scene_revision", "contract_version", "dependency_digest")
UNIT_METERS = {"m": 1.0, "cm": 0.01, "mm": 0.001}


class InputError(ValueError):
    pass


class FitError(RuntimeError):
    pass


def obj(value, label, required, optional=()):
    if not isinstance(value, dict):
        raise InputError(f"{label} must be an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise InputError(f"{label}: missing keys {sorted(missing)}; unknown keys {sorted(extra)}")
    return value


def text_value(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise InputError(f"{label} must be a nonempty string of at most 4096 characters")
    return value


def number(value, label, low=None, high=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{label} must be a number")
    value = float(value)
    if not math.isfinite(value) or (low is not None and value < low) or (high is not None and value > high):
        raise InputError(f"{label} must be finite and in [{low}, {high}]")
    return value


def integer(value, label, low, high):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise InputError(f"{label} must be an integer in [{low}, {high}]")
    return value


def vector(value, label, length, low=None, high=None):
    if not isinstance(value, list) or len(value) != length:
        raise InputError(f"{label} must contain {length} numbers")
    return np.array([number(v, label, low, high) for v in value], dtype=float)


def image_size(value, label):
    if not isinstance(value, list) or len(value) != 2:
        raise InputError(f"{label} must be [width, height]")
    return np.array([integer(v, label, 2, 100000) for v in value], dtype=int)


def load_json(path):
    def reject_constant(value):
        raise InputError(f"Non-finite JSON constant: {value}")

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise InputError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    raw = path.read_bytes()
    if len(raw) > MAX_INPUT_BYTES:
        raise InputError(f"Input exceeds {MAX_INPUT_BYTES} bytes")
    data = json.loads(raw.decode("utf-8"), parse_constant=reject_constant,
                      object_pairs_hook=unique_keys)
    return data, hashlib.sha256(raw).hexdigest()


def spread(points, dimensions):
    centered = points - points.mean(axis=0)
    singular = np.linalg.svd(centered, compute_uv=False)
    first = float(singular[0])
    ratios = singular / first if first > 0 else np.zeros(dimensions)
    return {"singular_values": singular.tolist(), "ratios_to_largest": ratios.tolist()}


def distribution(world, pixels, size):
    space = spread(world, 3)
    screen = spread(pixels / size, 2)
    span = np.ptp(pixels, axis=0) / size
    reasons = []
    if space["ratios_to_largest"][2] < PLANAR_RATIO:
        reasons.append("coplanar_or_nearly_coplanar_3d_points")
    if min(span) < IMAGE_SPAN:
        reasons.append("insufficient_image_span")
    if screen["ratios_to_largest"][1] < IMAGE_RANK_RATIO:
        reasons.append("collinear_or_narrow_image_distribution")
    return {"world_svd": space, "normalized_image_svd": screen,
            "image_span_fraction": span.tolist(), "issues": reasons}


def validate(data):
    obj(data, "input", ("schema_version", "scope", "world", "image", "intrinsics",
                        "landmarks", "pose_seed", "bounds", "solver"), ("tolerance",))
    if data["schema_version"] != VERSION:
        raise InputError(f"schema_version must be {VERSION}")
    scope = obj(data["scope"], "scope", SCOPE_KEYS)
    for key in SCOPE_KEYS:
        text_value(scope[key], f"scope.{key}")
    world = obj(data["world"], "world", ("frame_id", "units", "axes", "provenance"))
    text_value(world["frame_id"], "world.frame_id")
    text_value(world["provenance"], "world.provenance")
    if world["units"] not in UNIT_METERS:
        raise InputError("world.units must be m, cm, or mm")
    if world["axes"] != "blender_right_handed_z_up":
        raise InputError("world.axes must be blender_right_handed_z_up; transform other frames explicitly")
    im = obj(data["image"], "image", ("frame_id", "size_px", "source_frame_id",
             "source_size_px", "crop_xywh_px", "mapping", "pixel_convention"))
    for key in ("frame_id", "source_frame_id"):
        text_value(im[key], f"image.{key}")
    size = image_size(im["size_px"], "image.size_px")
    source_size = image_size(im["source_size_px"], "image.source_size_px")
    if im["pixel_convention"] != "opencv_integer_centers":
        raise InputError("image.pixel_convention must be opencv_integer_centers")
    if im["mapping"] != "crop_then_resize_half_pixel":
        raise InputError("image.mapping must be crop_then_resize_half_pixel")
    crop = im["crop_xywh_px"]
    if not isinstance(crop, list) or len(crop) != 4:
        raise InputError("image.crop_xywh_px must be [left, top, width, height]")
    crop = np.array([integer(v, "image.crop_xywh_px", 0, 100000) for v in crop])
    if min(crop[2:]) < 2 or np.any(crop[:2] + crop[2:] > source_size):
        raise InputError("Crop must be a nonempty integer rectangle inside source_size_px")
    if im["frame_id"] == im["source_frame_id"] and (
            np.any(crop != [0, 0, *source_size]) or np.any(size != source_size)):
        raise InputError("A changed crop/resolution requires a distinct image.frame_id")
    intr = obj(data["intrinsics"], "intrinsics", ("frame_id", "image_size_px", "fx_px",
                 "fy_px", "cx_px", "cy_px", "distortion_model", "provenance"))
    if intr["frame_id"] != im["source_frame_id"] or np.any(
            image_size(intr["image_size_px"], "intrinsics.image_size_px") != source_size):
        raise InputError("Intrinsics must identify the source frame and its exact dimensions")
    if intr["distortion_model"] != "none":
        raise InputError("Only distortion_model=none is supported; supply a rectified pinhole image and its K")
    text_value(intr["provenance"], "intrinsics.provenance")
    fx = number(intr["fx_px"], "intrinsics.fx_px", 1e-6, 1e9)
    fy = number(intr["fy_px"], "intrinsics.fy_px", 1e-6, 1e9)
    cx = number(intr["cx_px"], "intrinsics.cx_px", -1e9, 1e9)
    cy = number(intr["cy_px"], "intrinsics.cy_px", -1e9, 1e9)
    resize = size / crop[2:]
    focal = np.array([fx, fy]) * resize
    principal = (np.array([cx, cy]) - crop[:2] + 0.5) * resize - 0.5
    K = np.array([[focal[0], 0, principal[0]], [0, focal[1], principal[1]], [0, 0, 1]])

    points = data["landmarks"]
    if not isinstance(points, list) or not MIN_FIT + MIN_HOLDOUT <= len(points) <= 1000:
        raise InputError(f"landmarks must contain {MIN_FIT + MIN_HOLDOUT} to 1000 entries")
    ids, xyz, uv, fit = [], [], [], []
    for p in points:
        obj(p, "landmark", ("id", "world", "image_px", "role"))
        ident = text_value(p["id"], "landmark.id")
        if ident in ids:
            raise InputError(f"Duplicate landmark ID: {ident}")
        if p["role"] not in {"fit", "holdout"}:
            raise InputError(f"{ident}: role must be fit or holdout")
        xy = vector(p["image_px"], f"{ident}.image_px", 2)
        if np.any(xy < -0.5) or np.any(xy > size - 0.5):
            raise InputError(f"{ident}: image point is outside the declared target frame")
        ids.append(ident)
        xyz.append(vector(p["world"], f"{ident}.world", 3, -1e12, 1e12))
        uv.append(xy)
        fit.append(p["role"] == "fit")
    xyz, uv, fit = np.array(xyz), np.array(uv), np.array(fit)
    if fit.sum() < MIN_FIT or (~fit).sum() < MIN_HOLDOUT:
        raise InputError(f"Require at least {MIN_FIT} fit and {MIN_HOLDOUT} held-out landmarks")
    scale = float(np.linalg.norm(np.ptp(xyz[fit], axis=0)))
    if not math.isfinite(scale) or scale <= 1e-12:
        raise InputError("Landmarks have zero or numerically unusable extent")
    local_world = (xyz - xyz[0]) / scale
    for values, separation, label in ((local_world, 1e-8, "3D"), (uv, 1e-6, "2D")):
        distance, _ = cKDTree(values).query(values, k=2)
        if np.min(distance[:, 1]) <= separation:
            raise InputError(f"Repeated or nearly repeated {label} landmarks; holdouts must be distinct")
    coverage = distribution(local_world[fit], uv[fit], size)
    if coverage["issues"]:
        raise InputError("Unsupported fit landmark geometry: " + ", ".join(coverage["issues"]))
    holdout_span = np.ptp(uv[~fit], axis=0) / size
    if min(holdout_span) < 0.05:
        raise InputError("Held-out landmarks must span at least 5% of both image dimensions")
    pose = obj(data["pose_seed"], "pose_seed", ("camera_center_world", "world_to_cv_rotation_matrix"))
    center = vector(pose["camera_center_world"], "pose_seed.camera_center_world", 3, -1e12, 1e12)
    rm = pose["world_to_cv_rotation_matrix"]
    if not isinstance(rm, list) or len(rm) != 3:
        raise InputError("pose_seed.world_to_cv_rotation_matrix must be a 3 by 3 matrix")
    R0 = np.array([vector(row, "pose_seed.rotation_row", 3) for row in rm])
    if not np.allclose(R0 @ R0.T, np.eye(3), atol=1e-7, rtol=0) or abs(np.linalg.det(R0) - 1) > 1e-7:
        raise InputError("Seed rotation must be a proper orthonormal rotation (determinant +1)")
    bounds = obj(data["bounds"], "bounds", ("camera_center_world", "rotation_delta_degrees"))
    cb = obj(bounds["camera_center_world"], "bounds.camera_center_world", ("lower", "upper"))
    lo = vector(cb["lower"], "bounds.center.lower", 3, -1e12, 1e12)
    hi = vector(cb["upper"], "bounds.center.upper", 3, -1e12, 1e12)
    if np.any(lo >= hi) or np.any(center <= lo) or np.any(center >= hi):
        raise InputError("Center bounds must strictly enclose the supplied seed on every axis")
    if np.any((hi - lo) / scale > 1000) or np.any((hi - lo) / scale < 1e-9):
        raise InputError("Center bound widths must be between 1e-9 and 1000 times landmark extent")
    angle = vector(bounds["rotation_delta_degrees"], "bounds.rotation_delta_degrees", 3, 1e-5, 45)
    solver = obj(data["solver"], "solver", ("robust_scale_px", "outlier_threshold_px", "min_depth_world"),
                 ("starts", "seed", "max_nfev"))
    fs = number(solver["robust_scale_px"], "solver.robust_scale_px", 1e-3, 1e4)
    ot = number(solver["outlier_threshold_px"], "solver.outlier_threshold_px", fs, 1e5)
    depth = number(solver["min_depth_world"], "solver.min_depth_world", scale * 1e-8, scale * 1000)
    starts = integer(solver.get("starts", 9), "solver.starts", 2, 25)
    seed = integer(solver.get("seed", 0), "solver.seed", 0, 2**32 - 1)
    max_nfev = integer(solver.get("max_nfev", 600), "solver.max_nfev", 20, 5000)
    tolerance = data.get("tolerance")
    if tolerance is not None:
        obj(tolerance, "tolerance", ("fit_inlier_rmse_px", "holdout_rmse_px", "holdout_max_px", "max_fit_outlier_fraction"))
        tolerance = {k: number(v, f"tolerance.{k}", 0, 0.49 if k == "max_fit_outlier_fraction" else 1e5)
                     for k, v in tolerance.items()}
    xyz_scaled = (xyz - center) / scale
    if np.any((xyz_scaled[fit] @ R0.T)[:, 2] <= depth / scale):
        raise InputError("Supplied pose seed must place every fit landmark beyond min_depth_world")
    return {"data": data, "ids": ids, "xyz": xyz, "uv": uv, "fit": fit, "size": size,
            "xyz_scaled": xyz_scaled, "scale": scale, "R0": R0, "center": center,
            "K": K, "focal": focal, "principal": principal, "depth_floor": depth / scale,
            "lower": np.r_[-np.deg2rad(angle), (lo - center) / scale],
            "upper": np.r_[np.deg2rad(angle), (hi - center) / scale],
            "robust_scale": fs, "outlier_threshold": ot, "starts": starts, "seed": seed,
            "max_nfev": max_nfev, "tolerance": tolerance, "input_distribution": coverage,
            "holdout_span_fraction": holdout_span.tolist()}


def pose_projection(parameters, state, mask=None):
    R = Rotation.from_rotvec(parameters[:3]).as_matrix() @ state["R0"]
    xyz = state["xyz_scaled"] if mask is None else state["xyz_scaled"][mask]
    camera = (xyz - parameters[3:]) @ R.T
    # A smooth local fit is expected in front of the camera. This finite floor
    # and a separate unrobustified depth penalty keep trial steps evaluable.
    z = camera[:, 2]
    denominator = np.maximum(z, state["depth_floor"] * 0.1)
    pixels = camera[:, :2] / denominator[:, None] * state["focal"] + state["principal"]
    return pixels, z, R


def robust_loss_with_linear_depth(count):
    def loss(z):
        rho = np.empty((3, len(z)))
        root = np.sqrt(1 + z[:count])
        rho[0, :count] = 2 * (root - 1)
        rho[1, :count] = 1 / root
        rho[2, :count] = -0.5 / root**3
        rho[0, count:] = z[count:]
        rho[1, count:] = 1
        rho[2, count:] = 0
        return rho
    return loss


def statistics(errors, physical=None):
    invalid = int(np.sum(~physical)) if physical is not None else 0
    if invalid:
        return {"count": len(errors), "invalid_projection_count": invalid,
                "rmse_px": None, "median_px": None, "maximum_px": None}
    if len(errors) == 0:
        return {"count": 0, "rmse_px": None, "median_px": None, "maximum_px": None}
    return {"count": len(errors), "rmse_px": float(np.sqrt(np.mean(errors**2))),
            "median_px": float(np.median(errors)), "maximum_px": float(np.max(errors))}


def local_condition(parameters, state, mask):
    # Differentiate raw inlier image residuals; robustified optimizer Jacobians
    # are not covariance matrices. Normalize columns to expose local coupling.
    J = np.empty((int(mask.sum()) * 2, 6))
    step = 1e-6
    for i in range(6):
        shift = np.zeros(6)
        shift[i] = step
        positive = pose_projection(parameters + shift, state, mask)[0]
        negative = pose_projection(parameters - shift, state, mask)[0]
        J[:, i] = ((positive - negative) / (2 * step)).ravel()
    column_norms = np.linalg.norm(J, axis=0)
    J /= np.maximum(column_norms, 1e-30)
    sv = np.linalg.svd(J, compute_uv=False)
    rank = int(np.sum(sv > sv[0] * 1e-8)) if len(sv) and sv[0] else 0
    condition = float(sv[0] / sv[-1]) if sv[-1] > 0 else None
    return {"column_normalized_singular_values": sv.tolist(), "rank_at_relative_1e_8": rank,
            "condition_number": condition, "is_confidence_estimate": False}


def blender_candidate(R, center, state):
    matrix = np.eye(4)
    matrix[:3, :3] = R.T @ np.diag([1, -1, -1])
    matrix[:3, 3] = center
    width, height = state["size"]
    fx, fy = state["focal"]
    cx, cy = state["principal"]
    ratio = float(fx / fy)
    # Keep Blender pixel-aspect values >= 1. Their ratio y/x must equal fx/fy.
    aspect_x, aspect_y = (1.0, ratio) if ratio >= 1 else (1 / ratio, 1.0)
    settings = {"type": "PERSP", "sensor_fit": "HORIZONTAL", "sensor_width_mm": 36.0,
                "lens_mm": float(fx * 36 / width),
                "shift_x": float((width / 2 - (cx + 0.5)) / width),
                "shift_y": float(((cy + 0.5) - height / 2) * ratio / width),
                "resolution_x": int(width), "resolution_y": int(height),
                "resolution_percentage": 100, "pixel_aspect_x": aspect_x, "pixel_aspect_y": aspect_y,
                "use_border": False, "use_crop_to_border": False}
    supported = settings["lens_mm"] >= 1 and max(aspect_x, aspect_y) <= 200
    return {"matrix_world": matrix.tolist(), "world_frame_id": state["data"]["world"]["frame_id"],
            "world_units": state["data"]["world"]["units"], "settings": settings if supported else None,
            "settings_status": "candidate" if supported else "unsupported_blender_lens_or_pixel_aspect_range",
            "image_conversion": "u = W * ndc.x - 0.5; v = H * (1 - ndc.y) - 0.5",
            "scene_modified": False}


def fit_camera(state, report):
    mask = state["fit"]
    expected = state["uv"][mask]
    count = int(mask.sum()) * 2
    depth_weight = max(state["focal"]) / state["depth_floor"]

    def residual(parameters):
        predicted, depth, _ = pose_projection(parameters, state, mask)
        depth_penalty = np.maximum(0, state["depth_floor"] - depth) * depth_weight
        return np.r_[(predicted - expected).ravel(), depth_penalty]

    rng = np.random.default_rng(state["seed"])
    seeds = [np.zeros(6)]
    # Interior samples plus the supplied seed; no point in the held-out split
    # affects seeds, objective, outlier threshold, or candidate ranking.
    for _ in range(state["starts"] - 1):
        seeds.append(state["lower"] + rng.uniform(0.1, 0.9, 6) * (state["upper"] - state["lower"]))
    attempts, solutions = [], []
    for index, seed in enumerate(seeds):
        if np.any(pose_projection(seed, state, mask)[1] <= state["depth_floor"]):
            attempts.append({"start": index, "status": "skipped_noncheiral_seed"})
            continue
        result = least_squares(residual, seed, bounds=(state["lower"], state["upper"]),
            method="trf", jac="3-point", loss=robust_loss_with_linear_depth(count),
            f_scale=state["robust_scale"], x_scale="jac", max_nfev=state["max_nfev"],
            ftol=1e-10, xtol=1e-10, gtol=1e-10)
        finite = bool(np.all(np.isfinite(result.x)) and math.isfinite(result.cost))
        cheiral = finite and bool(np.all(pose_projection(result.x, state, mask)[1] > state["depth_floor"]))
        attempts.append({"start": index, "status": "converged" if result.success else "not_converged",
                         "solver_status": int(result.status), "message": str(result.message),
                         "nfev": int(result.nfev), "robust_cost": float(result.cost) if finite else None,
                         "fit_cheirality": cheiral})
        if result.success and cheiral:
            solutions.append((index, result))
    report["diagnostics"]["starts"] = attempts
    if not solutions:
        raise FitError("No converged candidate with positive fit-landmark depth; inspect the seed, bounds and correspondences")
    solutions.sort(key=lambda item: item[1].cost)
    chosen_index, best = solutions[0]
    parameters = best.x
    predicted, depths, R = pose_projection(parameters, state)
    physical = depths > state["depth_floor"]
    center = state["center"] + parameters[3:] * state["scale"]
    differences = predicted - state["uv"]
    errors = np.linalg.norm(differences, axis=1)
    outliers = errors > state["outlier_threshold"]
    inliers = mask & ~outliers
    fit_outlier_fraction = float(np.sum(outliers & mask) / np.sum(mask))
    active = np.minimum(parameters - state["lower"], state["upper"] - parameters) / (state["upper"] - state["lower"]) <= 1e-5
    alternatives = []
    for index, solution in solutions[1:]:
        other_R = pose_projection(solution.x, state, mask)[2]
        angle = float(np.rad2deg(Rotation.from_matrix(other_R @ R.T).magnitude()))
        separation = float(np.linalg.norm(solution.x[3:] - parameters[3:]))
        if solution.cost <= best.cost * 1.01 + 1e-6 and (angle > 0.1 or separation > 0.001):
            alternatives.append({"start": index, "rotation_difference_degrees": angle,
                                 "center_difference_world": separation * state["scale"],
                                 "robust_cost": float(solution.cost)})
    invalid, review = [], []
    if not np.all(physical):
        invalid.append("one_or_more_fit_or_heldout_points_fail_cheirality")
    inlier_distribution = None
    condition = None
    if inliers.sum() < MIN_FIT:
        invalid.append("fewer_than_eight_fit_inliers")
    else:
        inlier_distribution = distribution(state["xyz_scaled"][inliers], state["uv"][inliers], state["size"])
        if inlier_distribution["issues"]:
            invalid.append("fit_inlier_geometry_is_unsupported")
        condition = local_condition(parameters, state, inliers)
        if condition["rank_at_relative_1e_8"] < 6:
            review.append("locally_rank_deficient_or_ill_conditioned")
    if np.any(active):
        review.append("solution_reaches_search_bound")
    if alternatives:
        review.append("distinct_near_equal_cost_local_candidates")
    if len(solutions) < 2:
        review.append("fewer_than_two_converged_starts")
    metrics = {"fit_all": statistics(errors[mask]), "fit_inliers": statistics(errors[inliers]),
               "holdout_all": statistics(errors[~mask], physical[~mask]), "fit_outlier_fraction": fit_outlier_fraction,
               "outlier_threshold_px": state["outlier_threshold"],
               "fit_outlier_ids": [state["ids"][i] for i in np.flatnonzero(outliers & mask)],
               "holdout_above_outlier_threshold_ids": [state["ids"][i] for i in np.flatnonzero(outliers & ~mask & physical)],
               "invalid_projection_ids": [state["ids"][i] for i in np.flatnonzero(~physical)]}
    rows = []
    for i, ident in enumerate(state["ids"]):
        rows.append({"id": ident, "role": "fit" if mask[i] else "holdout",
                     "observed_px": state["uv"][i].tolist(),
                     "projected_px": predicted[i].tolist() if physical[i] else None,
                     "residual_px": differences[i].tolist() if physical[i] else None,
                     "error_px": float(errors[i]) if physical[i] else None,
                     "depth_world": float(depths[i] * state["scale"]),
                     "projection_is_physical": bool(physical[i]),
                     "above_outlier_threshold": bool(outliers[i]) if physical[i] else None,
                     "soft_l1_axis_weights": (1 / np.sqrt(1 + (differences[i] / state["robust_scale"])**2)).tolist()
                         if mask[i] else None})
    report["check"]["measurements"] = metrics
    report["landmarks"] = rows
    report["diagnostics"].update({"selected_start": chosen_index, "fit_inlier_distribution": inlier_distribution,
        "input_fit_distribution": state["input_distribution"], "holdout_image_span_fraction": state["holdout_span_fraction"],
        "minimum_depth_world": float(np.min(depths) * state["scale"]),
        "depth_floor_world": state["depth_floor"] * state["scale"], "local_condition": condition,
        "active_bound_parameters": [name for name, yes in zip(("rotation_delta_x", "rotation_delta_y", "rotation_delta_z",
                                   "center_x", "center_y", "center_z"), active) if yes],
        "near_equal_cost_distinct_candidates": alternatives, "invalid_reasons": invalid, "review_reasons": review})
    blender = blender_candidate(R, center, state)
    report["candidate"] = {"status": "rejected" if invalid else "review_required" if review else "fitted",
        "camera_center_world": center.tolist(), "world_to_cv_rotation_matrix": R.tolist(),
        "world_to_cv_translation": (-R @ center).tolist(), "rotation_delta_degrees": np.rad2deg(parameters[:3]).tolist(),
        "target_intrinsic_matrix_px": state["K"].tolist(), "image_frame_id": state["data"]["image"]["frame_id"],
        "world_frame_id": state["data"]["world"]["frame_id"], "world_units": state["data"]["world"]["units"],
        "blender": blender, "automatically_applied": False}
    tolerance = state["tolerance"]
    if tolerance is None:
        report["check"].update(status="unverified", reason="No acceptance tolerance supplied; diagnostics and candidate do not establish a pass")
    else:
        failures = []
        comparisons = {"fit_inlier_rmse_px": metrics["fit_inliers"]["rmse_px"],
                       "holdout_rmse_px": metrics["holdout_all"]["rmse_px"],
                       "holdout_max_px": metrics["holdout_all"]["maximum_px"],
                       "max_fit_outlier_fraction": fit_outlier_fraction}
        for key, measured in comparisons.items():
            if measured is None or measured > tolerance[key]:
                failures.append(key)
        report["check"]["failed_tolerances"] = failures
        if invalid or failures:
            report["check"].update(status="fail", reason="Candidate fails geometric validity or declared residual/outlier limits")
        elif review:
            report["check"].update(status="unverified", reason="Residual limits pass, but solver diagnostics require review")
        else:
            report["check"].update(status="pass", reason="Candidate meets declared residual limits within the supplied geometry, intrinsics, bounds, and split")


def output_path(value, input_path):
    path = Path(value).expanduser().absolute()
    if path.suffix.lower() != ".json":
        raise InputError("Output must have a .json extension")
    if path.is_symlink() or os.path.lexists(path):
        raise InputError("Output path already exists or is a symbolic link; choose a fresh output")
    if path.resolve() in {input_path.resolve(), Path(__file__).resolve()}:
        raise InputError("Output must not replace the input or fitter script")
    return path


def write_new_json(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                prefix=f".{path.name}.", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        # Atomic creation without replacing an existing file, including races.
        os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Landmark/pose/intrinsics JSON")
    parser.add_argument("--output", required=True, help="Fresh JSON report; existing files are never replaced")
    parser.add_argument("--operation-id", required=True, help="Requested operation identity")
    args = parser.parse_args(argv)
    report = {"schema_version": VERSION,
        "run": {"id": str(uuid.uuid4()), "operation_id": args.operation_id, "tool": "camera_fit",
                "tool_version": VERSION, "status": "failed"}, "scope": {}, "inputs": [],
        "check": {"id": "reference_camera_fit", "status": "blocked",
                  "method": {"id": "bounded_soft_l1_landmark_pose", "version": VERSION},
                  "measurements": {}, "tolerance": {}, "reason": "Fit did not complete"},
        "candidate": None, "diagnostics": {}, "issues": [],
        "limitations": ["Conditional on supplied 3D geometry, correspondences, units, frame and known undistorted intrinsics.",
            "Local bounded optimization; multistart does not establish a global or unique solution.",
            "No hidden-depth inference, landmark detection, lens calibration, focal fitting, or scene modification.",
            "Small residuals and differential conditioning are not calibrated confidence or real-photo accuracy.",
            "Held-out points are excluded from fitting and ranking; repeated manual tuning against them invalidates independence.",
            "A pass covers only the declared fit criterion; image authenticity and annotation/geometry provenance are not verified."]}
    destination = None
    code = 2
    try:
        text_value(args.operation_id, "operation-id")
        source = Path(args.input).expanduser().resolve()
        destination = output_path(args.output, source)
        if not source.is_file() or source.suffix.lower() != ".json":
            raise InputError("Input must be an existing .json file")
        if source.stat().st_size > MAX_INPUT_BYTES:
            raise InputError(f"Input exceeds {MAX_INPUT_BYTES} bytes")
        data, digest = load_json(source)
        report["inputs"] = [{"path": str(source), "sha256": digest, "role": "supplied_camera_fit_contract"}]
        global np, Rotation, least_squares, cKDTree
        import numpy as np
        import scipy
        from scipy.optimize import least_squares
        from scipy.spatial import cKDTree
        from scipy.spatial.transform import Rotation
        report["run"]["dependencies"] = {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__}
        state = validate(data)
        report["scope"] = data["scope"]
        report["check"]["tolerance"] = state["tolerance"] or {}
        report["contract"] = {key: data[key] for key in ("world", "image", "intrinsics", "pose_seed", "bounds", "solver")}
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            fit_camera(state, report)
        report["run"]["status"] = "completed"
        code = 0
    except Exception as exc:
        code = 3 if isinstance(exc, FitError) else 2
        report["run"]["status"] = "failed"
        report["check"].update(status="blocked", reason=str(exc))
        report["issues"].append({"type": type(exc).__name__, "message": str(exc)})
    if destination is not None:
        try:
            write_new_json(destination, report)
        except Exception as exc:
            report["run"]["status"] = "failed"
            report["check"].update(status="blocked", reason="Could not create the report without replacing a file")
            report["issues"].append({"type": type(exc).__name__, "message": str(exc)})
            destination = None
            code = 2
    print(json.dumps({"run": report["run"], "check_status": report["check"]["status"],
                      "output": str(destination) if destination else None, "issues": report["issues"]}, allow_nan=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
