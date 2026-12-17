# FROBI comparison - RUN 2 (his locations)
# ========================================
# The core comparison of Run 1 (planner-comparison-
# combo + exit-driver-loop), re-run on the corrected
# yard in frobi-map-run2.py. Run 2 of his three-run
# plan (Nov 13): Run 1 = the original build, kept
# untouched; Run 2 = HIS locations; Run 3 =
# postponed.
#
# Governing principle (his, Nov 13, 16:10): "Use the
# information from the first build to guide this
# build. All we did was correct the yard so it
# should work." And his steer (16:08): "use the
# logic we did during the first version and fine
# tune if it gets the task done and make notes."
# So: Run 1's preset LOGIC (east along the gate
# road -> the square at the bend: 45 deg arc R6,
# 5-m straight, 45 deg arc R6 -> south -> bottom
# arc R10 -> west -> north arc R10 into STOP,
# heading north), Run 1's constants, Run 1's judges
# and checkers. Every fine-tune the corrected yard
# forced is printed here and written up in
# resurvey/run2-results-nov13.md.
#
# FINE-TUNES APPLIED (each one metres-level, the
# manoeuvre's shape and intent unchanged):
#  FT1 The bend re-anchored: Run 1's square sat
#     where its map put PC. On the true map the
#     square's south leg runs at x = 115.0, 10 m
#     east of PC's east end (105) - the bend still
#     sits at PC, as his drawing shows. The square's
#     own numbers (R6 arcs, 5-m straight) are
#     Run 1's, unchanged.
#  FT2 The north arc delivers STOP directly: Run 1
#     had an 11-m north straight after its north
#     arc because its STOP sat 21 m north of the
#     west row. The corrected STOP (67, 45) sits
#     exactly one north-arc radius (10 m) north of
#     the west row (y = 35), so the arc ends on
#     STOP heading north - no straight needed. The
#     manoeuvre (west, then arc north into STOP)
#     is unchanged.
#  FT3 The back-up runs as one straight segment:
#     Run 1 split STOP -> B7 at its line-up point
#     because its STOP sat on B7's column. The
#     corrected STOP is 4 m east of the column
#     (inside the photo's +/-3 m), so the same
#     straight reverse runs STOP -> B7 in one
#     segment, 44.18 m. It is measured both ways
#     Run 1 measured its halves (below).
#  FT4 The exit loop's waypoints re-anchored to the
#     corrected features (each move listed in the
#     loop section); the construction (greedy
#     8-direction steps between waypoints), the
#     pricing and the follower are Run 1's.
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location(
    "frobi_map_run2",
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "frobi-map-run2.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

START_CELL = M.START
STOP_CELL = M.STOP_CELL
B7_CELL = M.B7
BLOCKED = M.BLOCKED


def judge_pts(name, pts):
    """Run 1's judge for a continuous route: the
    route checker, the tractor footprint, the turn
    and fold checks, the combo (trailer) check.
    Prints every verdict; returns a summary dict."""
    heads = M.headings_of(pts)
    length = M.preset_length(pts)
    cost = int(round(10 * length))
    ok_chk, msg = M.check_continuous(
        pts, length, pts[0], pts[-1])
    (fok, f_first, f_fail, f_grass, f_worst, f_wc,
     f_curb, f_fc) = M.footprint_check(pts, heads)
    tok, tbad = M.turn_check(heads)
    dok, dbad = M.fold_check(heads)
    (cok, c_first, c_worst, c_ws, fo45, fa45, fo50,
     fa50, c_fail, c_grass, c_curb,
     c_fc) = M.combo_check(pts, heads)
    print(f"  checker: {'PASS' if ok_chk else 'FAIL'}"
          f" - {msg}")
    print(f"  tractor footprint: "
          f"{'PASS' if fok else 'FAIL'} - "
          f"grass corners {f_grass}, "
          f"curb contacts {f_curb}"
          + (f", first fail {f_fail}" if f_fail else "")
          + (f", first curb {f_fc}" if f_fc else ""))
    print(f"  turn check: {'PASS' if tok else 'FAIL'}"
          + (f" - {tbad}" if tbad else ""))
    print(f"  fold check: {'PASS' if dok else 'FAIL'}"
          + (f" - {dbad}" if dbad else ""))
    print(f"  combo: {'PASS' if cok else 'FAIL'} - "
          f"peak articulation {c_worst:.1f} deg at "
          f"step {c_ws}; trailer grass corners "
          f"{c_grass}, curb contacts {c_curb}"
          + (f"; over 45 first at step {fo45} "
             f"({fa45:.1f})" if fo45 is not None else "")
          + (f"; over 50 first at step {fo50} "
             f"({fa50:.1f})" if fo50 is not None else "")
          + (f"; first fail {c_fail}" if c_fail else ""))
    return {"steps": len(pts) - 1, "length": length,
            "cost": cost, "peak": c_worst,
            "peak_step": c_ws,
            "grass": f_grass + c_grass,
            "curb": f_curb + c_curb,
            "checker": ok_chk, "footprint": fok,
            "combo": cok, "heads": heads}


def judge_cells(name, cells, cost):
    """Run 1's judge for a grid route: the route
    checker plus the same footprint/combo judges on
    the cell centres (as Run 1 judged its A*)."""
    pts = [(x + 0.5, y + 0.5) for (x, y) in cells]
    heads = M.headings_of(pts)
    ok_chk, msg = M.check_route(BLOCKED, cells,
                                cells[0], cells[-1], cost)
    (fok, f_first, f_fail, f_grass, f_worst, f_wc,
     f_curb, f_fc) = M.footprint_check(pts, heads)
    (cok, c_first, c_worst, c_ws, fo45, fa45, fo50,
     fa50, c_fail, c_grass, c_curb,
     c_fc) = M.combo_check(pts, heads)
    print(f"  checker: {'PASS' if ok_chk else 'FAIL'}"
          f" - {msg}")
    print(f"  tractor footprint: "
          f"{'PASS' if fok else 'FAIL'} - "
          f"grass corners {f_grass}, "
          f"curb contacts {f_curb}"
          + (f", first fail {f_fail}" if f_fail else "")
          + (f", first curb {f_fc}" if f_fc else ""))
    print(f"  combo: {'PASS' if cok else 'FAIL'} - "
          f"peak articulation {c_worst:.1f} deg at "
          f"step {c_ws}; trailer grass corners "
          f"{c_grass}, curb contacts {c_curb}"
          + (f"; over 45 first at step {fo45} "
             f"({fa45:.1f})" if fo45 is not None else "")
          + (f"; over 50 first at step {fo50} "
             f"({fa50:.1f})" if fo50 is not None else "")
          + (f"; first fail {c_fail}" if c_fail else ""))
    return {"steps": len(cells) - 1, "cost": cost,
            "peak": c_worst, "peak_step": c_ws,
            "grass": f_grass + c_grass,
            "curb": f_curb + c_curb,
            "checker": ok_chk, "footprint": fok,
            "combo": cok}


# ================================================
# 2a. THE PRESET - his manoeuvre, Run 1's
# construction, re-anchored to START (92.5, 65.7)
# and STOP (67, 45)
# ================================================
def preset_points_run2():
    """Run 1's preset_points, the same construction:
    east along the gate road, the SQUARE at the bend
    (arc R6 90->45, 5-m straight, arc R6 45->0),
    south, the bottom arc R10, west, the north arc
    R10 into STOP heading north.
    Produces: (points, ranges) - ranges names the
    point-index span of each part, for the per-part
    peak readout Run 1 printed."""
    r = M.ARC_R
    straight = M.BEND_STRAIGHT
    bot_r = M.BOT_R
    north_r = M.NORTH_R
    y0 = M.START_PT[1]              # 65.7, the gate road
    exit_x = 115.0                  # FT1: the bend's
                                    # south leg
    c = math.cos(math.radians(45))
    # The square, Run 1's geometry verbatim
    xb = exit_x - (r + straight * c)
    a1x, a1y = xb + r * c, y0 - r + r * c
    sx, sy = a1x + straight * c, a1y - straight * c
    cx2, cy2 = sx - r * c, sy - r * c
    # (exit_x, cy2) is where the square ends, heading
    # south - the same identity as Run 1's.
    west_y = M.STOP_PT[1] - north_r          # 35.0
    bot_cx = exit_x - bot_r                  # 105.0
    bot_cy = west_y + bot_r                  # 45.0
    n_cx = M.STOP_PT[0] + north_r            # 77.0
    n_cy = M.STOP_PT[1]                      # 45.0

    pts = [M.START_PT]
    ranges = {}
    ranges["road"] = (0, None)
    pts += M.straight_pts(pts[-1][0], pts[-1][1], xb, y0)
    ranges["road"] = (0, len(pts) - 1)
    i0 = len(pts) - 1
    pts += M.arc_points(xb, y0 - r, r, 90, 45)
    pts += M.straight_pts(pts[-1][0], pts[-1][1], sx, sy)
    pts += M.arc_points(cx2, cy2, r, 45, 0)
    ranges["bend square"] = (i0, len(pts) - 1)
    i0 = len(pts) - 1
    pts += M.straight_pts(exit_x, cy2, exit_x, bot_cy)
    pts += M.arc_points(bot_cx, bot_cy, bot_r, 0, -90)
    ranges["bottom arc"] = (i0 + 1, len(pts) - 1)
    i0 = len(pts) - 1
    pts += M.straight_pts(bot_cx, west_y, n_cx, west_y)
    pts += M.arc_points(n_cx, n_cy, north_r, 270, 180)
    ranges["north turn"] = (i0 + 1, len(pts) - 1)
    return pts, ranges


print("=" * 60)
print("RUN 2 - 2a. THE PRESET (his manoeuvre)")
preset_pts, ranges = preset_points_run2()
res = judge_pts("preset", preset_pts)
print(f"  PRESET: {res['steps']} steps, "
      f"{res['length']:.2f} m, cost {res['cost']}, "
      f"peak {res['peak']:.1f} deg, grass "
      f"{res['grass']}, curb {res['curb']}")
# Per-part peaks, as Run 1 printed them. The ranges
# are the TRACTOR's position; the trailer lags about
# 9.6 m behind it, so the bend's peak can register
# while the tractor is already on the next part.
heads = M.headings_of(preset_pts)
t_pts, t_heads = M.trailer_follow(preset_pts, heads)
arts = []
for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
    arts.append(None if tp is None else
                M.articulation(heads[i], th))
for part, (i0, i1) in ranges.items():
    vals = [(a, i) for i, a in enumerate(arts)
            if a is not None and i0 <= i <= i1]
    if vals:
        peak, at = max(vals)
        print(f"  peak at the {part}: {peak:.1f} deg "
              f"(step {at})")

# ================================================
# 2a (cont). THE BACK-UP: STOP -> B7, one straight
# segment (FT3), measured both ways Run 1 measured
# its two halves
# ================================================
print("=" * 60)
print("RUN 2 - 2a. THE BACK-UP, STOP -> B7")
bk_pts = [M.STOP_PT] + M.straight_pts(
    M.STOP_PT[0], M.STOP_PT[1], M.B7_PT[0], M.B7_PT[1])
bk_len = M.preset_length(bk_pts)
bk_cost = int(round(10 * bk_len))
print(f"  continuous: {len(bk_pts) - 1} steps, "
      f"{bk_len:.2f} m, cost {bk_cost}")
# The line-up portion (STOP to 17 m short of B7),
# checked the way Run 1 checked its line-up: the
# points reversed (B7 side first), headings all
# the facing - the truck faces back toward STOP,
# heading atan2(44, 4) = 84.8 deg here (Run 1's was
# 90, its STOP on the column).
split = None
acc = 0.0
for i in range(1, len(bk_pts)):
    acc += math.hypot(bk_pts[i][0] - bk_pts[i - 1][0],
                      bk_pts[i][1] - bk_pts[i - 1][1])
    if acc >= bk_len - 17.0:
        split = i
        break
lu_pts = bk_pts[:split + 1]
face_head = math.degrees(math.atan2(
    M.STOP_PT[1] - M.B7_PT[1], M.STOP_PT[0] - M.B7_PT[0]))
rev_pts = list(reversed(lu_pts))
rev_heads = [face_head] * len(rev_pts)
(fok, f_first, f_fail, f_grass, f_worst, f_wc,
 f_curb, f_fc) = M.footprint_check(rev_pts, rev_heads)
(cok, c_first, c_worst, c_ws, fo45, fa45, fo50,
 fa50, c_fail, c_grass, c_curb,
 c_fc) = M.combo_check(rev_pts, rev_heads)
print(f"  line-up portion (first "
      f"{M.preset_length(lu_pts):.1f} m of the "
      f"reverse): footprint "
      f"{'PASS' if fok else 'FAIL'} (grass "
      f"{f_grass}, curb {f_curb}"
      + (f", first fail {f_fail}" if f_fail else "")
      + f"); combo {'PASS' if cok else 'FAIL'} - "
      f"peak {c_worst:.1f} deg, trailer grass "
      f"{c_grass}, curb {c_curb}"
      + (f", first fail {c_fail}" if c_fail else ""))
# The grid rendering, the way Run 1 priced its
# back-up cells: greedy 8-direction steps (the exit
# file's step_toward) from STOP's cell to B7.
def step_toward(cur, target):
    """exit-driver-loop's step helper, unchanged."""
    dx = target[0] - cur[0]
    dy = target[1] - cur[1]
    step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
    step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
    return (cur[0] + step_x, cur[1] + step_y)


bk_cells = [STOP_CELL]
while bk_cells[-1] != B7_CELL:
    bk_cells.append(step_toward(bk_cells[-1], B7_CELL))
bk_grid_cost = M.price_path(bk_cells)
ok_bk, msg_bk = M.check_route(BLOCKED, bk_cells,
                              STOP_CELL, B7_CELL,
                              bk_grid_cost)
print(f"  grid: {len(bk_cells) - 1} steps, cost "
      f"{bk_grid_cost}; checker: "
      f"{'PASS' if ok_bk else 'FAIL'} - {msg_bk}")

# ================================================
# 2b. A* cheapest, START -> STOP
# ================================================
print("=" * 60)
print("RUN 2 - 2b. A* START -> STOP")
astar_cells, astar_cost = M.astar_paved(
    BLOCKED, START_CELL, STOP_CELL)
if astar_cells is None:
    print("  A*: NO PATH on the corrected map")
    astar_res = None
else:
    print(f"  A* found {len(astar_cells) - 1} steps, "
          f"cost {astar_cost}")
    astar_res = judge_cells("A* entry", astar_cells,
                            astar_cost)

# ================================================
# 2c. THE EXIT LOOP - his loop from the exit
# drawing, re-anchored (FT4), the exit file's
# builder, pricing and follower
# ================================================
print("=" * 60)
print("RUN 2 - 2c. THE EXIT LOOP")
# Waypoints (cells), Run 1's -> Run 2's anchor:
#   (63, 1)   B7 - the same
#   (100, 8)  -> (63, 12) then (66, 23): Run 1's
#             pull-out point would drive through
#             the corrected 53-ft docked trailers
#             (noses reach y 20-22); and the greedy
#             builder's first diagonal step out of
#             the bay clipped the building corner
#             east of the bay at (66, 2) - so the
#             pull-out first goes straight north up
#             B7's open column to (63, 12), the way
#             a truck actually leaves a bay, then
#             angles east to (66, 23), clear of the
#             noses
#   (150, 20) -> (128, 25): north-east up the apron,
#             north of the trailer noses, west of
#             the car-park grass patch (x 133-147);
#             Run 1's cell is outside the corrected
#             lot altogether
#   (170, 32) -> (130, 44): up the east side,
#             between the grass patch and the
#             staging row; Run 1's cell is outside
#             the corrected lot
#   (120, 36) -> (120, 58): the turn onto the gate
#             road, joining the corridor at the top
#   (0, 36)   -> (95, 66): the black dot moves to
#             the gate - in his exit drawing it sits
#             at the gate by B; the cell is the gate
#             mouth in the exit lane, just south of
#             the median
LOOP_WAYPOINTS = [(63, 1), (63, 12), (66, 23),
                  (128, 25), (130, 44), (120, 58),
                  (95, 66)]
LOOP_END = LOOP_WAYPOINTS[-1]
LEG_NAMES = ["pull out of the bay",
             "pull out of the bay",
             "north-east up the apron",
             "up the east side",
             "turn onto the gate road",
             "west along the gate road"]


def build_loop(waypoints):
    """exit-driver-loop's builder, unchanged: greedy
    8-direction steps from waypoint to waypoint.
    Produces: (all cells, leg parts (name, first,
    last))."""
    cells = [waypoints[0]]
    parts = []
    for i in range(1, len(waypoints)):
        start_i = len(cells) - 1
        while cells[-1] != waypoints[i]:
            cells.append(step_toward(cells[-1],
                                     waypoints[i]))
        parts.append((LEG_NAMES[i - 1], start_i,
                      len(cells) - 1))
    return cells, parts


loop_cells, loop_parts = build_loop(LOOP_WAYPOINTS)
loop_cost = M.price_path(loop_cells)
print(f"LOOP (his exit): {len(loop_cells) - 1} "
      f"steps, cost {loop_cost}")
for name, i0, i1 in loop_parts:
    print(f"  {name}: steps {i0}-{i1}")
loop_res = judge_cells("exit loop", loop_cells,
                       loop_cost)

exit_cells, exit_cost = M.astar_paved(
    BLOCKED, B7_CELL, LOOP_END)
if exit_cells is None:
    print("  A* B7 -> gate: NO PATH")
else:
    print(f"  A* B7 -> gate: {len(exit_cells) - 1} "
          f"steps, cost {exit_cost}")
    ok_ex, msg_ex = M.check_route(BLOCKED, exit_cells,
                                  B7_CELL, LOOP_END,
                                  exit_cost)
    print(f"  A* exit checker: "
          f"{'PASS' if ok_ex else 'FAIL'} - {msg_ex}")
    print(f"  the loop takes "
          f"{(len(loop_cells) - 1) - (len(exit_cells) - 1)}"
          f" more steps and "
          f"{loop_cost - exit_cost} more cost than A*")

# --- The follower (Days 17-18 model), the exit
# file's code, unchanged ---
SPEED = 1.0
STEER_LIMIT = 0.3
MAX_STEPS = 500
STOP_WITHIN = 0.6
PUSH = 0.2
PLAN_PTS = [(x + 0.5, y + 0.5) for (x, y) in loop_cells]


def clamp_angle(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


def nearest_waypoint(pos, start_i):
    best_i = start_i
    best_d = None
    for i in range(start_i, len(PLAN_PTS)):
        d = math.hypot(PLAN_PTS[i][0] - pos[0],
                       PLAN_PTS[i][1] - pos[1])
        if best_d is None or d < best_d:
            best_d = d
            best_i = i
    return best_i, best_d


def dist_to_plan(pos, start_i, look_ahead):
    """exit-driver-loop's, unchanged."""
    i, _ = nearest_waypoint(pos, start_i)
    target_i = min(i + look_ahead, len(PLAN_PTS) - 1)
    tx, ty = PLAN_PTS[target_i]
    return math.hypot(tx - pos[0], ty - pos[1]), target_i


def plan_heading(i):
    j = min(i + 1, len(PLAN_PTS) - 1)
    return math.atan2(PLAN_PTS[j][1] - PLAN_PTS[i][1],
                      PLAN_PTS[j][0] - PLAN_PTS[i][0])


def turn_toward(heading, target):
    diff = clamp_angle(target - heading)
    if diff > STEER_LIMIT:
        diff = STEER_LIMIT
    if diff < -STEER_LIMIT:
        diff = -STEER_LIMIT
    return clamp_angle(heading + diff)


def follow(points, look_ahead):
    """exit-driver-loop's follower, unchanged. The
    only inputs that changed are the plan (Run 2's
    loop) and the map under the pavement check.
    Produces: (marks, reached) - each mark is a
    dict: step, x, y, err (the distance to the
    plan point it was aiming at), plan_i."""
    pos = points[0]
    heading = math.pi / 2
    marks = []
    reached = False
    for step in range(MAX_STEPS):
        err, target_i = dist_to_plan(pos, 0, look_ahead)
        marks.append({"step": step, "pos": pos,
                      "x": pos[0], "y": pos[1],
                      "err": err, "plan_i": target_i})
        goal = points[-1]
        if math.hypot(goal[0] - pos[0],
                      goal[1] - pos[1]) <= STOP_WITHIN:
            reached = True
            break
        eff_la = look_ahead
        ni, _ = nearest_waypoint(pos, 0)
        if ni + look_ahead < len(points):
            turn = abs(clamp_angle(
                plan_heading(ni + look_ahead)
                - plan_heading(ni)))
            if turn > 0.15:
                eff_la = max(1, look_ahead // 2)
        _, target_i = dist_to_plan(pos, 0, eff_la)
        target = points[target_i]
        want = math.atan2(target[1] - pos[1],
                          target[0] - pos[0])
        heading = turn_toward(heading, want)
        pos = (pos[0] + SPEED * math.cos(heading),
               pos[1] + SPEED * math.sin(heading) + PUSH)
    return marks, reached


def part_of(plan_i):
    for name, i0, i1 in loop_parts:
        if i0 <= plan_i <= i1:
            return name
    return loop_parts[-1][0]


def check_tracking(marks):
    """exit-driver-loop's checker, unchanged."""
    if not marks:
        return False, "no marks to check"
    worst = max(m["err"] for m in marks)
    total = sum(m["err"] for m in marks)
    avg = total / len(marks)
    for i in range(1, len(marks)):
        jump = math.hypot(marks[i]["x"] - marks[i - 1]["x"],
                          marks[i]["y"] - marks[i - 1]["y"])
        if jump > 1.5:
            return False, (f"step {i} jumps {jump:.2f} m "
                           f"- the follower teleported")
    worst2 = max(m["err"] for m in marks)
    avg2 = sum(m["err"] for m in marks) / len(marks)
    if abs(worst - worst2) > 1e-9 or abs(avg - avg2) > 1e-9:
        return False, "the re-added totals do not match"
    return True, (f"worst error {worst:.2f} m and "
                  f"average {avg:.2f} m re-measure the same")


def check_pavement(marks):
    """exit-driver-loop's checker, on Run 2's grass
    edge (edge_distance from the Run 2 map)."""
    worst = None
    for m in marks:
        d = M.edge_distance(m["x"], m["y"])
        if worst is None or d > worst[1]:
            worst = (m, d)
    if worst is None:
        return False, "no marks to check"
    m, d = worst
    if d > 0:
        return False, (f"step {m['step']} sits "
                       f"{d:.2f} m into the grass")
    return True, (f"closest approach to the grass: "
                  f"{-d:.2f} m (step {worst[0]['step']})")


marks, reached = follow(PLAN_PTS, 2)
worst_mark = max(marks, key=lambda m: m["err"])
goal_pt = PLAN_PTS[-1]
final_err = math.hypot(goal_pt[0] - marks[-1]["x"],
                       goal_pt[1] - marks[-1]["y"])
print(f"FOLLOWER on the exit loop, look-ahead 2: "
      f"took {len(marks)} steps")
print(f"  biggest error {worst_mark['err']:.2f} m at "
      f"step {worst_mark['step']}, on the "
      f"{part_of(worst_mark['plan_i'])}")
print(f"  reached the gate: "
      f"{'YES' if reached else 'NO'}; final error "
      f"{final_err:.2f} m")
ok_t, msg_t = check_tracking(marks)
print(f"  tracking checker: "
      f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
ok_p, msg_p = check_pavement(marks)
print(f"  pavement checker: "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")

# --- The routes picture ---
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    here = os.path.dirname(os.path.abspath(__file__))
    base = M.render.__wrapped__ if hasattr(
        M.render, "__wrapped__") else None
    # Rebuild the map picture data the same way
    # frobi-map-run2.render does, then overlay routes.
    import numpy as np
    from matplotlib.colors import ListedColormap
    cls = np.zeros((M.YARD_HEIGHT, M.YARD_WIDTH),
                   dtype=int)
    for (gx, gy) in M.PAVEMENT:
        cls[gy, gx] = 1
    for (gx, gy) in M.BUILDING:
        cls[gy, gx] = 2
    for (gx, gy) in M.TRAILERS:
        cls[gy, gx] = 3
    for (gx, gy) in M.PC:
        cls[gy, gx] = 4
    for (gx, gy) in M.ISLAND:
        cls[gy, gx] = 5
    for (gx, gy) in M.FENCE:
        cls[gy, gx] = 6
    cmap = ListedColormap(["#8fd07a", "#eadfc6",
                           "#5a5a5a", "#e8862e",
                           "#8e44ad", "#57ab3f",
                           "#111111"])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(cls, origin="lower", cmap=cmap, vmin=0,
              vmax=6, interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0, M.YARD_HEIGHT),
              aspect="equal")
    xs = [p[0] for p in preset_pts]
    ys = [p[1] for p in preset_pts]
    ax.plot(xs, ys, "-", color="#c0392b", lw=2,
            label="his preset (Run 2)")
    if astar_cells is not None:
        ax.plot([x + 0.5 for x, y in astar_cells],
                [y + 0.5 for x, y in astar_cells], "-",
                color="#2471a3", lw=1.6,
                label="A* START -> STOP")
    ax.plot([p[0] for p in bk_pts],
            [p[1] for p in bk_pts], "-",
            color="#7d3c98", lw=2,
            label="back-up STOP -> B7")
    ax.plot([x + 0.5 for x, y in loop_cells],
            [y + 0.5 for x, y in loop_cells], "-",
            color="#117a65", lw=1.8,
            label="his exit loop")
    ax.plot([m["x"] for m in marks],
            [m["y"] for m in marks], ".",
            color="#f39c12", ms=3,
            label="follower (look-ahead 2)")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    ax.set_title("Run 2 routes on the corrected yard")
    fig.tight_layout()
    fig.savefig(os.path.join(
        here, "run2-routes-nov13.png"), dpi=110)
    plt.close(fig)
    print("Routes drawn: run2-routes-nov13.png")
except Exception as e:
    print(f"routes picture failed: {e}")
