#!/usr/bin/env python3
"""
run2-tuned-exit-nov13.py - the Run 2 exit loop with
the three Finding 3 items adjusted, knobs only
(Nov 13, 17:33). His instruction: "Apply them but
my path works so fine-tune the knob to turn" -
the loop is HIS path and it works (the follower
drives it on pavement to the gate); only the
knobs turn, metres-level, and every turn is
recorded in the exit-adjustments addendum in
resurvey/run2-results-nov13.md.

THE LOOP (his path - does not change): out of B7
(63, 1), pull-out north to (63, 12), east to
(66, 23), east-side leg via (128, 25) and
(130, 44), turn at (120, 58) onto the gate road,
west to the gate (95, 66). Run 2: 142 steps,
cost 1520. Follower (look-ahead 2) biggest error
3.77 m, final 0.21 m, reached the gate.

THE THREE ITEMS (Finding 3, Run 2 results doc),
and the knob for each:
 1. Step 86, east-side leg: one tractor corner
    reaches 0.46 m into the car-park grass patch's
    west-edge cell (133, 28). KNOB: shift the
    east-side leg west, waypoint x in 1 m steps.
 2. Step 125, west diagonal to the gate: one
    tractor corner crosses the jog fence line by
    0.51 m (true line - his 16:47 ruling: the
    fence is the straight v6 line, judged to the
    line, gate at its moved-back open position).
    KNOB: the turn point (120, 58) and/or the
    descent to the gate (95, 66), small moves.
 3. Combo peak 79.0 deg at the greedy path's
    staircase corners. KNOB: smooth the corners
    into small arcs (the treatment the bend got),
    keeping the loop's line; report the peak as
    measured after smoothing.
NOT AN ITEM: steps 0-1, the tractor's rear (and
the trailer's rear) hanging behind the docked B7
point - a start artefact of any route that
begins docked in the bay. Named, never "fixed"
by moving B7 or the start.

Judging: the same judges as the tuned entry work
- Run 2's route / footprint / combo / turn / fold
judges, plus the true-geometry scan (jog line by
signed distance, patch by its true rectangle and
its cells, grass/hard/outside/curb by corner,
with the docked-start artefact classified and
counted apart, never hidden). The map layer is
the tuned layer: the gate moved back (from
run2-tuned-gate-variants-nov13.py). Run 2's files
and the tuned-entry files are untouched.
"""

import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The tuned layer: G is the gate-variants module;
# G.T is the tuned preset; G.M is the shared map.
# (Import G only, so there is ONE map instance.)
G = _load("gate_variants",
          "run2-tuned-gate-variants-nov13.py")
T = G.T
M = G.M

# --- the tuned map layer: gate moved back --------
ZONE, LANDING = G.apply_gate_move()
print(f"Tuned map layer: gate moved back - "
      f"{len(ZONE)} gate-reach fence cells moved "
      f"to the open position along the fence.")

BLOCKED = M.BLOCKED
B7_CELL = M.B7
LAG = M.OVERLAP + M.TRAILER_LEN / 2.0     # 9.575

# Run 2's loop waypoints (FT4), the baseline
BASE_WPS = [(63, 1), (63, 12), (66, 23),
            (128, 25), (130, 44), (120, 58),
            (95, 66)]


def step_toward(cur, target):
    """run2-comparison's step helper, unchanged."""
    dx = target[0] - cur[0]
    dy = target[1] - cur[1]
    step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
    step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
    return (cur[0] + step_x, cur[1] + step_y)


def build_loop(waypoints):
    """exit-driver-loop's builder, unchanged:
    greedy 8-direction steps, waypoint to
    waypoint. Produces the cell list."""
    cells = [waypoints[0]]
    for i in range(1, len(waypoints)):
        while cells[-1] != waypoints[i]:
            cells.append(step_toward(cells[-1],
                                     waypoints[i]))
    return cells


def centres(cells):
    return [(x + 0.5, y + 0.5) for (x, y) in cells]


# --- the true-geometry corner scan -----------------

def _face_dv(c):
    return ((c[0] - M.FACE_A[0]) * M.FACE_N[0]
            + (c[1] - M.FACE_A[1]) * M.FACE_N[1])


def _face_x(c):
    return M.FACE_A[0] + (
        (c[0] - M.FACE_A[0]) * M.FACE_DIR[0]
        + (c[1] - M.FACE_A[1]) * M.FACE_DIR[1])


