# =====================================================
# The Smac benchmark - local lanes (RUN today)
# =====================================================
# The question: on the Run 2 yard (Yard A, a known
# site), START (92.5, 65.7) -> STOP (67, 45), how do
# his own planners do - and, once ROS is installed,
# how does Nav2's Smac Hybrid A* do on the SAME
# problem, graded by the SAME judges?
#
# Two lanes RUN here, in Python, on the identical
# raster (frobi-map-run2.py):
#   1. His Grid A*  - the map module's astar_paved,
#      the planner of run2-comparison-nov13.py.
#   2. His Hybrid A* - the hybrid_astar function of
#      planner-finds-the-turn, loaded VERBATIM from
#      that file (see load_hybrid below). Bare goal:
#      any heading at STOP counts, the same question
#      the comparison asked its A*. Start heading
#      east, the preset's departure and the original
#      build's convention.
#
# The third lane runs on the ROS machine:
#   3. Nav2 Smac Hybrid A* - RUN Dec 7, 2026, on an
#      Ubuntu 24.04 VM with ROS 2 Jazzy + Nav2. The
#      runner (run_smac_benchmark.py) wrote
#      smac_path.csv there; this file grades it with
#      the same judges and fills in the third row.
#      When the CSV is absent the row prints NOT RUN.
#      Nothing here fakes it.
#
# THE JUDGES (his checker conventions, from the map
# module - the same functions run2-comparison's
# judge_cells calls): the route checker, the tractor
# footprint (every 6 x 2.6 corner on pavement), and
# the combo check (the 16.15 m trailer followed
# along the route; grass is the HARD fail, curb
# contacts at 0.15 m counted, articulation reported
# against the 50-degree working line).
#
# Planning wall-times are this machine's Python
# seconds - a fair comparison between his two lanes,
# NOT comparable to Nav2's C++ time when it lands.
import ast
import csv
import heapq
import importlib.util
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = os.path.dirname(HERE)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name,
                                                  path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = load_module("frobi_map_run2",
                os.path.join(LAYERS, "frobi-map-run2.py"))
START_CELL = M.START            # (92, 65)
STOP_CELL = M.STOP_CELL         # (67, 45)
BLOCKED = M.BLOCKED


def load_hybrid():
    """Loads hybrid_astar VERBATIM from
    planner-finds-the-turn/planner-finds-the-turn.py
    (the function and its DIRS table, extracted by
    ast - the source is not retyped here). The
    function reads four names from its home module:
    heapq, get_distance, MIN_STRAIGHT, and the frame
    bounds YARD_WIDTH / YARD_HEIGHT. The first three
    are the map module's identical machinery; the
    bounds are the Run 2 frame (226 x 95) in place
    of the home frame (226 x 83), because the
    planner is map-agnostic given a blocked set and
    this benchmark runs it on the Run 2 map. That
    substitution is the ONLY change, and it is a
    frame constant, not planner logic."""
    path = os.path.join(
        LAYERS, "planner-finds-the-turn",
        "planner-finds-the-turn.py")
    tree = ast.parse(open(path).read())
    nodes = [n for n in tree.body
             if (isinstance(n, ast.FunctionDef)
                 and n.name == "hybrid_astar")
             or (isinstance(n, ast.Assign)
                 and getattr(n.targets[0], "id", "")
                 == "DIRS")]
    ns = {"heapq": heapq,
          "get_distance": M.get_distance,
          "MIN_STRAIGHT": M.MIN_STRAIGHT,
          "YARD_WIDTH": M.YARD_WIDTH,
          "YARD_HEIGHT": M.YARD_HEIGHT}
    exec(compile(ast.Module(body=nodes, type_ignores=[]),
                 path, "exec"), ns)
    return ns["hybrid_astar"], ns["DIRS"]


HYBRID_ASTAR, DIRS = load_hybrid()


