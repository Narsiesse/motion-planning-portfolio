# WISER RUN 5 - the Dec 2, 2026 measured yard, the full trailer set as
# DO-NOT-HIT blocked ground, searched with the footprint-aware planner.
#
# WHAT THIS RUN IS (Dec 3, 2026, build wave, his order):
# Run 4 fixed the WORLD (his Dec 2 night-shift ground measurements:
# the entry-stretch row is THIRTEEN 53 ft reefers, gaps 2-4 ft, a solid
# row; the four at the east end on the bend are the long-standing
# anchors) and convicted the point planner: its cheapest route threads
# the 1-cell slot at x=116 - the old 3rd/4th-trailer gap question -
# at 51.7 deg peak articulation with 0.11 m trailer-corner clearance.
# The footprint package (wiser-footprint/, built tonight) built the
# footprint-aware planner on that same world. THIS run is the Wiser
# path search over the Dec 2 yard with the full trailer set, run as a
# numbered Wiser run in the Runs 2-4 line:
#   - planner of record: the footprint-aware A* from wiser-footprint
#     (its world is fill-for-fill the Run 4 world - verified cell by
#     cell in this script against wiser-run4.py itself);
#   - the Runs 2-4 point A* is run alongside as the comparison, with
#     his road (the entry preset) as the reference, as in Runs 3-4.
#
# THE GRADE - by outcome, two parts (his correctness test):
#   (a) NO ROUTING OVER TRAILER GROUND. Trailers are a hard
#       constraint - 100% penalty, never a soft cost, never sourced
#       from the satellite image alone (his standing Wiser rule).
#       Checked two ways: every path CELL against the trailer cell
#       set, and the full swept combo footprint (both real
#       rectangles, exact test) against the trailer cell set alone.
#       Any trailer incursion is the failure, reported with where.
#   (b) COMPARISON TO THE PATH HE ACTUALLY DRIVES: his road, the
#       entry preset, cost 1458 in the Run 4 record - reproduced
#       in this run, not quoted.
#
# THE TRAILER SET (every item sourced; see the run note):
#   - the entry row: 13 reefers, 3 m wide x 16 m long each, band
#     y 100..115, starts x 70..117 at pitch 3.9 m - his Dec 2, 2026
#     on-site count and spacing (ground knowledge, from the cab);
#   - the docked trailers along the building's east wall: two blocks
#     as modelled since Run 2 from his drawn line - (40,102)-(54,148)
#     north of the empty bay and (40,56)-(54,90) south of it. The
#     record carries these as whole docked rows, not individual
#     units; no per-unit count for them exists in the record and
#     none is invented here;
#   - the stored trailers near the trees, east side: two blocks as
#     modelled since Run 2 - (172,96)-(192,132) and (172,58)-(192,88).
#
# Scenario (Runs 2-4 entry leg): GATE_IN (75, 150) -> STOP (150, 66).
# Cost: the house octile 10/14 + grade +5, identical to Runs 2-4.
# Built with AI assistance (Beulah), directed, run, and reviewed by
# Narsiesse - assistance labelled openly, per his standing rule.

import contextlib
import importlib.util
import io
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(PKG, "run-output")
LAYERS = os.path.dirname(PKG)

sys.path.insert(0, os.path.join(LAYERS, "wiser-footprint", "code"))
import wiser_footprint as wf  # noqa: E402

W, H = wf.W, wf.H
GATE_IN, STOP = wf.GATE_IN, wf.STOP