def is_artefact(vehicle, step, corner, arcs):
    """The docked-start artefact, by name: the
    tractor's first two steps (its rear hangs
    behind the B7 point, into/behind the dock),
    and trailer corners south of the dock face
    while the trailer is still leaving the bay
    (its centre within 12 m of the start along
    the path, the corner in the bay's span)."""
    if vehicle == "tractor" and step <= 1:
        return True
    if vehicle == "trailer":
        if arcs[step] - LAG <= 12.0 \
                and _face_dv(corner) < 0.0 \
                and 58.0 <= _face_x(corner) <= 68.0:
            return True
    return False


def corner_scan(pts, heads):
    """Every tractor and trailer corner, judged
    against true geometry: the jog fence line
    (signed distance, + = past), the car-park
    patch (its cells and its true rectangle),
    grass / hard / outside / curb by corner.
    Docked-start artefact contacts are counted
    apart. Produces a summary dict."""
    arcs = M.arc_lengths(pts)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    jog = {"tractor": (-1e9, None),
           "trailer": (-1e9, None)}
    patch_cells = 0
    patch_pen = 0.0
    patch_at = None
    grass = hard = outside = curb = 0
    grass_past_jog = 0
    raster = []
    art = []
    west_min = 1e9
    gate_along = T.line_along(M.GATE_FOOT)

    def scan(vehicle, i, cx, cy, hd, ln, wd):
        nonlocal patch_cells, patch_pen, patch_at
        nonlocal grass, hard, outside, curb
        nonlocal grass_past_jog, west_min
        for c in M.rect_corners(cx, cy, hd, ln, wd):
            sd = T.jog_sd(c)
            if sd is not None and sd > jog[vehicle][0]:
                jog[vehicle] = (sd, i)
            a = T.line_along(c)
            if 0.0 <= a <= gate_along and \
                    math.hypot(c[0] - M.GATE_FOOT[0],
                               c[1] - M.GATE_FOOT[1]) \
                    > 4.0:
                west_min = min(
                    west_min, abs(T.line_offset(c)))
            px, py = M.PATCH[0], M.PATCH[1]
            qx, qy = M.PATCH[2], M.PATCH[3]
            cell = (int(math.floor(c[0])),
                    int(math.floor(c[1])))
            in_patch_cell = cell in M.PATCHC
            pen = 0.0
            if px <= c[0] <= qx and py <= c[1] <= qy:
                pen = min(c[0] - px, qx - c[0],
                          c[1] - py, qy - c[1])
            if in_patch_cell or pen > 0.0:
                if not is_artefact(vehicle, i, c, arcs):
                    patch_cells += 1 if in_patch_cell \
                        else 0
                    if pen > patch_pen:
                        patch_pen = pen
                        patch_at = (vehicle, i, c)
                continue
            if not (0 <= cell[0] < M.YARD_WIDTH
                    and 0 <= cell[1] < M.YARD_HEIGHT):
                kind = "outside"
            elif cell in M.FENCE:
                # his 16:47 ruling, as in the tuned
                # entry judge: a fence-raster cell
                # contact is counted and named, but
                # judged against the true line (the
                # jog measure above), not the cell
                raster.append((vehicle, i, c, sd))
                continue
            elif cell in M.HARD:
                kind = "hard"
            elif M.point_blocked(c[0], c[1]):
                kind = "grass"
            else:
                d = M.edge_distance(c[0], c[1])
                kind = "curb" if d >= -M.CURB_W - 1e-9 \
                    else None
            if kind is None:
                continue
            if is_artefact(vehicle, i, c, arcs):
                art.append((vehicle, i, kind, c))
            elif kind == "grass":
                grass += 1
                if sd is not None and sd > 0.0:
                    grass_past_jog += 1
            elif kind == "hard":
                hard += 1
            elif kind == "outside":
                outside += 1
            else:
                curb += 1

    for i, (pt, hd) in enumerate(zip(pts, heads)):
        scan("tractor", i, pt[0], pt[1], hd,
             M.TRACTOR_LEN, M.TRACTOR_WID)
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        scan("trailer", i, tp[0], tp[1], th,
             M.TRAILER_LEN, M.TRAILER_WID)
    return {"jog_tractor": jog["tractor"],
            "jog_trailer": jog["trailer"],
            "patch_cells": patch_cells,
            "patch_pen": patch_pen,
            "patch_at": patch_at,
            "grass": grass, "hard": hard,
            "outside": outside, "curb": curb,
            "grass_past_jog": grass_past_jog,
            "raster": raster,
            "artefact": art, "west_min": west_min}


