"""
feasibility_checker.py — independent trajectory feasibility verifier (Build-on 2)


Purpose
-------
Grade a predicted trajectory on physics a real vehicle can actually do,
independently of how the trajectory was produced. A low ADE number does
not mean the path is drivable; this checker is the second opinion.

It is deliberately dependency-light: numpy only. No ROS, no torch, no
AutoE2E code. That independence is the point — the verifier must not
share failure modes with the model it grades.

Input contract
--------------
trajectory : array-like, shape (N, 2) or (N, 3)
    (N, 2) = [x, y] in metres, ego frame or world frame (must be consistent).
    (N, 3) = [x, y, heading_rad] — heading is accepted but curvature is
             computed from positions, so heading is currently unused
             except for a shape check. TO-VERIFY: whether AutoE2E eval
             exports heading per step; if it does, a heading-vs-path
             consistency check belongs here.
dt : float
    Seconds between consecutive points. AutoE2E Reactive output is
    64 steps at 10 Hz, so dt = 0.1 s for native output. Resampled
    trajectories must pass their own dt — never assume 0.1.

Limits (defaults — stated, not hidden)
---------------------------------------
Defaults are conservative passenger-vehicle / yard-relevant values,
chosen as grading lines, not physical absolutes. Every caller can
override them. A FAIL means "exceeds the stated line", and the report
says by how much — the same discipline as the sprint checker work:
report the measured peak as it is.

    max_curvature   0.20  1/m   (~5 m minimum turning radius)
    max_speed       15.0  m/s   (54 km/h — validation scenes are urban)
    max_accel       3.0   m/s^2 (comfortable longitudinal accel)
    max_decel       4.5   m/s^2 (firm braking; emergency braking is higher)
    max_lateral_accel 4.0 m/s^2 (v^2 * curvature)
    max_jerk        5.0   m/s^3 (longitudinal jerk)

Returns
-------
dict with:
    feasible (bool), n_points, dt,
    max_curvature_1pm, max_speed_mps, max_accel_mps2, max_decel_mps2,
    max_lateral_accel_mps2, max_jerk_mps3,
    violations: list of dicts {check, value, limit, index}
    passed_checks / failed_checks: list of str

Edge cases handled explicitly:
    - fewer than 4 points -> not feasible, violation "too_few_points"
      (jerk needs 4 points; curvature needs 3)
    - zero-length segments -> curvature treated as 0 at that vertex,
      speed 0; no division by zero
    - non-finite input -> not feasible, violation "non_finite_input"
"""

from __future__ import annotations

import numpy as np

DEFAULT_LIMITS = {
    "max_curvature": 0.20,
    "max_speed": 15.0,
    "max_accel": 3.0,
    "max_decel": 4.5,
    "max_lateral_accel": 4.0,
    "max_jerk": 5.0,
}


def _curvature_from_three_points(p0, p1, p2):
    """Menger curvature of the circle through 3 points. 0 for collinear."""
    a = np.linalg.norm(p1 - p0)
    b = np.linalg.norm(p2 - p1)
    c = np.linalg.norm(p2 - p0)
    if a == 0.0 or b == 0.0 or c == 0.0:
        return 0.0
    # Twice the signed triangle area via cross product magnitude
    cross = abs((p1[0] - p0[0]) * (p2[1] - p0[1])
                - (p1[1] - p0[1]) * (p2[0] - p0[0]))
    area2 = cross  # this is 2*area
    if area2 == 0.0:
        return 0.0
    # curvature = 4*area / (a*b*c) = 2*area2 / (a*b*c)
    return 2.0 * area2 / (a * b * c)


