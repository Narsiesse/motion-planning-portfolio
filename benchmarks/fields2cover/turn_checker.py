"""Independent turn-feasibility checker for coverage paths.


Purpose
-------
Grade ANY coverage path (a list of (x, y) points in metres) against a
stated Ackermann vehicle's physical limits, without using the planner
that produced the path. This is the grading layer this project adds on
top of Fields2Cover / Fields2Benchmark: the benchmark's published
objectives are geometric, this checker asks whether the turns in the
path could actually be driven.

Method (plain words)
--------------------
Walk along the path three points at a time. Three points define a
circle; the radius of that circle is the turning radius the vehicle
would need at the middle point (Menger curvature). If that radius is
smaller than the vehicle's minimum turning radius, the point fails.
The steering angle follows from the Ackermann relation
delta = atan(wheelbase * curvature), and the steering *rate* is how
fast that angle has to change at an assumed travel speed. If the rate
is above the stated limit, the point fails on steering rate.

Assumptions, stated up front
----------------------------
- Points are in metres, in a flat local frame (e.g. UTM / field-local).
- Points must be reasonably dense along curves. A path given only as
  sharp corner points will read as an (almost) zero-radius turn at
  each corner - which is honest: a corner point really is undrivable
  as drawn - but for fair grading, resample curves first.
- Speed is a single assumed value (the turn speed). Steering rate
  scales linearly with speed, so re-run at another speed to test
  sensitivity.
- This is a kinematic check only: no tyre slip, no dynamics, no
  implement / trailer swing.

Only dependency: numpy.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field as dc_field

import numpy as np


@dataclass
class Vehicle:
    """A stated Ackermann vehicle. Every number here is an input, not
    a hidden default buried in the maths."""

    name: str = "stated tractor (showpiece default)"
    wheelbase_m: float = 2.8
    min_turn_radius_m: float = 5.0
    max_steering_rate_rad_s: float = 0.50
    turn_speed_m_s: float = 1.5

    @property
    def max_curvature(self) -> float:
        """Maximum curvature (1/m) implied by the minimum radius."""
        return 1.0 / self.min_turn_radius_m

    @property
    def max_steering_angle_rad(self) -> float:
        """Ackermann steering angle at the minimum turning radius."""
        return math.atan(self.wheelbase_m / self.min_turn_radius_m)


@dataclass
class Turn:
    """One grouped turn: consecutive samples that are turning."""

    start_index: int
    end_index: int
    heading_change_deg: float
    min_radius_m: float
    peak_steering_rate_rad_s: float
    verdict: str  # "PASS" or "FAIL"


@dataclass
class GradeResult:
    n_points: int
    path_length_m: float
    n_turns: int
    n_radius_violations: int
    n_steer_rate_violations: int
    worst_radius_m: float  # smallest turning radius found (inf if none)
    worst_curvature: float  # largest |curvature| found (1/m)
    worst_steering_rate_rad_s: float
    turns: list = dc_field(default_factory=list)
    verdict: str = "PASS"  # overall: "PASS" or "FAIL"

    def summary(self) -> str:
        worst_r = ("inf" if math.isinf(self.worst_radius_m)
                   else f"{self.worst_radius_m:.2f}")
        lines = [
            f"points checked          : {self.n_points}",
            f"path length             : {self.path_length_m:.1f} m",
            f"turns found             : {self.n_turns}",
            f"radius violations       : {self.n_radius_violations}",
            f"steering-rate violations: {self.n_steer_rate_violations}",
            f"worst (smallest) radius : {worst_r} m",
            f"worst curvature         : {self.worst_curvature:.3f} 1/m",
            f"worst steering rate     : "
            f"{self.worst_steering_rate_rad_s:.3f} rad/s",
            f"OVERALL VERDICT         : {self.verdict}",
        ]
        return "\n".join(lines)


def _clean_points(points) -> np.ndarray:
    """Return an (N, 2) float array with consecutive duplicates removed."""
    pts = np.asarray(points, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError("points must be a sequence of (x, y) pairs")
    if len(pts) < 2:
        return pts
    keep = [0]
    for i in range(1, len(pts)):
        if np.hypot(*(pts[i] - pts[keep[-1]])) > 1e-9:
            keep.append(i)
    return pts[keep]


def _signed_curvature(p0, p1, p2) -> float:
    """Menger (signed) curvature at p1 of the circle through 3 points."""
    a = np.hypot(*(p1 - p0))
    b = np.hypot(*(p2 - p1))
    c = np.hypot(*(p2 - p0))
    if a == 0.0 or b == 0.0 or c == 0.0:
        return 0.0
    cross = ((p1[0] - p0[0]) * (p2[1] - p0[1])
             - (p1[1] - p0[1]) * (p2[0] - p0[0]))
    return 2.0 * cross / (a * b * c)


def grade_path(points, vehicle: Vehicle,
               turn_heading_threshold_deg: float = 5.0) -> GradeResult:
    """Grade a path against the vehicle. Returns a GradeResult.

    A sample is a radius violation when |curvature| > 1 / R_min, and a
    steering-rate violation when |d(steering angle)/dt| at the assumed
    turn speed exceeds the vehicle's limit. Samples are then grouped
    into turns: runs where the heading is changing by more than
    `turn_heading_threshold_deg` in total.
    """
    pts = _clean_points(points)
    n = len(pts)
    if n < 3:
        raise ValueError("need at least 3 distinct points to grade a path")

    seg = np.diff(pts, axis=0)
    seg_len = np.hypot(seg[:, 0], seg[:, 1])
    path_length = float(seg_len.sum())
    headings = np.arctan2(seg[:, 1], seg[:, 0])

    # Curvature at interior points, and steering angle that implies.
    kappa = np.zeros(n)
    for i in range(1, n - 1):
        kappa[i] = _signed_curvature(pts[i - 1], pts[i], pts[i + 1])
    kappa[0] = kappa[1]
    kappa[-1] = kappa[-2]
    steer = np.arctan(vehicle.wheelbase_m * kappa)

    # Steering rate: angle change per second at the assumed speed.
    # ds at interior points = mean of the neighbouring segments.
    ds = np.zeros(n)
    ds[0] = seg_len[0]
    ds[-1] = seg_len[-1]
    ds[1:-1] = 0.5 * (seg_len[:-1] + seg_len[1:])
    dt = np.maximum(ds / vehicle.turn_speed_m_s, 1e-9)
    steer_rate = np.zeros(n)
    steer_rate[1:] = np.diff(steer) / dt[1:]
    steer_rate[0] = steer_rate[1]

    radius_fail = np.abs(kappa) > vehicle.max_curvature
    rate_fail = np.abs(steer_rate) > vehicle.max_steering_rate_rad_s

    with np.errstate(divide="ignore"):
        radii = np.where(np.abs(kappa) > 1e-12, 1.0 / np.abs(kappa), np.inf)
    worst_radius = float(radii.min()) if np.isfinite(radii).any() else math.inf

    # Group turns: a turn starts when |curvature| is clearly non-zero
    # and ends when it returns to ~straight. Total heading change over
    # the group decides whether it counts as a turn at all.
    turning = np.abs(kappa) > 0.02  # radius < 50 m counts as turning
    turns: list[Turn] = []
    i = 0
    while i < n:
        if not turning[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and turning[j + 1]:
            j += 1
        # Heading change across the group (segments i-1 .. j, clamped).
        lo = max(i - 1, 0)
        hi = min(j, len(headings) - 1)
        d_head = float(np.degrees(
            np.angle(np.exp(1j * (headings[hi] - headings[lo])))))
        # Use the accumulated absolute heading change, which is the
        # honest size of the turn even if it bends both ways.
        seg_changes = np.abs(np.diff(
            np.unwrap(headings[lo:hi + 1]))) if hi > lo else np.array([0.0])
        total_change = float(np.degrees(seg_changes.sum()))
        if total_change >= turn_heading_threshold_deg:
            seg_slice = slice(i, j + 1)
            t_worst_radius = (float(radii[seg_slice].min())
                              if np.isfinite(radii[seg_slice]).any()
                              else math.inf)
            t_verdict = ("FAIL" if (radius_fail[seg_slice].any()
                                    or rate_fail[seg_slice].any())
                         else "PASS")
            turns.append(Turn(
                start_index=i, end_index=j,
                heading_change_deg=total_change,
                min_radius_m=t_worst_radius,
                peak_steering_rate_rad_s=float(
                    np.abs(steer_rate[seg_slice]).max()),
                verdict=t_verdict))
        i = j + 1

    n_rad = int(radius_fail.sum())
    n_rate = int(rate_fail.sum())
    overall = "FAIL" if (n_rad > 0 or n_rate > 0) else "PASS"
    return GradeResult(
        n_points=n,
        path_length_m=path_length,
        n_turns=len(turns),
        n_radius_violations=n_rad,
        n_steer_rate_violations=n_rate,
        worst_radius_m=worst_radius,
        worst_curvature=float(np.abs(kappa).max()),
        worst_steering_rate_rad_s=float(np.abs(steer_rate).max()),
        turns=turns,
        verdict=overall,
    )


# ----------------------------------------------------------------------
# Synthetic self-test paths (also used by coverage_starter.py fallback)
# ----------------------------------------------------------------------

def arc_points(radius_m: float, sweep_deg: float = 180.0,
               step_deg: float = 2.0, start=(0.0, 0.0)):
    """Points along a circular arc of the given radius."""
    cx = start[0]
    cy = start[1] + radius_m
    pts = []
    steps = max(int(sweep_deg / step_deg), 1)
    for k in range(steps + 1):
        a = math.radians(-90.0 + k * step_deg)
        pts.append((cx + radius_m * math.cos(a),
                    cy + radius_m * math.sin(a)))
    return pts


def self_test() -> int:
    """Gentle arc must PASS; arc tighter than R_min must FAIL."""
    vehicle = Vehicle()
    gentle = grade_path(arc_points(20.0), vehicle)
    tight = grade_path(arc_points(2.0), vehicle)
    straight = grade_path([(0.0, 0.0), (50.0, 0.0), (100.0, 0.0)], vehicle)
    print(f"vehicle: R_min = {vehicle.min_turn_radius_m} m, "
          f"max steering rate = {vehicle.max_steering_rate_rad_s} rad/s, "
          f"turn speed = {vehicle.turn_speed_m_s} m/s")
    print(f"gentle arc R=20 m : verdict={gentle.verdict} "
          f"worst radius={gentle.worst_radius_m:.2f} m")
    print(f"tight arc  R=2 m  : verdict={tight.verdict} "
          f"worst radius={tight.worst_radius_m:.2f} m")
    print(f"straight line     : verdict={straight.verdict} "
          f"turns={straight.n_turns}")
    ok = (gentle.verdict == "PASS" and tight.verdict == "FAIL"
          and straight.verdict == "PASS")
    print("SELF-TEST:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(self_test())