def check_hybrid_run2(cells, heads, reported):
    """The Hybrid route checker, adapted from
    planner-finds-the-turn's check_hybrid with the
    endpoints parameterized to this problem (its
    home version hard-codes its own START/STOP).
    Checks: starts/ends right, every step one legal
    move on pavement, no heading change over 45
    degrees in a step, at least MIN_STRAIGHT
    straights between arcs (the radius rule), and
    the total re-added at Hybrid prices (straight
    10, arc 14) matches the reported cost.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no route to check"
    if cells[0] != START_CELL:
        return False, (f"starts at {cells[0]}, not "
                       f"{START_CELL}")
    if cells[-1] != STOP_CELL:
        return False, (f"ends at {cells[-1]}, not "
                       f"{STOP_CELL}")
    total = 0
    since = M.MIN_STRAIGHT
    for i in range(1, len(cells)):
        px, py = cells[i - 1]
        x, y = cells[i]
        if (x, y) in BLOCKED:
            return False, f"step {i} {(x, y)} is blocked"
        dx, dy = x - px, y - py
        if abs(dx) > 1 or abs(dy) > 1 or (dx == 0
                                         and dy == 0):
            return False, (f"step {i} jumps from "
                           f"{cells[i-1]} to {cells[i]}"
                           " - not one cell")
        turn = heads[i] - heads[i - 1]
        while turn > 4:
            turn -= 8
        while turn <= -4:
            turn += 8
        if abs(turn) > 1:
            return False, (f"step {i} turns "
                           f"{turn * 45} degrees - "
                           "not an arc")
        if turn != 0 and since < M.MIN_STRAIGHT:
            return False, (f"step {i} arcs after only "
                           f"{since} straights - "
                           "radius rule")
        since = (0 if turn != 0 else
                 min(since + 1, M.MIN_STRAIGHT))
        total += 10 if turn == 0 else 14
    if total != reported:
        return False, (f"total {reported}, measured "
                       f"{total}")
    return True, "OK"


def judge_cells(cells):
    """The comparison's judging pipeline
    (run2-comparison's judge_cells, which calls the
    map module's judges): cell centres, footprint,
    combo. Produces the grading dict."""
    pts = [(x + 0.5, y + 0.5) for (x, y) in cells]
    heads = M.headings_of(pts)
    (fok, f_first, f_fail, f_grass, f_worst, f_wc,
     f_curb, f_fc) = M.footprint_check(pts, heads)
    (cok, c_first, c_worst, c_ws, fo45, fa45, fo50,
     fa50, c_fail, c_grass, c_curb,
     c_fc) = M.combo_check(pts, heads)
    return {"steps": len(cells) - 1,
            "length": M.preset_length(pts),
            "peak": c_worst, "peak_step": c_ws,
            "grass": f_grass + c_grass,
            "curb": f_curb + c_curb,
            "foot_ok": fok, "foot_fail": f_fail,
            "foot_grass": f_grass, "foot_curb": f_curb,
            "combo_ok": cok, "combo_fail": c_fail,
            "combo_grass": c_grass,
            "combo_curb": c_curb,
            "fo50": fo50, "fa50": fa50}


def print_lane_detail(name, chk_ok, chk_msg, j):
    print(f"--- {name} ---")
    print(f"  route checker: "
          f"{'PASS' if chk_ok else 'FAIL'} - {chk_msg}")
    print(f"  tractor footprint: "
          f"{'PASS' if j['foot_ok'] else 'FAIL'} - "
          f"grass corners {j['foot_grass']}, curb "
          f"contacts {j['foot_curb']}"
          + (f", first fail {j['foot_fail']}"
             if j['foot_fail'] else ""))
    print(f"  combo: "
          f"{'PASS' if j['combo_ok'] else 'FAIL'} - "
          f"peak articulation {j['peak']:.1f} deg at "
          f"step {j['peak_step']}; trailer grass "
          f"corners {j['combo_grass']}, curb contacts "
          f"{j['combo_curb']}"
          + (f"; over 50 first at step {j['fo50']} "
             f"({j['fa50']:.1f})"
             if j['fo50'] is not None else "")
          + (f"; first fail {j['combo_fail']}"
             if j['combo_fail'] else ""))


rows = []

# --- Lane 1: his Grid A* ---
t0 = time.perf_counter()
a_cells, a_cost = M.astar_paved(BLOCKED, START_CELL,
                                STOP_CELL)
a_time = time.perf_counter() - t0
if a_cells is None:
    print("Grid A*: NO PATH")
    rows.append(("His Grid A*", "NO PATH", "-", "-",
                 "-", "-", "-", "-", "-"))
else:
    a_chk, a_msg = M.check_route(BLOCKED, a_cells,
                                 START_CELL, STOP_CELL,
                                 a_cost)
    a_j = judge_cells(a_cells)
    print_lane_detail("His Grid A* (astar_paved)",
                      a_chk, a_msg, a_j)
    repro = (len(a_cells) - 1 == 27 and a_cost == 342)
    verdict = "REPRODUCED" if repro else "DIFFERS"
    print("  vs the recorded comparison "
          "(run2-results-nov13.md: 27 steps, cost "
          f"342): {verdict} - reported as-is")
    rows.append(("His Grid A*", "path found",
                 a_j["steps"], f"{a_j['length']:.2f}",
                 a_cost, f"{a_time:.4f}", a_j["grass"],
                 a_j["curb"], f"{a_j['peak']:.1f}"))

# --- Lane 2: his Hybrid A* ---
t0 = time.perf_counter()
h_cells, h_heads, h_cost = HYBRID_ASTAR(
    BLOCKED, START_CELL, STOP_CELL, start_h=0,
    goal_h=None)
h_time = time.perf_counter() - t0
if h_cells is None:
    print("Hybrid A*: NO PATH")
    rows.append(("His Hybrid A*", "NO PATH", "-", "-",
                 "-", "-", "-", "-", "-"))
else:
    h_chk, h_msg = check_hybrid_run2(h_cells, h_heads,
                                     h_cost)
    h_j = judge_cells(h_cells)
    print_lane_detail("His Hybrid A* (bare goal)",
                      h_chk, h_msg, h_j)
    print(f"  arrival heading: "
          f"{h_heads[-1] * 45} deg index "
          f"{h_heads[-1]} (bare goal - any heading "
          f"counts); grid-priced cost of the same "
          f"cells: {M.price_path(h_cells)} (Hybrid "
          f"prices a same-heading diagonal at 10, "
          f"the grid at 14 - both shown, neither "
          f"hidden)")
    rows.append(("His Hybrid A*", "path found",
                 h_j["steps"], f"{h_j['length']:.2f}",
                 h_cost, f"{h_time:.4f}", h_j["grass"],
                 h_j["curb"], f"{h_j['peak']:.1f}"))

# --- Lane 3: Nav2 Smac - graded only if the runner
# has produced smac_path.csv after the ROS install ---
smac_csv = os.path.join(HERE, "smac_path.csv")
if os.path.exists(smac_csv):
    raw = open(smac_csv).read().splitlines()
    plan_time = None
    pts = []
    for line in raw:
        if line.startswith("#"):
            if "planning_time_s:" in line:
                plan_time = line.split(":", 1)[1].strip()
            continue
        if line.startswith("x,") or not line.strip():
            continue
        xs, ys, _hd = line.split(",")
        pts.append((float(xs), float(ys)))
    s_len = M.preset_length(pts)
    s_heads = M.headings_of(pts)
    s_chk, s_msg = M.check_continuous(
        pts, s_len, M.START_PT, M.STOP_PT)
    (sfok, _1, s_ffail, s_fgrass, _2, _3, s_fcurb,
     _4) = M.footprint_check(pts, s_heads)
    (scok, _5, s_peak, s_ws, _6, _7, s_fo50, s_fa50,
     s_cfail, s_cgrass, s_ccurb,
     _8) = M.combo_check(pts, s_heads)
    print_lane_detail(
        "Nav2 Smac Hybrid A* (from smac_path.csv)",
        s_chk, s_msg,
        {"foot_ok": sfok, "foot_fail": s_ffail,
         "foot_grass": s_fgrass, "foot_curb": s_fcurb,
         "combo_ok": scok, "combo_fail": s_cfail,
         "combo_grass": s_cgrass, "combo_curb": s_ccurb,
         "peak": s_peak, "peak_step": s_ws,
         "fo50": s_fo50, "fa50": s_fa50})
    rows.append(("Nav2 Smac Hybrid A*", "path found",
                 len(pts) - 1, f"{s_len:.2f}",
                 "n/a (continuous)",
                 plan_time if plan_time else "n/a",
                 s_fgrass + s_cgrass, s_fcurb + s_ccurb,
                 f"{s_peak:.1f}"))
    smac_row = None
else:
    smac_row = ("Nav2 Smac Hybrid A* - NOT RUN "
                "(waits on ROS install)")

# --- The table ---
print()
print("=" * 78)
print("SMAC BENCHMARK - START (92.5, 65.7) -> STOP "
      "(67, 45), Run 2 yard, his judges")
print("=" * 78)
hdr = (f"{'Planner':<22} {'Result':<10} {'Steps':>5} "
       f"{'Len m':>7} {'Cost':>15} {'Time s':>8} "
       f"{'Grass':>5} {'Curb':>4} {'Peak':>5}")
print(hdr)
print("-" * 78)
for r in rows:
    print(f"{r[0]:<22} {r[1]:<10} {r[2]:>5} "
          f"{r[3]:>7} {r[4]:>15} {r[5]:>8} "
          f"{r[6]:>5} {r[7]:>4} {r[8]:>5}")
if smac_row:
    print(smac_row)
print("-" * 78)
print("Grass/curb = footprint + trailer corner "
      "counts. Peak = peak articulation, degrees "
      "(working line 50).")
print("Times are this machine's Python wall-times "
      "for his two lanes only.")
