"""One-field coverage starter + turn-feasibility grading.


What this does
--------------
1. Builds one simple field (a 120 m x 80 m rectangle, defined in code).
2. Runs Fields2Cover's pipeline on it - headlands, swaths, route, path -
   using the library's high-level `planCovPath` call from its official
   Quick Start (https://fields2cover.github.io/).
3. Reports path length and a rough coverage estimate.
4. Grades the resulting path with the independent checker in
   turn_checker.py against a stated Ackermann vehicle that is NOT the
   same as the Fields2Cover robot - that difference is the point:
   the library plans for its robot's limits; the checker asks whether
   the path also fits the vehicle we actually state.

If Fields2Cover is not installed (or any version-sensitive call fails),
the starter does NOT stop. It builds a synthetic boustrophedon
(back-and-forth) coverage path over the same rectangle in pure Python,
grades that instead, and prints a clear FALLBACK banner with the exact
error. A fallback result is labelled synthetic everywhere it appears -
it is never presented as a Fields2Cover result.

Version note (honest): Fields2Cover's Python API is still evolving
(the project itself says to expect occasional breaking changes between
releases). The calls used here are the ones in the official 2.1.1
documentation read on 2026-11-16: `f2c.Robot(2.0, 6.0, 0.5, 0.2)`,
`f2c.planCovPath(robot, field, False)`, and the in-code field built as
`f2c.Cells(f2c.Cell(f2c.LinearRing(f2c.VectorPoint([...]))))` from the
objective-functions tutorial. Extracting (x, y) points back out of an
F2CPath is NOT shown in the tutorials, so `extract_path_points` tries
several plausible accessors and the documented `saveToFile` CSV route,
and reports which one worked. That extraction is a TO-VERIFY item
against a live install.
"""

from __future__ import annotations

import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from turn_checker import Vehicle, grade_path  # noqa: E402

# ----------------------------------------------------------------------
# The field and the two different "vehicles" in this project
# ----------------------------------------------------------------------

FIELD_RECT = [(0.0, 0.0), (120.0, 0.0), (120.0, 80.0), (0.0, 80.0),
              (0.0, 0.0)]  # metres, closed ring
SWATH_WIDTH_M = 6.0

# The vehicle the CHECKER grades against (stated, ours).
CHECK_VEHICLE = Vehicle(
    name="stated tractor (checker)",
    wheelbase_m=2.8,
    min_turn_radius_m=5.0,
    max_steering_rate_rad_s=0.50,
    turn_speed_m_s=1.5,
)


# ----------------------------------------------------------------------
# Fields2Cover route (only used if the library imports)
# ----------------------------------------------------------------------

def build_f2c_field(f2c):
    """Build the rectangle as an F2CField, defensively.

    Tries, in order: Field(Cells(...)), Field from cells via the
    documented Cells/Cell/LinearRing/VectorPoint construction, and the
    documented random-field generator as a last resort (labelled).
    Returns (field, how) or raises RuntimeError listing attempts.
    """
    ring = f2c.LinearRing(f2c.VectorPoint(
        [f2c.Point(x, y) for x, y in FIELD_RECT]))
    cells = f2c.Cells(f2c.Cell(ring))
    attempts = []
    for label, ctor in (
        ("Field(Cells)", lambda: f2c.Field(cells)),
        ("Field() + setField", None),
    ):
        try:
            if ctor is not None:
                return ctor(), label
            field = f2c.Field()
            field.setField(cells)
            return field, label
        except Exception as exc:  # API differs by version: try next
            attempts.append(f"{label}: {type(exc).__name__}: {exc}")
    # Documented fallback: a generated field (NOT our rectangle).
    try:
        field = f2c.Random(42).generateRandField(9600.0, 4)
        return field, "Random(42).generateRandField (fallback, not the rectangle)"
    except Exception as exc:
        attempts.append(f"Random field: {type(exc).__name__}: {exc}")
    raise RuntimeError("could not build an F2CField; attempts: "
                       + " | ".join(attempts))


def extract_path_points(f2c_path):
    """Best-effort (x, y) extraction from an F2CPath. TO-VERIFY.

    Tries the documented saveToFile CSV route and several plausible
    state accessors. Returns (points, how) or raises RuntimeError.
    """
    attempts = []
    # Route 1 (documented in Part 8 tutorial): saveToFile("path.csv").
    try:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = os.path.join(tmp, "path.csv")
            f2c_path.saveToFile(csv_path)
            pts = []
            with open(csv_path) as fh:
                for line in fh:
                    parts = line.replace(";", ",").split(",")
                    try:
                        nums = [float(p) for p in parts if p.strip()]
                    except ValueError:
                        continue  # header or text line
                    if len(nums) >= 2:
                        pts.append((nums[0], nums[1]))
            if len(pts) >= 3:
                return pts, "saveToFile CSV"
            attempts.append(f"saveToFile CSV: only {len(pts)} points parsed")
    except Exception as exc:
        attempts.append(f"saveToFile CSV: {type(exc).__name__}: {exc}")
    # Route 2: state accessors (names vary by version - try, don't assume).
    for getter in ("getStates", "getPath", "states"):
        try:
            states = getattr(f2c_path, getter)
            states = states() if callable(states) else states
            pts = []
            for st in states:
                point = st.getPoint() if hasattr(st, "getPoint") else st.point
                pts.append((point.getX(), point.getY()))
            if len(pts) >= 3:
                return pts, f"path.{getter}"
            attempts.append(f"path.{getter}: only {len(pts)} points")
        except Exception as exc:
            attempts.append(f"path.{getter}: {type(exc).__name__}: {exc}")
    raise RuntimeError("could not extract points from F2CPath; attempts: "
                       + " | ".join(attempts))