def rect_cells(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


# --- the trailer set, kept separate from the rest of the blocked set ---
ROW_UNITS = []
for _s in wf.ROW_STARTS:
    ROW_UNITS.append((_s, rect_cells(_s, 100, _s + 2, 115)))
ROW_CELLS = set().union(*(c for _, c in ROW_UNITS))
DOCKED_BLOCKS = [rect_cells(40, 102, 54, 148), rect_cells(40, 56, 54, 90)]
STORED_BLOCKS = [rect_cells(172, 96, 192, 132), rect_cells(172, 58, 192, 88)]
DOCKED_CELLS = set().union(*DOCKED_BLOCKS)
STORED_CELLS = set().union(*STORED_BLOCKS)
TRAILER_CELLS = ROW_CELLS | DOCKED_CELLS | STORED_CELLS


def load_run4_blocked():
    """Load wiser-run4.py itself (its prints and map render are
    captured / redirected to a temp dir) and return its blocked grid
    as a set, so this run's world is checked against the record's own
    file, not against a copy of a copy."""
    path = os.path.join(LAYERS, "wiser-run4", "wiser-run4.py")
    spec = importlib.util.spec_from_file_location("wiser_run4", path)
    mod = importlib.util.module_from_spec(spec)
    tmp = os.path.join("/tmp", "run5-worldcheck")
    os.makedirs(tmp, exist_ok=True)
    cwd = os.getcwd()
    try:
        os.chdir(tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return {(x, y) for y in range(H) for x in range(W)
            if mod.blocked[y][x]}


def cell_incursions(path):
    """Path cells that land on trailer ground."""
    return [p for p in path if p in TRAILER_CELLS]


def swept_vs_trailers(path):
    """The footprint package's exact swept grader, with the module's
    blocked grid temporarily narrowed to the trailer set alone - so
    contacts and clearance are measured against trailer ground only.
    The full grid is restored afterwards."""
    saved = wf.blocked
    tgrid = [[False] * W for _ in range(H)]
    for (x, y) in TRAILER_CELLS:
        tgrid[y][x] = True
    wf.blocked = tgrid
    try:
        return wf.swept_grade(path)
    finally:
        wf.blocked = saved


def write_map(fp_path, point_path, road):
    s = 4
    rects = [(8, 44, 38, 148, "#b9bdc4"), (40, 102, 54, 148, "#8f959d"),
             (40, 56, 54, 90, "#8f959d"), (172, 96, 192, 132, "#8f959d"),
             (172, 58, 192, 88, "#8f959d"), (58, 14, 76, 28, "#b9bdc4")]
    rects += [(st, 100, st + 2, 115, "#5f646b") for st in wf.ROW_STARTS]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*s}" '
           f'height="{H*s}" viewBox="0 0 {W*s} {H*s}">',
           f'<rect width="{W*s}" height="{H*s}" fill="#e8e2d0"/>']
    for (x0, y0, x1, y1, c) in rects:
        out.append(f'<rect x="{x0*s}" y="{(H-1-y1)*s}" '
                   f'width="{(x1-x0+1)*s}" height="{(y1-y0+1)*s}" fill="{c}"/>')
    for path, col, dash in ((road, "#d62728", ""),
                            (point_path, "#ff7f0e", ' stroke-dasharray="6 4"'),
                            (fp_path, "#0b6e00", "")):
        if not path:
            continue
        pts = " ".join(f"{x*s},{(H-y)*s}" for x, y in path)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" '
                   f'stroke-width="2.5"{dash}/>')
    out.append('<text x="8" y="16" font-size="13">Wiser Run 5: red = his '
               'road; orange dashed = point A* (Runs 2-4); green = '
               'footprint planner (this run)</text>')
    out.append("</svg>")
    with open(os.path.join(OUT, "wiser-run5-map.svg"), "w") as f:
        f.write("\n".join(out))


def grade_route(name, path):
    """Outcome grade (a) for one route: cell incursions + swept
    footprint vs trailer ground. Returns the grade dict."""
    if path is None:
        print(f"GRADE (a) [{name}]: no route - nothing to grade")
        return {"path_found": False}
    inc = cell_incursions(path)
    sw = swept_vs_trailers(path)
    print(f"GRADE (a) [{name}]: path cells on trailer ground: {len(inc)}"
          + (f" - first at {inc[0]}" if inc else ""))
    print(f"GRADE (a) [{name}]: swept footprint vs trailer ground: "
          f"contact poses {sw['contact_poses']} of {sw['poses_graded']}, "
          f"min trailer clearance {sw['min_clearance_m']} m, peak "
          f"articulation {sw['peak_articulation_deg']} deg")
    if sw["first_contact"]:
        print(f"  first trailer contact: {sw['first_contact'][0]} at hitch "
              f"{sw['first_contact'][1]} vs trailer cell "
              f"{sw['first_contact'][2]}")
    return {"path_found": True, "cell_incursions": len(inc),
            "first_incursion": inc[0] if inc else None,
            "swept_vs_trailers": sw}


