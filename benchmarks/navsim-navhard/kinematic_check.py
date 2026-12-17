#!/usr/bin/env python3
"""
kinematic_check.py -- SCAFFOLD ONLY. Not smoke-tested against real
NAVSIM output, because the exact emitted-trajectory format is
TO-VERIFY in the run session.

Purpose (the second scaffold in the showpiece): an independent
kinematic-feasibility pass over trajectories emitted by an evaluated
agent -- i.e. a check that does not trust the scorer. For a stated,
simple vehicle model it flags steps where a trajectory would need:

  - curvature above a stated maximum,
  - curvature rate (change of curvature per second) above a stated max,
  - longitudinal acceleration above a stated max.

Stated vehicle model / limits (plain bicycle-model geometry; these are
THIS project's stated limits for the check, not NAVSIM's limits --
change them deliberately, in the open, never silently):
  - timestep: passed in, default 0.5 s (TO-VERIFY for the actual data)
  - max_abs_curvature_per_m: 0.20  (i.e. turning radius no tighter than 5 m)
  - max_curvature_rate_per_m_per_s: 0.20
  - max_abs_accel_m_per_s2: 4.0

Input format assumed by this scaffold (TO-VERIFY): a CSV with one row
per trajectory timestep and columns x, y (metres, in a fixed frame).
If the real evaluator output uses a different layout, adapt the loader
only -- keep the limit-checking functions unchanged so the check stays
independent and reviewable.
"""

import argparse
import math
import sys
from pathlib import Path

import pandas as pd

MAX_ABS_CURVATURE_PER_M = 0.20
MAX_CURVATURE_RATE_PER_M_PER_S = 0.20
MAX_ABS_ACCEL_M_PER_S2 = 4.0


def curvature_from_three_points(p0, p1, p2):
    """Circumcircle curvature (1/m) through three (x, y) points.

    Returns 0.0 for (near-)collinear points.
    """
    (x0, y0), (x1, y1), (x2, y2) = p0, p1, p2
    a = math.hypot(x1 - x0, y1 - y0)
    b = math.hypot(x2 - x1, y2 - y1)
    c = math.hypot(x2 - x0, y2 - y0)
    # Twice the signed area of the triangle.
    area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if a == 0 or b == 0 or c == 0 or abs(area2) < 1e-12:
        return 0.0
    return 2.0 * area2 / (a * b * c)


def check_trajectory(xs, ys, dt):
    """Return a list of violation dicts for one trajectory.

    xs, ys: sequences of positions in metres, sampled every dt seconds.
    """
    violations = []
    n = len(xs)
    if n < 3 or dt <= 0:
        return violations

    curvatures = [0.0] * n
    for i in range(1, n - 1):
        curvatures[i] = curvature_from_three_points(
            (xs[i - 1], ys[i - 1]), (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        )
    curvatures[0] = curvatures[1]
    curvatures[-1] = curvatures[-2]

    speeds = [0.0] * n
    for i in range(n):
        lo = max(0, i - 1)
        hi = min(n - 1, i + 1)
        speeds[i] = math.hypot(xs[hi] - xs[lo], ys[hi] - ys[lo]) / ((hi - lo) * dt)

    for i in range(n):
        if abs(curvatures[i]) > MAX_ABS_CURVATURE_PER_M:
            violations.append(
                {"step": i, "kind": "curvature", "value": curvatures[i],
                 "limit": MAX_ABS_CURVATURE_PER_M}
            )
        if i > 0:
            rate = (curvatures[i] - curvatures[i - 1]) / dt
            if abs(rate) > MAX_CURVATURE_RATE_PER_M_PER_S:
                violations.append(
                    {"step": i, "kind": "curvature_rate", "value": rate,
                     "limit": MAX_CURVATURE_RATE_PER_M_PER_S}
                )
            accel = (speeds[i] - speeds[i - 1]) / dt
            if abs(accel) > MAX_ABS_ACCEL_M_PER_S2:
                violations.append(
                    {"step": i, "kind": "accel", "value": accel,
                     "limit": MAX_ABS_ACCEL_M_PER_S2}
                )
    return violations


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True,
                        help="Trajectory CSV with x,y columns (TO-VERIFY format)")
    parser.add_argument("--dt", type=float, default=0.5,
                        help="Seconds between timesteps (default 0.5, TO-VERIFY)")
    args = parser.parse_args(argv)

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: input not found: {path}", file=sys.stderr)
        return 2
    df = pd.read_csv(path)
    if not {"x", "y"}.issubset(df.columns):
        print("ERROR: expected columns x and y (format is TO-VERIFY).",
              file=sys.stderr)
        return 2

    violations = check_trajectory(
        df["x"].astype(float).tolist(), df["y"].astype(float).tolist(), args.dt
    )
    if not violations:
        print("No kinematic violations under the stated limits.")
    else:
        print(f"{len(violations)} kinematic violation(s) under the stated limits:")
        for v in violations:
            print(f"  step {v['step']}: {v['kind']} = {v['value']:.4f} "
                  f"(limit {v['limit']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