def raw_judges_cells(cells):
    """Run 2's judge_cells for the loop: route
    checker + footprint + combo on cell centres."""
    pts = centres(cells)
    heads = M.headings_of(pts)
    cost = M.price_path(cells)
    ok, msg = M.check_route(BLOCKED, cells, cells[0],
                            cells[-1], cost)
    fok = M.footprint_check(pts, heads)
    cok = M.combo_check(pts, heads)
    return {"pts": pts, "heads": heads, "cost": cost,
            "checker": ok, "checker_msg": msg,
            "foot": fok, "combo": cok}


def scan_line(tag, s):
    jt, js = s["jog_tractor"]
    jr, jrs = s["jog_trailer"]
    return (f"{tag}: patch cells {s['patch_cells']}"
            f" (deepest {s['patch_pen']:.2f} m), "
            f"jog worst tractor {jt:+.2f} m"
            f" (step {js}), trailer {jr:+.2f} m"
            f" (step {jrs}); grass {s['grass']} "
            f"(of which past the jog line "
            f"{s['grass_past_jog']}), hard "
            f"{s['hard']}, outside {s['outside']}, "
            f"curb {s['curb']}, fence-raster "
            f"contacts {len(s['raster'])}, "
            f"artefact contacts {len(s['artefact'])}")


# --- corner smoothing (knob 3) ----------------------

def spine_from_cells(cells):
    """The cell path's spine: the start, every
    point where the step direction changes, and
    the end - cell centres throughout."""
    pts = centres(cells)
    spine = [pts[0]]
    prev = None
    for i in range(1, len(cells)):
        d = (cells[i][0] - cells[i - 1][0],
             cells[i][1] - cells[i - 1][1])
        if prev is not None and d != prev:
            spine.append(pts[i - 1])
        prev = d
    spine.append(pts[-1])
    return spine


def _unit2(dx, dy):
    n = math.hypot(dx, dy)
    return (dx / n, dy / n)


def _corner_info(spine, i):
    """Heading change at spine vertex i: (theta
    in radians, sign +1 left / -1 right, u1, u2)."""
    V = spine[i]
    u1 = _unit2(V[0] - spine[i - 1][0],
                V[1] - spine[i - 1][1])
    u2 = _unit2(spine[i + 1][0] - V[0],
                spine[i + 1][1] - V[1])
    cross = u1[0] * u2[1] - u1[1] * u2[0]
    dot = max(-1.0, min(1.0, u1[0] * u2[0]
                        + u1[1] * u2[1]))
    return math.acos(dot), (1.0 if cross > 0
                             else -1.0), u1, u2


def _line_intersect(A, B, C, D):
    """Intersection of line AB with line CD, or
    None when (near-)parallel."""
    ux, uy = B[0] - A[0], B[1] - A[1]
    vx, vy = D[0] - C[0], D[1] - C[1]
    den = ux * vy - uy * vx
    if abs(den) < 1e-12:
        return None
    t = ((C[0] - A[0]) * vy - (C[1] - A[1]) * vx) \
        / den
    return (A[0] + t * ux, A[1] + t * uy)


def merge_spine(spine):
    """A staircase double-kink - two same-sign
    45 deg corners across a short diagonal tread
    (< 3.5 m) - is ONE driven corner (a driver
    turns the wheel once through it). Merge such
    a pair into the single virtual corner where
    the two outer runs' lines meet, so one arc
    can be fitted to it, the bend's treatment.
    Produces: (new spine, merge descriptions)."""
    merges = []
    sp = list(spine)
    changed = True
    while changed:
        changed = False
        for i in range(1, len(sp) - 2):
            B, C = sp[i], sp[i + 1]
            tread = math.hypot(C[0] - B[0],
                               C[1] - B[1])
            if tread >= 3.5:
                continue
            thB, sB, _, _ = _corner_info(sp, i)
            thC, sC, _, _ = _corner_info(sp, i + 1)
            if thB < 0.1 or thC < 0.1 or sB != sC:
                continue
            V = _line_intersect(sp[i - 1], B, C,
                                sp[i + 2])
            if V is None:
                continue
            merges.append(
                f"corners ({B[0]:.1f}, {B[1]:.1f}) "
                f"and ({C[0]:.1f}, {C[1]:.1f}) "
                f"across a {tread:.2f} m tread "
                f"merged into one corner at "
                f"({V[0]:.1f}, {V[1]:.1f})")
            sp = sp[:i] + [V] + sp[i + 2:]
            changed = True
            break
    return sp, merges