def main():
    os.makedirs(OUT, exist_ok=True)
    summary = {"package": "wiser-run5",
               "scenario": "Wiser entry leg, GATE_IN (75, 150) -> "
                           "STOP (150, 66), Dec 2 measured yard, full "
                           "trailer set as hard blocked ground",
               "articulation_line_deg": wf.ARTIC_LIMIT}

    print("GetDistance check (FROBI house numbers):",
          wf.g_cost((0, 0), (3, 1)), wf.g_cost((0, 0), (2, 2)),
          "(expect 34 28)")

    # --- the world: this run's yard vs the Run 4 record's own file ---
    fp_blocked = {(x, y) for y in range(H) for x in range(W)
                  if wf.blocked[y][x]}
    r4_blocked = load_run4_blocked()
    world_equal = fp_blocked == r4_blocked
    print(f"WORLD CHECK: footprint-package world == wiser-run4.py "
          f"blocked set: {world_equal} ({len(fp_blocked)} blocked cells)")
    summary["world_check"] = {"equal_to_run4_file": world_equal,
                              "blocked_cells": len(fp_blocked)}
    trailer_in_blocked = TRAILER_CELLS <= fp_blocked
    print(f"TRAILER SET: {len(ROW_UNITS)} entry-row reefers "
          f"({len(ROW_CELLS)} cells, starts {wf.ROW_STARTS}), "
          f"docked blocks {len(DOCKED_BLOCKS)} ({len(DOCKED_CELLS)} "
          f"cells), stored blocks {len(STORED_BLOCKS)} "
          f"({len(STORED_CELLS)} cells); total trailer cells "
          f"{len(TRAILER_CELLS)}; all inside the blocked set: "
          f"{trailer_in_blocked}")
    summary["trailer_set"] = {
        "entry_row_units": len(ROW_UNITS),
        "entry_row_starts": list(wf.ROW_STARTS),
        "entry_row_cells": len(ROW_CELLS),
        "docked_blocks": len(DOCKED_BLOCKS),
        "docked_cells": len(DOCKED_CELLS),
        "stored_blocks": len(STORED_BLOCKS),
        "stored_cells": len(STORED_CELLS),
        "total_trailer_cells": len(TRAILER_CELLS),
        "all_trailer_cells_blocked": trailer_in_blocked}

    # --- his road, the reference (Runs 2-4 entry preset) ---
    road = wf.entry_preset
    road_cost = wf.preset_cost(road)
    print(f"HIS ROAD (entry preset): {len(road) - 1} steps, "
          f"cost {road_cost}")
    summary["his_road"] = {"steps": len(road) - 1, "cost": road_cost}

    # --- the Runs 2-4 point A*, the comparison ---
    ap, ac = wf.astar(GATE_IN, STOP)
    if ap:
        print(f"POINT A* (Runs 2-4 machinery): {len(ap) - 1} steps, "
              f"cost {ac}")
        print("POINT A* corners:", wf.simplify(ap))
        band = [p for p in ap if 100 <= p[1] <= 115
                and wf.ROW_STARTS[0] <= p[0] <= wf.ROW_STARTS[-1] + 2]
        print(f"Point A* cells inside the trailer-row band: {len(band)}")
        summary["point_planner"] = {"steps": len(ap) - 1, "cost": ac,
                                    "corners": wf.simplify(ap),
                                    "cells_in_row_band": len(band)}
    else:
        print("POINT A*: no path found")
        summary["point_planner"] = {"path_found": False}

    # --- this run's planner: the footprint-aware A* ---
    t0 = time.time()
    fp, fc, expansions = wf.footprint_astar(GATE_IN, STOP)
    dt = time.time() - t0
    if fp:
        print(f"FOOTPRINT A* (this run): {len(fp) - 1} steps, cost {fc} "
              f"({expansions} expansions, {dt:.1f} s)")
        print("FOOTPRINT A* corners:", wf.simplify(fp))
        summary["footprint_planner"] = {
            "path_found": True, "steps": len(fp) - 1, "cost": fc,
            "corners": wf.simplify(fp), "expansions": expansions,
            "path": [list(p) for p in fp]}
    else:
        print("FOOTPRINT A*: no path found")
        summary["footprint_planner"] = {"path_found": False,
                                        "expansions": expansions}

    # --- grade (a): no routing over trailer ground ---
    grades = {}
    grades["his_road"] = grade_route("his road", road)
    grades["point_planner"] = grade_route("point A*", ap)
    grades["footprint_planner"] = grade_route("footprint planner", fp)
    summary["grade_a_trailer_ground"] = grades

    # the deliverable route also graded against the FULL blocked set
    if fp:
        full = wf.swept_grade(fp)
        print(f"SWEPT FOOTPRINT (footprint route, full blocked set): "
              f"contact poses {full['contact_poses']} of "
              f"{full['poses_graded']}, min clearance "
              f"{full['min_clearance_m']} m, peak articulation "
              f"{full['peak_articulation_deg']} deg")
        summary["footprint_full_swept"] = full

    # --- grade (b): comparison to his road ---
    if fp and ac:
        print(f"COMPARISON: footprint {fc} vs his road {road_cost} "
              f"({fc - road_cost:+d}); point A* {ac} vs his road "
              f"{road_cost} ({ac - road_cost:+d})")
        summary["comparison_vs_his_road"] = {
            "footprint_cost": fc, "point_cost": ac,
            "his_road_cost": road_cost,
            "footprint_minus_road": fc - road_cost,
            "point_minus_road": ac - road_cost}

    # --- artefacts ---
    write_map(fp, ap, road)
    print("map saved: run-output/wiser-run5-map.svg")
    with open(os.path.join(OUT, "wiser_run5_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("summary written: run-output/wiser_run5_summary.json")
    if fp:
        with open(os.path.join(OUT, "route.json"), "w") as f:
            json.dump({"planner": "footprint-aware A* "
                                  "(wiser-footprint package)",
                       "start": list(GATE_IN), "goal": list(STOP),
                       "steps": len(fp) - 1, "cost": fc,
                       "corners": wf.simplify(fp),
                       "path": [list(p) for p in fp]}, f, indent=1)
        print("route written: run-output/route.json")

    fg = grades.get("footprint_planner", {})
    sw = fg.get("swept_vs_trailers", {})
    ok = (world_equal and trailer_in_blocked and road_cost == 1458
          and ac == 1188 and fp is not None
          and fg.get("cell_incursions") == 0
          and sw.get("contact_poses") == 0
          and sw.get("peak_articulation_deg", 99) <= wf.ARTIC_LIMIT)
    print("SMOKE PASS" if ok else "SMOKE FAIL")


if __name__ == "__main__":
    main()