def check_trajectory(trajectory, dt=0.1, limits=None):
    """Grade one trajectory. See module docstring for the contract."""
    lim = dict(DEFAULT_LIMITS)
    if limits:
        lim.update(limits)

    traj = np.asarray(trajectory, dtype=float)
    result = {
        "feasible": False,
        "n_points": 0,
        "dt": float(dt),
        "limits": lim,
        "max_curvature_1pm": None,
        "max_speed_mps": None,
        "max_accel_mps2": None,
        "max_decel_mps2": None,
        "max_lateral_accel_mps2": None,
        "max_jerk_mps3": None,
        "violations": [],
        "passed_checks": [],
        "failed_checks": [],
    }

    if traj.ndim != 2 or traj.shape[1] not in (2, 3):
        result["violations"].append({
            "check": "shape", "value": str(traj.shape), "limit": "(N,2) or (N,3)", "index": None})
        result["failed_checks"].append("shape")
        return result

    result["n_points"] = int(traj.shape[0])
    xy = traj[:, :2]

    if not np.all(np.isfinite(xy)):
        result["violations"].append({
            "check": "non_finite_input", "value": "NaN/inf present", "limit": "finite", "index": None})
        result["failed_checks"].append("non_finite_input")
        return result

    if xy.shape[0] < 4:
        result["violations"].append({
            "check": "too_few_points", "value": int(xy.shape[0]), "limit": 4, "index": None})
        result["failed_checks"].append("too_few_points")
        return result

    if dt <= 0:
        result["violations"].append({
            "check": "bad_dt", "value": float(dt), "limit": "> 0", "index": None})
        result["failed_checks"].append("bad_dt")
        return result

    # --- kinematics from finite differences ---
    seg = np.diff(xy, axis=0)                       # (N-1, 2)
    seg_len = np.linalg.norm(seg, axis=1)           # (N-1,)
    speed = seg_len / dt                            # (N-1,) at segment midpoints
    accel = np.diff(speed) / dt                     # (N-2,) signed longitudinal approx
    jerk = np.diff(accel) / dt if len(accel) >= 2 else np.array([])  # (N-3,)

    curv = np.array([
        _curvature_from_three_points(xy[i], xy[i + 1], xy[i + 2])
        for i in range(len(xy) - 2)
    ])  # (N-2,) at interior vertices

    # lateral accel at interior vertices: v^2 * kappa, v averaged over adjacent segments
    v_vertex = 0.5 * (speed[:-1] + speed[1:])       # (N-2,)
    lat_accel = (v_vertex ** 2) * curv

    result["max_curvature_1pm"] = float(np.max(curv)) if len(curv) else 0.0
    result["max_speed_mps"] = float(np.max(speed)) if len(speed) else 0.0
    result["max_accel_mps2"] = float(np.max(accel)) if len(accel) else 0.0
    result["max_decel_mps2"] = float(-np.min(accel)) if len(accel) else 0.0
    result["max_lateral_accel_mps2"] = float(np.max(lat_accel)) if len(lat_accel) else 0.0
    result["max_jerk_mps3"] = float(np.max(np.abs(jerk))) if len(jerk) else 0.0

    def grade(name, value, limit, series=None):
        if value <= limit:
            result["passed_checks"].append(name)
        else:
            idx = int(np.argmax(series)) if series is not None else None
            result["violations"].append({
                "check": name, "value": float(value), "limit": float(limit), "index": idx})
            result["failed_checks"].append(name)

    grade("curvature", result["max_curvature_1pm"], lim["max_curvature"], curv)
    grade("speed", result["max_speed_mps"], lim["max_speed"], speed)
    grade("accel", result["max_accel_mps2"], lim["max_accel"], accel)
    # decel: grade against the most negative accel
    if len(accel) and -float(np.min(accel)) > lim["max_decel"]:
        result["violations"].append({
            "check": "decel", "value": float(-np.min(accel)),
            "limit": float(lim["max_decel"]), "index": int(np.argmin(accel))})
        result["failed_checks"].append("decel")
    else:
        result["passed_checks"].append("decel")
    grade("lateral_accel", result["max_lateral_accel_mps2"], lim["max_lateral_accel"], lat_accel)
    grade("jerk", result["max_jerk_mps3"], lim["max_jerk"],
          np.abs(jerk) if len(jerk) else None)

    result["feasible"] = len(result["violations"]) == 0
    return result


def check_batch(trajectories, dt=0.1, limits=None):
    """Grade many trajectories; return per-trajectory verdicts + summary."""
    verdicts = [check_trajectory(t, dt=dt, limits=limits) for t in trajectories]
    n = len(verdicts)
    n_ok = sum(1 for v in verdicts if v["feasible"])
    return {
        "verdicts": verdicts,
        "summary": {
            "n_total": n,
            "n_feasible": n_ok,
            "n_infeasible": n - n_ok,
            "feasible_fraction": (n_ok / n) if n else 0.0,
        },
    }


if __name__ == "__main__":
    # Smoke test: straight line must PASS, impossible hairpin must FAIL.
    t = np.arange(0.0, 6.4, 0.1)
    straight = np.column_stack([8.0 * t, np.zeros_like(t)])  # 8 m/s straight
    r_straight = check_trajectory(straight, dt=0.1)
    print("STRAIGHT:", "feasible =", r_straight["feasible"],
          "| max_curv =", round(r_straight["max_curvature_1pm"], 4),
          "| max_speed =", round(r_straight["max_speed_mps"], 2),
          "| violations =", r_straight["violations"])

    # Hairpin: 180-degree turn inside ~1 m at speed — curvature >> limit.
    theta = np.linspace(0, np.pi, 20)
    hairpin = np.column_stack([0.5 * np.cos(theta), 0.5 * np.sin(theta)])
    r_hairpin = check_trajectory(hairpin, dt=0.1)
    print("HAIRPIN: ", "feasible =", r_hairpin["feasible"],
          "| max_curv =", round(r_hairpin["max_curvature_1pm"], 3),
          "| failed =", r_hairpin["failed_checks"])

    assert r_straight["feasible"] is True, "straight line should pass"
    assert r_hairpin["feasible"] is False, "hairpin should fail"
    print("SMOKE TEST: PASS (straight passes, hairpin fails)")