def fillet_path(spine, radius):
    """Replaces every spine corner with a circular
    arc tangent to both runs: tangent length
    d = R tan(theta/2) from the corner, the arc's
    centre R from both runs. Where two corners
    share a run, their tangent lengths are scaled
    down together to fit inside it (98%), so a
    corner's effective radius can come out
    smaller than asked - the record prints what
    was fitted. Straights and arcs sampled at
    ~1 m, Run 1's builders. The loop's line is
    kept - the arcs cut inside the staircase
    corners, as the bend's arcs did.
    Produces: (points, fitted [(vertex, R_eff)])."""
    n = len(spine)
    info = {}
    for i in range(1, n - 1):
        theta, s, u1, u2 = _corner_info(spine, i)
        if theta < 1e-9:
            continue
        info[i] = {"theta": theta, "s": s,
                   "u1": u1, "u2": u2,
                   "d": radius
                   * math.tan(theta / 2.0)}
    for _ in range(3):
        for j in range(n - 1):
            seg = math.hypot(
                spine[j + 1][0] - spine[j][0],
                spine[j + 1][1] - spine[j][1])
            used = 0.0
            if j in info:
                used += info[j]["d"]
            if j + 1 in info:
                used += info[j + 1]["d"]
            if used > 0.98 * seg and used > 0:
                f = 0.98 * seg / used
                if j in info:
                    info[j]["d"] *= f
                if j + 1 in info:
                    info[j + 1]["d"] *= f
    out = [spine[0]]
    fitted = []
    for i in range(1, n - 1):
        if i not in info:
            continue
        V = spine[i]
        d = info[i]["d"]
        theta = info[i]["theta"]
        s = info[i]["s"]
        u1, u2 = info[i]["u1"], info[i]["u2"]
        r_eff = d / math.tan(theta / 2.0)
        t1 = (V[0] - d * u1[0], V[1] - d * u1[1])
        t2 = (V[0] + d * u2[0], V[1] + d * u2[1])
        nrm = (-u1[1] * s, u1[0] * s)
        C = (t1[0] + r_eff * nrm[0],
             t1[1] + r_eff * nrm[1])
        fitted.append((V, r_eff))
        out += M.straight_pts(out[-1][0],
                              out[-1][1],
                              t1[0], t1[1])
        a0 = math.atan2(t1[1] - C[1],
                        t1[0] - C[0])
        steps = max(1, int(round(
            r_eff * theta / 1.0)))
        for k in range(1, steps + 1):
            a = a0 + s * theta * k / steps
            out.append((C[0] + r_eff * math.cos(a),
                        C[1] + r_eff * math.sin(a)))
    out += M.straight_pts(out[-1][0], out[-1][1],
                          spine[-1][0], spine[-1][1])
    ded = [out[0]]
    for p in out[1:]:
        if math.hypot(p[0] - ded[-1][0],
                      p[1] - ded[-1][1]) > 1e-9:
            ded.append(p)
    return ded, fitted


# --- the follower (Days 17-18 model) ----------------
# exit-driver-loop's code via run2-comparison,
# unchanged; only the plan it follows is an input.

SPEED = 1.0
STEER_LIMIT = 0.3
MAX_STEPS = 500
STOP_WITHIN = 0.6
PUSH = 0.2