def run_fields2cover():
    """Run the real pipeline. Returns (points, info dict)."""
    import fields2cover as f2c

    version = getattr(f2c, "__version__", "unknown")
    field, how_field = build_f2c_field(f2c)
    # Quick Start robot: 2 m wide, 6 m coverage width, max curvature
    # 0.5 1/m (R_min = 2 m), max curvature change 0.2 1/m^2.
    robot = f2c.Robot(2.0, 6.0, 0.5, 0.2)
    path = f2c.planCovPath(robot, field, False)
    points, how_points = extract_path_points(path)
    return points, {"source": "Fields2Cover planCovPath",
                    "f2c_version": version,
                    "field_built_by": how_field,
                    "points_extracted_by": how_points,
                    "robot": "f2c.Robot(2.0, 6.0, 0.5, 0.2)"}


# ----------------------------------------------------------------------
# Synthetic fallback (pure Python, clearly labelled)
# ----------------------------------------------------------------------

def synthetic_boustrophedon(width=120.0, height=80.0, swath=6.0,
                            turn_radius=3.0, step_deg=6.0):
    """Back-and-forth coverage of the rectangle with semicircular
    headland turns of `turn_radius`. With swath = 6 m the semicircle
    radius is 3 m - tighter than the checker vehicle's 5 m minimum,
    so an honest checker should FAIL these turns. That is the kind of
    finding this project exists to surface, not hide."""
    pts = []
    y = swath / 2.0
    going_east = True
    while y <= height - swath / 2.0 + 1e-9:
        if going_east:
            pts.append((swath / 2.0, y))
            pts.append((width - swath / 2.0, y))
        else:
            pts.append((width - swath / 2.0, y))
            pts.append((swath / 2.0, y))
        y_next = y + swath
        if y_next > height - swath / 2.0 + 1e-9:
            break
        # True semicircular turn in the headland to the next swath:
        # centre (cx, y + turn_radius), radius = turn_radius = swath/2,
        # from angle -90 deg to +90 deg, bulging in the travel direction.
        if abs(turn_radius - swath / 2.0) > 1e-9:
            raise ValueError("semicircle turn needs turn_radius == swath/2")
        cx = pts[-1][0]
        cy = y + turn_radius
        steps = max(int(180.0 / step_deg), 1)
        for k in range(1, steps):
            phi = math.radians(k * step_deg)
            dx = turn_radius * math.sin(phi)
            if not going_east:
                dx = -dx
            pts.append((cx + dx, cy - turn_radius * math.cos(phi)))
        y = y_next
        going_east = not going_east
    return pts


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main() -> int:
    print("=" * 68)
    print("Fields2Cover one-field starter + turn-feasibility grading")
    print("Synthetic fallback results are labelled as such")
    print("=" * 68)

    info = {}
    try:
        points, info = run_fields2cover()
        print(f"path source        : {info['source']}")
        print(f"fields2cover       : version {info['f2c_version']}")
        print(f"field built by     : {info['field_built_by']}")
        print(f"points from        : {info['points_extracted_by']}")
    except Exception as exc:
        print("FALLBACK: Fields2Cover path not available.")
        print(f"reason             : {type(exc).__name__}: {exc}")
        print("grading a SYNTHETIC boustrophedon path instead "
              "(not a Fields2Cover result)")
        points = synthetic_boustrophedon()
        info = {"source": "SYNTHETIC boustrophedon fallback"}

    field_area = 120.0 * 80.0
    result = grade_path(points, CHECK_VEHICLE)
    # Rough coverage estimate only: swath width x path length, capped
    # at the field area. This is NOT the library's coverage objective.
    est_covered = min(SWATH_WIDTH_M * result.path_length_m, field_area)

    print("-" * 68)
    print(f"checker vehicle    : R_min = {CHECK_VEHICLE.min_turn_radius_m} m, "
          f"wheelbase = {CHECK_VEHICLE.wheelbase_m} m, "
          f"max steering rate = {CHECK_VEHICLE.max_steering_rate_rad_s} rad/s "
          f"at {CHECK_VEHICLE.turn_speed_m_s} m/s")
    print(result.summary())
    print(f"rough coverage est.: {est_covered:.0f} m^2 of {field_area:.0f} m^2 "
          f"({100.0 * est_covered / field_area:.1f}%, swath-width x length, "
          "capped - rough estimate only)")
    print("-" * 68)
    print("per-turn verdicts (worst 10 turns by smallest radius):")
    worst = sorted(result.turns, key=lambda t: t.min_radius_m)[:10]
    for t in worst:
        print(f"  points {t.start_index:>4}-{t.end_index:<4} "
              f"heading change {t.heading_change_deg:6.1f} deg  "
              f"min radius {t.min_radius_m:6.2f} m  "
              f"peak steer rate {t.peak_steering_rate_rad_s:.3f} rad/s  "
              f"{t.verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