def clamp_angle(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


def _nearest(plan, pos, start_i):
    best_i = start_i
    best_d = None
    for i in range(start_i, len(plan)):
        d = math.hypot(plan[i][0] - pos[0],
                       plan[i][1] - pos[1])
        if best_d is None or d < best_d:
            best_d = d
            best_i = i
    return best_i, best_d


def _dist_to_plan(plan, pos, start_i, look_ahead):
    i, _ = _nearest(plan, pos, start_i)
    target_i = min(i + look_ahead, len(plan) - 1)
    tx, ty = plan[target_i]
    return math.hypot(tx - pos[0], ty - pos[1]), \
        target_i


def _plan_heading(plan, i):
    j = min(i + 1, len(plan) - 1)
    return math.atan2(plan[j][1] - plan[i][1],
                      plan[j][0] - plan[i][0])


def _turn_toward(heading, target):
    diff = clamp_angle(target - heading)
    if diff > STEER_LIMIT:
        diff = STEER_LIMIT
    if diff < -STEER_LIMIT:
        diff = -STEER_LIMIT
    return clamp_angle(heading + diff)


def follow(plan, look_ahead):
    """exit-driver-loop's follower, unchanged.
    Produces: (marks, reached)."""
    pos = plan[0]
    heading = math.pi / 2
    marks = []
    reached = False
    for step in range(MAX_STEPS):
        err, target_i = _dist_to_plan(plan, pos, 0,
                                      look_ahead)
        marks.append({"step": step, "pos": pos,
                      "x": pos[0], "y": pos[1],
                      "err": err, "plan_i": target_i})
        goal = plan[-1]
        if math.hypot(goal[0] - pos[0],
                      goal[1] - pos[1]) <= STOP_WITHIN:
            reached = True
            break
        eff_la = look_ahead
        ni, _ = _nearest(plan, pos, 0)
        if ni + look_ahead < len(plan):
            turn = abs(clamp_angle(
                _plan_heading(plan, ni + look_ahead)
                - _plan_heading(plan, ni)))
            if turn > 0.15:
                eff_la = max(1, look_ahead // 2)
        _, target_i = _dist_to_plan(plan, pos, 0,
                                    eff_la)
        target = plan[target_i]
        want = math.atan2(target[1] - pos[1],
                          target[0] - pos[0])
        heading = _turn_toward(heading, want)
        pos = (pos[0] + SPEED * math.cos(heading),
               pos[1] + SPEED * math.sin(heading)
               + PUSH)
    return marks, reached


def check_tracking(marks):
    """exit-driver-loop's checker, unchanged."""
    if not marks:
        return False, "no marks to check"
    worst = max(m["err"] for m in marks)
    total = sum(m["err"] for m in marks)
    avg = total / len(marks)
    for i in range(1, len(marks)):
        jump = math.hypot(
            marks[i]["x"] - marks[i - 1]["x"],
            marks[i]["y"] - marks[i - 1]["y"])
        if jump > 1.5:
            return False, (f"step {i} jumps "
                           f"{jump:.2f} m - the "
                           f"follower teleported")
    worst2 = max(m["err"] for m in marks)
    avg2 = sum(m["err"] for m in marks) / len(marks)
    if abs(worst - worst2) > 1e-9 \
            or abs(avg - avg2) > 1e-9:
        return False, "the re-added totals do not match"
    return True, (f"worst error {worst:.2f} m and "
                  f"average {avg:.2f} m re-measure "
                  f"the same")


def check_pavement(marks):
    """exit-driver-loop's checker, on the tuned
    layer's grass edge (M.edge_distance)."""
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
                  f"{-d:.2f} m (step "
                  f"{worst[0]['step']})")


def follower_report(plan):
    marks, reached = follow(plan, 2)
    worst = max(marks, key=lambda m: m["err"])
    goal = plan[-1]
    final = math.hypot(goal[0] - marks[-1]["x"],
                       goal[1] - marks[-1]["y"])
    ok_t, msg_t = check_tracking(marks)
    ok_p, msg_p = check_pavement(marks)
    return {"marks": marks, "reached": reached,
            "steps": len(marks),
            "biggest": worst["err"],
            "biggest_step": worst["step"],
            "final": final, "track_ok": ok_t,
            "track_msg": msg_t, "pave_ok": ok_p,
            "pave_msg": msg_p}


# --- judging a continuous (smoothed) path -----------

def judge_continuous(pts):
    heads = M.headings_of(pts)
    length = M.preset_length(pts)
    cost = int(round(10 * length))
    ok, msg = M.check_continuous(pts, length, pts[0],
                                 pts[-1])
    tok, tbad = M.turn_check(heads)
    dok, dbad = M.fold_check(heads)
    fok = M.footprint_check(pts, heads)
    cok = M.combo_check(pts, heads)
    s = corner_scan(pts, heads)
    return {"steps": len(pts) - 1, "length": length,
            "cost": cost, "checker": ok,
            "checker_msg": msg, "turn": tok,
            "fold": dok, "foot": fok, "combo": cok,
            "scan": s, "heads": heads}


def raw_fails_artefact_only(pts, j):
    """True when every first-fail the raw Run 2
    judges report is the named docked-start
    artefact (the tractor's rear off the map edge
    at steps 0-1, the trailer's rear still in the
    dock as it starts to leave)."""
    arcs = M.arc_lengths(pts)
    f = j["foot"][2]
    if f is not None and not is_artefact(
            "tractor", f[0], f[1], arcs):
        return False
    c = j["combo"][8]
    if c is not None:
        payload = c[1]
        if not is_artefact("trailer", payload[0],
                           payload[1], arcs):
            return False
    return True


def cont_clean(j, pts):
    """The success bar on a smoothed path: scan
    clean (no patch, no jog crossing, no real
    grass/hard/outside/curb), combo peak at or
    under the 50 deg working limit, and the raw
    judges failing ONLY on the named artefact."""
    s = j["scan"]
    cok = j["combo"]
    return (j["checker"] and j["turn"] and j["fold"]
            and s["patch_cells"] == 0
            and s["patch_pen"] <= 0.0
            and s["jog_tractor"][0] <= 0.0
            and s["jog_trailer"][0] <= 0.0
            and s["grass"] == 0 and s["hard"] == 0
            and s["outside"] == 0 and s["curb"] == 0
            and cok[2] <= 50.0 and cok[9] == 0
            and cok[10] == 0
            and raw_fails_artefact_only(pts, j))


# --- the picture -------------------------------------

def render_exit(pts, marks, path_png, title_bits):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a", "#e8862e",
        "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT), aspect="equal")
    for gx in range(0, M.YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3,
                   alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3,
                   alpha=0.5)
    T._draw_fence(ax)
    # the gate at its moved-back open position,
    # as drawn in the gate-variants picture
    fx, fy = M.GATE_FOOT
    dx, dy = M.FENCE_DIR
    nx, ny = M.FENCE_N
    p0 = (fx - 0.5 * dx - 0.9 * nx,
          fy - 0.5 * dy - 0.9 * ny)
    p1 = (fx - 9.0 * dx - 0.9 * nx,
          fy - 9.0 * dy - 0.9 * ny)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]],
            color="#1e8449", lw=7,
            solid_capstyle="butt")
    gc = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    ax.annotate("GATE - open, moved back along\n"
                "the fence (not in the path)",
                gc, xytext=(52, 76), fontsize=10,
                color="#1e8449")
    heads = M.headings_of(pts)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    for i in range(0, len(pts), 6):
        T._rect_poly(ax, pts[i][0], pts[i][1],
                     heads[i], M.TRACTOR_LEN,
                     M.TRACTOR_WID, color="#1a5276",
                     lw=0.7, alpha=0.45)
        if t_pts[i] is not None:
            T._rect_poly(ax, t_pts[i][0],
                         t_pts[i][1], t_heads[i],
                         M.TRAILER_LEN, M.TRAILER_WID,
                         color="#7d3c98", lw=0.7,
                         alpha=0.45)
    ax.plot([p[0] for p in pts], [p[1] for p in pts],
            color="#117a65", lw=2.0)
    ax.plot([m["x"] for m in marks],
            [m["y"] for m in marks], ".",
            color="#f39c12", ms=3)
    ax.plot(*M.B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("B7 - the loop starts docked",
                M.B7_PT, xytext=(44, 8), fontsize=10)
    ax.annotate("car-park grass patch - corner\n"
                "now clears it (knob 1)",
                (140, 26), xytext=(96, 14),
                fontsize=10)
    ax.annotate("fence (straight line, as v6)",
                (120, 66), xytext=(128, 71),
                fontsize=10)
    ax.set_title("Run 2 exit loop, fine-tuned "
                 "(knobs only - his path)\n"
                 + title_bits)
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    fig.savefig(path_png, dpi=110,
                bbox_inches="tight")
    plt.close(fig)


# --- the run ------------------------------------------

TRIALS = []


def trial(tag, knob, change, result):
    TRIALS.append((tag, knob, change, result))
    print(f"  [{tag}] {knob}: {change} -> {result}")


def cell_trial(tag, knob, change, wps):
    cells = build_loop(wps)
    r = raw_judges_cells(cells)
    s = corner_scan(r["pts"], r["heads"])
    res = (f"{len(cells) - 1} steps, cost "
           f"{r['cost']}; " + scan_line("scan", s)
           + f"; combo peak {r['combo'][2]:.1f} deg"
           f" at step {r['combo'][3]}")
    trial(tag, knob, change, res)
    return cells, r, s


def main():
    print("=" * 64)
    print("BASELINE - Run 2's loop on the tuned layer")
    cells0, r0, s0 = cell_trial(
        "T0", "baseline", "Run 2 waypoints (FT4), "
        "no knob turned", BASE_WPS)
    print(f"  raw judges: checker {r0['checker']}; "
          f"footprint ok={r0['foot'][0]} first_fail="
          f"{r0['foot'][2]}; combo ok="
          f"{r0['combo'][0]} first_fail="
          f"{r0['combo'][8]} grass="
          f"{r0['combo'][9]} curb={r0['combo'][10]}")
    for veh, i, c, sd in s0["raster"]:
        print(f"  fence-raster contact: {veh} step "
              f"{i} corner ({c[0]:.2f}, {c[1]:.2f})"
              f" - signed distance to the true "
              f"line {sd:+.2f} m" if sd is not None
              else f"  fence-raster contact: {veh} "
              f"step {i} corner ({c[0]:.2f}, "
              f"{c[1]:.2f}) - west of the jog")
    f0 = follower_report(r0["pts"])
    print(f"  follower: reached {f0['reached']}, "
          f"{f0['steps']} steps, biggest error "
          f"{f0['biggest']:.2f} m at step "
          f"{f0['biggest_step']}, final "
          f"{f0['final']:.2f} m; tracking "
          f"{f0['track_ok']}, pavement "
          f"{f0['pave_ok']} ({f0['pave_msg']})")

    print("=" * 64)
    print("KNOB 1 - east-side leg west, 1 m steps")
    k1_variants = [
        ("K1a", [(63, 1), (63, 12), (66, 23),
                 (128, 25), (129, 44), (120, 58),
                 (95, 66)],
         "east waypoint (130, 44) -> (129, 44)"),
        ("K1b", [(63, 1), (63, 12), (66, 23),
                 (127, 25), (129, 44), (120, 58),
                 (95, 66)],
         "the leg as a unit 1 m west: (128, 25) "
         "-> (127, 25) and (130, 44) -> (129, 44)"),
        ("K1c", [(63, 1), (63, 12), (66, 23),
                 (128, 25), (128, 44), (120, 58),
                 (95, 66)],
         "east waypoint (130, 44) -> (128, 44)"),
        ("K1d", [(63, 1), (63, 12), (66, 23),
                 (126, 25), (128, 44), (120, 58),
                 (95, 66)],
         "the leg as a unit 2 m west: (128, 25) "
         "-> (126, 25) and (130, 44) -> (128, 44)"),
    ]
    k1_win = None
    for tag, wps, change in k1_variants:
        cells, r, s = cell_trial(tag, "knob 1",
                                 change, wps)
        if s["patch_cells"] == 0 \
                and s["patch_pen"] <= 0.0 \
                and s["hard"] == 0 \
                and s["outside"] == 0 \
                and s["grass"] == s["grass_past_jog"]:
            k1_win = (tag, wps, cells, r, s)
            print(f"  knob 1 SETTLED at {tag}: the "
                  f"patch corner clears and nothing "
                  f"new appears (the only grass "
                  f"left is past the jog line - "
                  f"knob 2's item, still open as "
                  f"expected)")
            break
    if k1_win is None:
        print("  knob 1 did NOT clear the patch in "
              "the tried range - reporting the best "
              "and stopping, per instructions")
        return 1
    _, wps1, cells1, r1, s1 = k1_win

    print("=" * 64)
    print("KNOB 2 - the gate-road approach")
    def with_approach(turn, gate):
        wps = list(wps1)
        wps[5] = turn
        wps[6] = gate
        return wps
    k2_variants = [
        ("K2a", (120, 57), (95, 66),
         "turn point (120, 58) -> (120, 57)"),
        ("K2b", (120, 56), (95, 66),
         "turn point (120, 58) -> (120, 56)"),
        ("K2c", (120, 56), (95, 65),
         "turn point (120, 56) and the gate end "
         "(95, 66) -> (95, 65)"),
        ("K2d", (120, 55), (95, 65),
         "turn point (120, 55), gate end (95, 65)"),
        ("K2e", (118, 56), (95, 65),
         "turn point west and south: (118, 56), "
         "gate end (95, 65)"),
        ("K2f", (120, 54), (95, 65),
         "turn point (120, 54), gate end (95, 65)"),
    ]
    k2_win = None
    for tag, turn, gate, change in k2_variants:
        wps = with_approach(turn, gate)
        cells, r, s = cell_trial(tag, "knob 2",
                                 change, wps)
        if s["jog_tractor"][0] <= 0.0 \
                and s["jog_trailer"][0] <= 0.0 \
                and s["patch_cells"] == 0 \
                and s["grass"] == 0 \
                and s["hard"] == 0 \
                and s["outside"] == 0:
            k2_win = (tag, wps, cells, r, s)
            print(f"  knob 2 SETTLED at {tag}: no "
                  f"corner crosses the true jog "
                  f"line, patch still clear")
            break
    if k2_win is None:
        print("  knob 2 did NOT clear the jog "
              "crossing in the tried range - "
              "reporting the best and stopping")
        return 1
    _, wps2, cells2, r2, s2 = k2_win
    print(f"  cell path after knobs 1-2: "
          f"{len(cells2) - 1} steps, cost "
          f"{r2['cost']} (Run 2: 142 / 1520)")

    print("=" * 64)
    print("KNOB 3 - smooth the staircase corners")
    spine = spine_from_cells(cells2)
    print(f"  spine vertices: {len(spine)}")
    merged, merges = merge_spine(spine)
    for mg in merges:
        print(f"  merge: {mg}")
    print(f"  merged spine vertices: {len(merged)}")
    best = None
    families = [("K3F", spine,
                 "plain spine, one fillet per "
                 "staircase corner",
                 (3.0, 5.0, 8.0)),
                ("K3M", merged,
                 "double-kinks merged into single "
                 "corners first, then fillets",
                 (4.0, 6.0, 8.0))]
    for fam, sp, fam_desc, radii in families:
        if best is not None:
            break
        for R in radii:
            pts, fitted = fillet_path(sp, R)
            j = judge_continuous(pts)
            s = j["scan"]
            res = (f"{j['steps']} points-steps, "
                   f"{j['length']:.2f} m, cost "
                   f"{j['cost']}; combo peak "
                   f"{j['combo'][2]:.1f} deg at "
                   f"step {j['combo'][3]}; "
                   + scan_line("scan", s)
                   + f"; checker {j['checker']}, "
                   f"turn {j['turn']}, fold "
                   f"{j['fold']}")
            trial(f"{fam}-R{R:.0f}", "knob 3",
                  f"{fam_desc}; fillet radius "
                  f"{R:.0f} m asked", res)
            ok = cont_clean(j, pts)
            print(f"    clean (success bar): {ok};"
                  f" raw footprint first_fail="
                  f"{j['foot'][2]}, raw combo "
                  f"first_fail={j['combo'][8]}")
            if ok:
                best = (f"{fam}-R{R:.0f}", R, pts, j,
                        fitted)
                break
    if best is None:
        print("  knob 3: no build in the tried "
              "families meets the full success bar "
              "- reporting the best measured and "
              "stopping, per instructions")
        return 1
    famtag, R, pts, j, fitted = best
    print(f"  knob 3 SETTLED at {famtag} "
          f"(radius {R:.0f} m asked; fitted radii: "
          + ", ".join(f"({v[0]:.0f}, {v[1]:.0f}) "
                      f"R {r:.1f}"
                      for v, r in fitted) + ")")

    print("=" * 64)
    print("FINAL - the tuned exit loop")
    print(f"  waypoints: {wps2}")
    print(f"  smoothed: {j['steps']} steps, "
          f"{j['length']:.2f} m, cost {j['cost']} "
          f"(continuous pricing, 10/m) vs Run 2's "
          f"142 steps / cost 1520 (grid pricing)")
    print(f"  combo peak {j['combo'][2]:.1f} deg "
          f"(was 79.0); jog clearance: tractor "
          f"{-j['scan']['jog_tractor'][0]:.2f} m, "
          f"trailer {-j['scan']['jog_trailer'][0]:.2f}"
          f" m; patch clearance: deepest reach "
          f"{j['scan']['patch_pen']:.2f} m (0 = "
          f"never inside)")
    print(f"  artefact contacts (named, at the "
          f"docked start): "
          f"{len(j['scan']['artefact'])}")
    for a in j["scan"]["artefact"][:8]:
        print(f"    artefact: {a[0]} step {a[1]} "
              f"{a[2]} at ({a[3][0]:.2f}, "
              f"{a[3][1]:.2f})")
    f = follower_report(pts)
    print(f"  follower: reached {f['reached']}, "
          f"{f['steps']} steps, biggest error "
          f"{f['biggest']:.2f} m at step "
          f"{f['biggest_step']} (Run 2: 3.77 m), "
          f"final {f['final']:.2f} m (Run 2: "
          f"0.21 m); tracking {f['track_ok']}, "
          f"pavement {f['pave_ok']} "
          f"({f['pave_msg']})")
    png = os.path.join(HERE,
                       "run2-tuned-exit-nov13.png")
    render_exit(
        pts, f["marks"], png,
        f"{j['steps']} steps, cost {j['cost']}, "
        f"combo peak {j['combo'][2]:.1f} deg - "
        f"patch clear, jog line never crossed, "
        f"follower reaches the gate")
    print(f"  picture: {png}")
    print("=" * 64)
    print("TRIAL TABLE (for the addendum)")
    for t in TRIALS:
        print("  | " + " | ".join(str(x) for x in t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
