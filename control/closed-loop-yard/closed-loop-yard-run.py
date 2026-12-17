# ===== cell 1 =====
import sys

import matplotlib
import numpy

print("python:    ", sys.version.split()[0])
print("numpy:     ", numpy.__version__)
print("matplotlib:", matplotlib.__version__)

# CPU IS FINE HERE - say it loud, because the house notebooks
# usually gate on a GPU. This build is a few thousand steps of
# arithmetic; there is nothing to train and no GPU gate. If
# numpy or matplotlib failed to import above, Run all has
# already stopped - that is the gate working.
def _version_tuple(v):
    return tuple(int(part) for part in v.split(".")[:2])

assert _version_tuple(numpy.__version__) >= (1, 24), \
    "numpy too old - stop here"
print("ENVIRONMENT GATE PASSED (CPU runtime is fine)")


# ===== cell 3 =====
import heapq
import os
import time

import numpy as np

BASE = r"C:\content\closed_loop_yard"
os.makedirs(BASE, exist_ok=True)

CELL_M = 1.25          # metres per cell
GRID_W, GRID_H = 30, 20

# ---- The sprint planner, carried from Days 15-16 ----
# (constants + nine functions, byte-for-byte; see §1)

HALF_LENGTH = 2.0
HALF_WIDTH = 1.0
TURN_COST = 2

# Which way is which: east is right, north is up the page.
DELTA = {
    "east": (1, 0),
    "north": (0, 1),
    "west": (-1, 0),
    "south": (0, -1),
}
FACINGS = ["east", "north", "west", "south"]
# Turning left is anti-clockwise: east -> north -> west
# -> south -> east. Turning right is the reverse.
LEFT = {
    "east": "north",
    "north": "west",
    "west": "south",
    "south": "east",
}
RIGHT = {
    "east": "south",
    "south": "west",
    "west": "north",
    "north": "east",
}


def make_grid(width, height):
    """Takes in: width and height in cells. Does: builds an empty grid.
    Produces: a grid where every cell is 0 (free)."""
    return [[0 for _ in range(width)] for _ in range(height)]


def add_obstacle(grid, x, y):
    """Takes in: the grid and one cell (x, y). Does: marks that cell blocked.
    Produces: nothing returned - it changes the grid in place."""
    height = len(grid)
    width = len(grid[0])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(
            f"Obstacle ({x}, {y}) is outside the "
            f"{width} x {height} yard."
        )
    grid[y][x] = 1


def rectangle_at(x, y, facing):
    """Takes in: a centre cell (x, y) and a facing.
    Does: works out the rectangle's edges from the cell's
    middle. East and west: length left-right. North and
    south: length up-down.
    Produces: (left, right, bottom, top) of the rectangle."""
    cx = x + 0.5
    cy = y + 0.5
    if facing in ("east", "west"):
        hx, hy = HALF_LENGTH, HALF_WIDTH
    elif facing in ("north", "south"):
        hx, hy = HALF_WIDTH, HALF_LENGTH
    else:
        raise ValueError(
            "facing must be east, north, west or south"
        )
    return (cx - hx, cx + hx, cy - hy, cy + hy)


def rectangle_fits(grid, x, y, facing):
    """Takes in: the grid, a centre cell, and a facing.
    Does: checks the whole rectangle stays inside the yard
    and does not touch or overlap any obstacle square.
    Produces: (True, 'OK') or (False, reason)."""
    height = len(grid)
    width = len(grid[0])
    left, right, bottom, top = rectangle_at(x, y, facing)
    if left < 0:
        return False, f"sticks out of the left edge by {-left:.1f}"
    if right > width:
        return False, f"sticks out of the right edge by {right - width:.1f}"
    if bottom < 0:
        return False, f"sticks out of the bottom edge by {-bottom:.1f}"
    if top > height:
        return False, f"sticks out of the top edge by {top - height:.1f}"
    for oy in range(height):
        for ox in range(width):
            if grid[oy][ox] != 1:
                continue
            if (right >= ox and left <= ox + 1
                    and top >= oy and bottom <= oy + 1):
                return False, f"touches obstacle {(ox, oy)}"
    return True, "OK - whole rectangle fits"


def place_vehicle(grid, x, y, facing, name):
    """Takes in: the grid, a cell, a facing, and a name.
    Does: checks the whole truck fits there, facing that way.
    Produces: the (x, y, facing) state, once it has passed.
    Raises a plain error if the truck does not fit."""
    if facing not in FACINGS:
        raise ValueError(
            f"{name} facing must be east, north, "
            "west or south."
        )
    ok, reason = rectangle_fits(grid, x, y, facing)
    if not ok:
        raise ValueError(
            f"{name} {(x, y, facing)} does not fit: {reason}. "
            "Move it or turn it."
        )
    return (x, y, facing)


def turn_end(state, turn):
    """Takes in: a state and a turn ('left' or 'right').
    Does: works out the turn. The truck drives through the
    cell straight ahead and lands in the diagonal cell,
    facing the new way.
    Produces: (end state, ahead cell, diagonal cell)."""
    x, y, facing = state
    dx, dy = DELTA[facing]
    ahead = (x + dx, y + dy)
    new_facing = LEFT[facing] if turn == "left" else RIGHT[facing]
    lx, ly = DELTA[new_facing]
    end = (x + dx + lx, y + dy + ly, new_facing)
    return end, ahead, end[:2]


def heuristic(a, b):
    """Takes in: two states. Does: counts the steps between
    their cells going only up/down/left/right, ignoring
    obstacles and facing.
    Produces: that count (the Manhattan distance)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar_turning(grid, start, goal):
    """Takes in: the grid, a start state and a goal state.
    Does: searches the waiting list lowest-total-guess first
    until it checks the goal state. Each step is forward,
    turn left, or turn right. Every new state is checked
    with the whole rectangle, facing that way.
    Produces: (route, cost) - the route as a list of states,
    and its total cost. Produces (None, None) if no route.
    Raises a plain error if start or goal does not fit."""
    start = place_vehicle(
        grid, start[0], start[1], start[2], "start"
    )
    goal = place_vehicle(
        grid, goal[0], goal[1], goal[2], "goal"
    )

    open_list = []  # (f, tie-breaker, state)
    counter = 0
    heapq.heappush(open_list, (heuristic(start, goal), 0, start))
    came_from = {start: None}
    g_score = {start: 0}
    closed = set()

    while open_list:
        f, _, current = heapq.heappop(open_list)
        if current in closed:
            continue
        closed.add(current)
        if current == goal:
            route = []
            while current is not None:
                route.append(current)
                current = came_from[current]
            route.reverse()
            return route, g_score[goal]
        moves = []
        dx, dy = DELTA[current[2]]
        fwd = (current[0] + dx, current[1] + dy, current[2])
        moves.append((fwd, 1, None))
        for turn in ("left", "right"):
            end, ahead, _ = turn_end(current, turn)
            moves.append((end, TURN_COST, (ahead, turn)))
        for nxt, cost, turn_info in moves:
            if not (0 <= nxt[0] < len(grid[0])):
                continue
            if not (0 <= nxt[1] < len(grid)):
                continue
            if turn_info is None:
                ok, _ = rectangle_fits(
                    grid, nxt[0], nxt[1], nxt[2])
                if not ok:
                    continue
            else:
                ahead, turn = turn_info
                ok_a, _ = rectangle_fits(
                    grid, ahead[0], ahead[1], current[2])
                ok_e, _ = rectangle_fits(
                    grid, nxt[0], nxt[1], nxt[2])
                if not (ok_a and ok_e):
                    continue
            new_g = g_score[current] + cost
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + heuristic(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None


def check_turn_route(grid, route, start, goal):
    """Takes in: the grid, a route, a start state, a goal state.
    Does: checks every state fits, and every step is a legal
    forward or turn move, with the turn's swept cells clear.
    Produces: (True, 'OK') or (False, reason)."""
    if not route:
        return False, "no route to check"
    if route[0] != start:
        return False, f"starts at {route[0]}, not {start}"
    if route[-1] != goal:
        return False, f"ends at {route[-1]}, not {goal}"
    for i, (x, y, facing) in enumerate(route):
        ok, reason = rectangle_fits(grid, x, y, facing)
        if not ok:
            return False, f"step {i} at {(x, y, facing)}: {reason}"
        if i == 0:
            continue
        px, py, pfacing = route[i - 1]
        dx, dy = DELTA[pfacing]
        if (x, y, facing) == (px + dx, py + dy, pfacing):
            continue  # Forward move: legal.
        legal_turn = False
        for turn in ("left", "right"):
            end, ahead, _ = turn_end(route[i - 1], turn)
            if (x, y, facing) == end:
                legal_turn = True
                ok_a, reason_a = rectangle_fits(
                    grid, ahead[0], ahead[1], pfacing)
                if not ok_a:
                    return False, (
                        f"step {i} turn: ahead cell {ahead} "
                        f"does not fit: {reason_a}"
                    )
                break
        if not legal_turn:
            return False, (
                f"step {i} at {(x, y, facing)} is not a legal "
                f"move from {(px, py, pfacing)}"
            )
    return True, "OK - every step is a legal forward or turn"

# ---- Yard A ----
grid = make_grid(GRID_W, GRID_H)
WALL_CELLS = []
for y in range(GRID_H):
    if y not in (2, 3, 4):            # the gap: rows 2, 3, 4
        add_obstacle(grid, 14, y)
        WALL_CELLS.append((14, y))
GRASS_CELLS = []
for x in list(range(15, 22)) + list(range(27, 30)):
    for y in range(5, GRID_H):        # grass NE; strip x=22..26 paved
        add_obstacle(grid, x, y)
        GRASS_CELLS.append((x, y))

START = (3, 3, "east")
GOAL = (24, 16, "north")

_t0 = time.perf_counter()
route, plan_cost = astar_turning(grid, START, GOAL)
T_PLAN = time.perf_counter() - _t0
assert route is not None, "planner found no route - stop here"
plan_ok, plan_msg = check_turn_route(grid, route, START, GOAL)
turns = sum(1 for a, b in zip(route, route[1:]) if a[2] != b[2])
print(f"route found: {len(route)} states, {len(route) - 1} moves, "
      f"cost {plan_cost}, turns {turns}", flush=True)
print(f"plan checker: {'PASS' if plan_ok else 'FAIL'} - {plan_msg}",
      flush=True)
print(f"plan time: {T_PLAN:.3f} s", flush=True)


# ===== cell 5 =====
# ---- The reference path: plan legs, corners rounded ----
DIRS = {"east": (1.0, 0.0), "north": (0.0, 1.0),
        "west": (-1.0, 0.0), "south": (0.0, -1.0)}
R_REF = 6.0            # m - corner radius handed to the controller


def build_reference(route, R):
    """Takes in: the planner's route (states with facings) and
    a corner radius. Does: compresses the route into straight
    legs (one per run of one facing), finds each corner as the
    intersection of two leg lines, and lays out a dense path -
    straights sampled every ~0.1 m, corners replaced by tangent
    arcs of radius R. Every sample is flagged straight or turn.
    Produces: (samples, corners) - samples are (x, y, is_turn)
    in metres, in cell-centre coordinates."""
    pts = [((x + 0.5) * CELL_M, (y + 0.5) * CELL_M)
           for (x, y, f) in route]
    facings = [f for (x, y, f) in route]
    runs = []
    start = 0
    for i in range(1, len(facings) + 1):
        if i == len(facings) or facings[i] != facings[start]:
            runs.append((start, facings[start]))
            start = i
    legs = [(np.array(pts[a]), np.array(DIRS[f]))
            for (a, f) in runs]
    corners = []
    for k in range(len(legs) - 1):
        P1, d1 = legs[k]
        P2, d2 = legs[k + 1]
        M = np.column_stack([d1, -d2])
        s, _t = np.linalg.solve(M, P2 - P1)
        corners.append(P1 + s * d1)
    samples = []

    def push(p, turn):
        if (not samples or abs(p[0] - samples[-1][0]) > 1e-9
                or abs(p[1] - samples[-1][1]) > 1e-9):
            samples.append((float(p[0]), float(p[1]), turn))

    def add_line(p, q, turn):
        n = max(2, int(np.linalg.norm(q - p) / 0.1) + 1)
        for tt in np.linspace(0, 1, n):
            push(p + tt * (q - p), turn)

    cur = np.array(pts[0])
    for k, C in enumerate(corners):
        d_in = legs[k][1]
        d_out = legs[k + 1][1]
        T1 = C - R * d_in
        T2 = C + R * d_out
        O = T1 + R * d_out           # arc centre
        add_line(cur, T1, False)
        a1 = np.arctan2(*( (T1 - O)[::-1] ))
        a2 = np.arctan2(*( (T2 - O)[::-1] ))
        cross = d_in[0] * d_out[1] - d_in[1] * d_out[0]
        if cross > 0:                # left turn: angle grows
            while a2 < a1:
                a2 += 2 * np.pi
        else:                        # right turn: angle shrinks
            while a2 > a1:
                a2 -= 2 * np.pi
        n = max(2, int(R * abs(a2 - a1) / 0.1) + 1)
        for tt in np.linspace(0, 1, n):
            a = a1 + tt * (a2 - a1)
            push(O + R * np.array([np.cos(a), np.sin(a)]), True)
        cur = T2
    add_line(cur, np.array(pts[-1]), False)
    return samples, corners


_t0 = time.perf_counter()
ref_samples, corners = build_reference(route, R_REF)
T_REF = time.perf_counter() - _t0
REF = np.array([(s[0], s[1]) for s in ref_samples])
REF_TURN = np.array([s[2] for s in ref_samples])
SEG_TURN = REF_TURN[:-1] | REF_TURN[1:]
ref_len = float(np.linalg.norm(np.diff(REF, axis=0), axis=1).sum())
PLAN_POLY = [tuple(REF[0])] + [tuple(c) for c in corners] \
    + [tuple(REF[-1])]
print(f"reference: {len(REF)} samples, {ref_len:.2f} m long, "
      f"{int(SEG_TURN.sum())} turn segments", flush=True)
print(f"corner at ({corners[0][0]:.3f}, {corners[0][1]:.3f}) m; "
      f"reference build time: {T_REF:.3f} s", flush=True)


# ===== cell 7 =====
# ---- Plant + controller (the PID build's form) ----
DT = 0.05            # s - controller step
SPEED = 2.0          # m/s - fixed yard speed; no slowing for turns
WHEELBASE = 3.1      # m
MAX_STEER = 0.60     # rad - steering clip, both ways
STEER_BIAS = 0.015   # rad - planted, in the plant only
INTEGRAL_CLIP = 30.0
T_MAX = 40.0         # s - hard stop
CORRIDOR_HALF = 2.5  # m - |error| corridor around the reference
HALF_LEN_M = 2.5     # footprint: 5.0 m x 2.5 m (4 x 2 cells)
HALF_WID_M = 1.25

_A = REF[:-1]
_B = REF[1:]
_AB = _B - _A
_L2 = (_AB ** 2).sum(axis=1)


def nearest(px, py):
    """Takes in: a position. Does: projects it onto every
    reference segment and keeps the closest point.
    Produces: (signed error in metres - positive = left of
    travel, segment index). The Days 17-18 measure, grown
    a sign."""
    P = np.array([px, py])
    t = np.clip(((P - _A) * _AB).sum(axis=1) / _L2, 0, 1)
    Q = _A + t[:, None] * _AB
    d = np.linalg.norm(P - Q, axis=1)
    i = int(np.argmin(d))
    seg = _AB[i] / np.sqrt(_L2[i])
    cross = seg[0] * (P[1] - Q[i][1]) - seg[1] * (P[0] - Q[i][0])
    return float(d[i] * (1 if cross >= 0 else -1)), i


def footprint_violations(x, y, heading):
    """Takes in: a pose. Does: samples the footprint
    rectangle (centre + four corners) against the yard -
    a sample outside the yard or inside a blocked cell
    (wall or grass) is a violation. A sampling check,
    stated as such - not a full polygon-overlap test.
    Produces: the number of violating sample points."""
    pts = [(x, y)]
    for s1 in (HALF_LEN_M, -HALF_LEN_M):
        for s2 in (HALF_WID_M, -HALF_WID_M):
            pts.append((x + s1 * np.cos(heading)
                        - s2 * np.sin(heading),
                        y + s1 * np.sin(heading)
                        + s2 * np.cos(heading)))
    bad = 0
    for (px, py) in pts:
        cx, cy = int(px // CELL_M), int(py // CELL_M)
        if not (0 <= cx < GRID_W and 0 <= cy < GRID_H):
            bad += 1
        elif grid[cy][cx] == 1:
            bad += 1
    return bad


def dist_to_plan(px, py):
    """Takes in: a position. Does: measures the distance to
    the planner's RAW path (the corner line, no rounding).
    Produces: that distance in metres."""
    best = None
    for i in range(len(PLAN_POLY) - 1):
        ax, ay = PLAN_POLY[i]
        bx, by = PLAN_POLY[i + 1]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        d = float(np.hypot(px - (ax + t * dx), py - (ay + t * dy)))
        if best is None or d < best:
            best = d
    return best


def simulate(kp, ki, kd, label):
    """Takes in: one PID setting and a name. Does: drives the
    vehicle along the reference under that setting, logging
    every step. Stops when the vehicle reaches the goal point
    or the time cap. Produces: a dict of arrays + measures -
    the same three headline measures as the PID build (RMSE,
    max |error|, tail over the last 5 s), split by segment,
    plus corridor and footprint counts."""
    x, y = float(REF[0][0]), float(REF[0][1])
    heading = 0.0
    integral = 0.0
    prev_error = None
    log = {"t": [0.0], "x": [x], "y": [y], "heading": [heading],
           "steer": [0.0], "error": [0.0], "turn": [False]}
    viol_steps = 0
    arrived = False
    steps = int(T_MAX / DT)
    for k in range(steps):
        error, _i = nearest(x, y)
        integral += error * DT
        integral = float(np.clip(integral,
                                 -INTEGRAL_CLIP, INTEGRAL_CLIP))
        deriv = (0.0 if prev_error is None
                 else (error - prev_error) / DT)
        prev_error = error
        # The one place the sign lives (the PID build's line):
        # error positive means the vehicle is left of the path,
        # so the steering must be negative (back toward it).
        steer = -(kp * error + ki * integral + kd * deriv)
        steer = float(np.clip(steer, -MAX_STEER, MAX_STEER))
        heading += (SPEED / WHEELBASE
                    * np.tan(steer + STEER_BIAS) * DT)
        x += SPEED * np.cos(heading) * DT
        y += SPEED * np.sin(heading) * DT
        e2, i2 = nearest(x, y)
        if footprint_violations(x, y, heading) > 0:
            viol_steps += 1
        log["t"].append((k + 1) * DT)
        log["x"].append(float(x))
        log["y"].append(float(y))
        log["heading"].append(float(heading))
        log["steer"].append(steer)
        log["error"].append(e2)
        log["turn"].append(bool(SEG_TURN[min(i2, len(SEG_TURN) - 1)]))
        if (k + 1) % 200 == 0:
            print(f"  {label}: step {k + 1}, t={log['t'][-1]:.1f} s, "
                  f"error {e2:+.3f} m", flush=True)
        if (i2 >= len(REF) - 2
                and np.hypot(x - REF[-1][0], y - REF[-1][1]) < 0.5):
            arrived = True
            break
    errs = np.array(log["error"][1:])
    segs = np.array(log["turn"][1:])
    plan_errs = np.array([dist_to_plan(px, py) for px, py
                          in zip(log["x"][1:], log["y"][1:])])
    tail_n = min(len(errs), int(5.0 / DT))

    def rmse(v):
        return float(np.sqrt((v ** 2).mean())) if len(v) else float("nan")

    out = dict(log)
    out.update({
        "label": label, "kp": kp, "ki": ki, "kd": kd,
        "steps": len(errs), "arrived": arrived,
        "rmse": rmse(errs),
        "worst": float(np.abs(errs).max()),
        "worst_in_turn": bool(segs[int(np.argmax(np.abs(errs)))]),
        "tail": float(np.abs(errs[-tail_n:]).mean()),
        "straight_rmse": rmse(errs[~segs]),
        "turn_rmse": rmse(errs[segs]),
        "max_abs": float(np.abs(errs).max()),
        "viol_steps": viol_steps,
        "final_error": float(errs[-1]),
        "goal_dist": float(np.hypot(log["x"][-1] - REF[-1][0],
                                    log["y"][-1] - REF[-1][1])),
        "plan_rmse": rmse(plan_errs),
        "plan_worst": float(plan_errs.max()),
    })
    print(f"{label}: steps {out['steps']}, arrived {arrived}, "
          f"RMSE {out['rmse']:.4f} m, worst {out['worst']:.4f} m, "
          f"tail {out['tail']:.4f} m, footprint-violating steps "
          f"{viol_steps}", flush=True)
    return out


print("ARM 1 - carried gains (Kp=0.08, Ki=0.01, Kd=0.08):",
      flush=True)
_t0 = time.perf_counter()
ARM1 = simulate(0.08, 0.01, 0.08, "arm1")
T_ARM1 = time.perf_counter() - _t0
print("ARM 2 - re-tuned gains (Kp=1.00, Ki=0.05, Kd=1.00):",
      flush=True)
_t0 = time.perf_counter()
ARM2 = simulate(1.00, 0.05, 1.00, "arm2")
T_ARM2 = time.perf_counter() - _t0
print(f"arm times: arm1 {T_ARM1:.2f} s, arm2 {T_ARM2:.2f} s",
      flush=True)


# ===== cell 9 =====
def grade(cid, held, detail):
    print(f"{cid}: {'HELD' if held else 'MISSED'} - {detail}",
          flush=True)
    return {"id": cid, "held": bool(held), "detail": detail}


print(f"{'measure':28} {'arm 1 (carried)':>16} {'arm 2 (re-tuned)':>16}")
for key, name in [("rmse", "overall RMSE (m)"),
                  ("straight_rmse", "straight RMSE (m)"),
                  ("turn_rmse", "turn RMSE (m)"),
                  ("worst", "worst |error| (m)"),
                  ("tail", "tail, last 5 s (m)"),
                  ("plan_rmse", "vs raw plan RMSE (m)"),
                  ("plan_worst", "vs raw plan worst (m)")]:
    print(f"{name:28} {ARM1[key]:16.4f} {ARM2[key]:16.4f}")
print(f"{'footprint-violating steps':28} {ARM1['viol_steps']:16d} "
      f"{ARM2['viol_steps']:16d}")
print(f"{'arrived':28} {str(ARM1['arrived']):>16} "
      f"{str(ARM2['arrived']):>16}")
print()
GRADES = []
GRADES.append(grade("C1", plan_ok and plan_cost == 34 and turns == 1,
                    f"cost {plan_cost}, turns {turns}, checker "
                    f"{'PASS' if plan_ok else 'FAIL'}"))
GRADES.append(grade("C2", (not ARM1["arrived"]) and ARM1["rmse"] >= 1.5
                    and ARM1["worst"] >= 3.0 and ARM1["viol_steps"] >= 100,
                    f"arm1 RMSE {ARM1['rmse']:.3f}, worst "
                    f"{ARM1['worst']:.3f}, violations "
                    f"{ARM1['viol_steps']}, arrived {ARM1['arrived']}"))
GRADES.append(grade("C3", ARM2["straight_rmse"] <= 0.20,
                    f"arm2 straight RMSE {ARM2['straight_rmse']:.4f} m"))
GRADES.append(grade("C4", 0.25 <= ARM2["turn_rmse"] <= 0.60
                    and ARM2["worst_in_turn"] and ARM2["worst"] <= 0.75,
                    f"arm2 turn RMSE {ARM2['turn_rmse']:.4f} m, worst "
                    f"{ARM2['worst']:.4f} m in turn: "
                    f"{ARM2['worst_in_turn']}"))
GRADES.append(grade("C5", ARM2["rmse"] <= 0.30,
                    f"arm2 overall RMSE {ARM2['rmse']:.4f} m"))
GRADES.append(grade("C6", ARM2["tail"] <= 0.20
                    and ARM1["tail"] >= 5 * ARM2["tail"],
                    f"arm2 tail {ARM2['tail']:.4f} m, arm1 tail "
                    f"{ARM1['tail']:.4f} m "
                    f"({ARM1['tail'] / ARM2['tail']:.1f}x)"))
GRADES.append(grade("C7", ARM2["max_abs"] <= CORRIDOR_HALF
                    and ARM2["viol_steps"] == 0,
                    f"arm2 max |error| {ARM2['max_abs']:.4f} m, "
                    f"violations {ARM2['viol_steps']}"))
GRADES.append(grade("C8", ARM2["arrived"] and ARM2["goal_dist"] <= 1.0
                    and abs(ARM2["final_error"]) <= 0.25,
                    f"arm2 goal distance {ARM2['goal_dist']:.4f} m, "
                    f"final error {ARM2['final_error']:+.4f} m"))
GRADES.append(grade("C9", 0.20 <= ARM2["plan_rmse"] <= 0.50
                    and 1.0 <= ARM2["plan_worst"] <= 2.0,
                    f"arm2 vs raw plan: RMSE {ARM2['plan_rmse']:.4f} m, "
                    f"worst {ARM2['plan_worst']:.4f} m"))


# ===== cell 11 =====
def signed_error_independent(px, py):
    """The checker's own measure: plain-Python projection
    onto the reference segments. Written separately from
    nearest() on purpose - two implementations, one answer."""
    best_d = None
    best_e = None
    for i in range(len(REF) - 1):
        ax, ay = REF[i]
        bx, by = REF[i + 1]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        cx, cy = ax + t * dx, ay + t * dy
        d = float(np.hypot(px - cx, py - cy))
        if best_d is None or d < best_d:
            best_d = d
            seg_len = np.sqrt(L2)
            cross = (dx * (py - cy) - dy * (px - cx)) / seg_len
            best_e = d if cross >= 0 else -d
    return best_e


def remeasure(xs, ys):
    es = np.array([signed_error_independent(px, py)
                   for px, py in zip(xs, ys)])[1:]
    tail_n = min(len(es), int(5.0 / DT))
    return (float(np.sqrt((es ** 2).mean())),
            float(np.abs(es).max()),
            float(np.abs(es[-tail_n:]).mean()))


r2 = remeasure(ARM2["x"], ARM2["y"])
ok_check = (abs(r2[0] - ARM2["rmse"]) <= 0.01
            and abs(r2[1] - ARM2["worst"]) <= 0.01
            and abs(r2[2] - ARM2["tail"]) <= 0.01)
print(f"checker re-measure (arm 2): RMSE {r2[0]:.4f} vs reported "
      f"{ARM2['rmse']:.4f}; worst {r2[1]:.4f} vs {ARM2['worst']:.4f}; "
      f"tail {r2[2]:.4f} vs {ARM2['tail']:.4f}", flush=True)
print(f"tracking check: {'PASS' if ok_check else 'FAIL'}", flush=True)

xs = list(ARM2["x"])
ys = list(ARM2["y"])
ys[200] += 1.0     # the doctored step: a metre that never happened
r3 = remeasure(xs, ys)
ok_fake = abs(r3[0] - ARM2["rmse"]) > 0.01 or abs(r3[1] - ARM2["worst"]) > 0.01
print(f"doctored trajectory: re-measured RMSE {r3[0]:.4f}, worst "
      f"{r3[1]:.4f} - checker {'CATCHES it' if ok_fake else 'MISSES it'} "
      f"(expect CATCHES)", flush=True)


# ===== cell 13 =====
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.patches import Rectangle as MplRectangle

fig, ax = plt.subplots(figsize=(11, 8))
for (cx, cy) in WALL_CELLS:
    ax.add_patch(MplRectangle((cx * CELL_M, cy * CELL_M),
                              CELL_M, CELL_M, facecolor="black"))
for (cx, cy) in GRASS_CELLS:
    ax.add_patch(MplRectangle((cx * CELL_M, cy * CELL_M),
                              CELL_M, CELL_M, facecolor="green",
                              alpha=0.35))
poly = np.array(PLAN_POLY)
ax.plot(poly[:, 0], poly[:, 1], "b--", linewidth=1.2,
        label="plan (raw corner line)")
ax.plot(REF[:, 0], REF[:, 1], "b-", linewidth=1.6,
        label="reference (corner rounded, R=6.0 m)")
ax.plot(ARM1["x"], ARM1["y"], "r-", linewidth=0.8, alpha=0.55,
        label="arm 1 driven (carried gains)")
ax.plot(ARM2["x"], ARM2["y"], "r-", linewidth=1.8,
        label="arm 2 driven (re-tuned gains)")


def truck(ax, x, y, heading):
    c, s = np.cos(heading), np.sin(heading)
    corners = []
    for s1 in (HALF_LEN_M, -HALF_LEN_M):
        for s2 in (HALF_WID_M, -HALF_WID_M):
            corners.append((x + s1 * c - s2 * s,
                            y + s1 * s + s2 * c))
    order = [0, 1, 3, 2]
    ax.add_patch(MplPolygon([corners[i] for i in order],
                            closed=True, facecolor="orange",
                            edgecolor="darkorange", linewidth=1.5,
                            alpha=0.55))


truck(ax, ARM2["x"][0], ARM2["y"][0], ARM2["heading"][0])
first_turn = next(i for i, f in enumerate(ARM2["turn"]) if f)
truck(ax, ARM2["x"][first_turn], ARM2["y"][first_turn],
      ARM2["heading"][first_turn])
truck(ax, ARM2["x"][-1], ARM2["y"][-1], ARM2["heading"][-1])
ax.plot(REF[0][0], REF[0][1], "go", label="start")
ax.plot(REF[-1][0], REF[-1][1], "r*", markersize=14, label="goal")
ax.set_xlim(0, GRID_W * CELL_M)
ax.set_ylim(0, GRID_H * CELL_M)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_title("Yard A - plan vs reference vs driven "
             "(orange = the truck, arm 2)")
ax.legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(BASE, "yard_map.png"), dpi=110)
plt.close(fig)
print("saved yard_map.png", flush=True)

fig, ax = plt.subplots(figsize=(11, 4.5))
t2 = np.array(ARM2["t"][1:])
e2 = np.array(ARM2["error"][1:])
tn = np.array(ARM2["turn"][1:])
ax.plot(t2, e2, "r-", linewidth=1.2)
ax.axhline(CORRIDOR_HALF, color="k", linestyle="--", linewidth=1)
ax.axhline(-CORRIDOR_HALF, color="k", linestyle="--", linewidth=1)
ax.axhline(0, color="k", linewidth=0.6)
in_turn = False
for i in range(len(t2)):
    if tn[i] and not in_turn:
        start_t = t2[i]
        in_turn = True
    if in_turn and (not tn[i] or i == len(t2) - 1):
        ax.axvspan(start_t, t2[i], color="blue", alpha=0.12)
        in_turn = False
ax.set_xlabel("t (s)")
ax.set_ylabel("cross-track error (m)")
ax.set_title("Arm 2 - cross-track error vs time "
             "(blue band = turn segment; dashed = corridor)")
fig.tight_layout()
fig.savefig(os.path.join(BASE, "error_plot.png"), dpi=110)
plt.close(fig)
print("saved error_plot.png", flush=True)


# ===== cell 15 =====
import csv
import json
import platform
import zipfile

MACHINE = (f"{platform.platform()} | cpus {os.cpu_count()} | "
           f"python {sys.version.split()[0]} | "
           f"numpy {numpy.__version__}")


def arm_block(a):
    return {
        "gains": {"kp": a["kp"], "ki": a["ki"], "kd": a["kd"]},
        "steps": a["steps"], "arrived": a["arrived"],
        "rmse_m": round(a["rmse"], 4),
        "straight_rmse_m": round(a["straight_rmse"], 4),
        "turn_rmse_m": round(a["turn_rmse"], 4),
        "worst_abs_error_m": round(a["worst"], 4),
        "worst_in_turn": a["worst_in_turn"],
        "tail_last_5s_m": round(a["tail"], 4),
        "footprint_violating_steps": a["viol_steps"],
        "final_error_m": round(a["final_error"], 4),
        "goal_distance_m": round(a["goal_dist"], 4),
        "vs_raw_plan_rmse_m": round(a["plan_rmse"], 4),
        "vs_raw_plan_worst_m": round(a["plan_worst"], 4),
    }


summary = {
    "build": "closed-loop yard run - the sprint planner's route, "
             "driven by the PID build's controller",
    "assistance": "Built with AI assistance (Beulah), directed, "
                  "run, and reviewed by Narsiesse - assistance "
                  "labelled openly, per his standing rule.",
    "framing": "This narrows the stack's offline label; it does "
               "not remove it. The loop is closed in simulation "
               "only: no real vehicle, no sensor in the loop, "
               "the controller is handed the true position.",
    "yard": {"name": "Yard A", "grid_cells": [GRID_W, GRID_H],
             "cell_m": CELL_M,
             "wall": "column 14, gap at rows 2-4",
             "grass": "north-east block, paved strip x=22..26"},
    "plan": {"start": list(START), "goal": list(GOAL),
             "states": len(route), "cost": plan_cost,
             "turns": turns,
             "checker": "PASS" if plan_ok else "FAIL",
             "planner": "heading-state A* carried from Days 15-16"},
    "reference": {"corner_radius_m": R_REF,
                  "length_m": round(ref_len, 3),
                  "samples": len(REF),
                  "corner_m": [round(float(corners[0][0]), 3),
                               round(float(corners[0][1]), 3)]},
    "plant": {"model": "kinematic bicycle", "wheelbase_m": WHEELBASE,
              "speed_mps": SPEED, "dt_s": DT,
              "max_steer_rad": MAX_STEER,
              "steer_bias_rad": STEER_BIAS,
              "note": "bias is in the plant only; the controller "
                      "cannot see it"},
    "controller": "PID on signed cross-track error - the PID "
                  "build's controller form (integral clip "
                  "+/-30, derivative on error, steering clipped)",
    "arms": {"arm1_carried_gains": arm_block(ARM1),
             "arm2_retuned_gains": arm_block(ARM2)},
    "prediction_grades": GRADES,
    "checker": {"remeasure_pass": bool(ok_check),
                "doctored_caught": bool(ok_fake)},
    "timing": {"machine": MACHINE,
               "plan_s": round(T_PLAN, 3),
               "reference_s": round(T_REF, 3),
               "arm1_s": round(T_ARM1, 3),
               "arm1_ms_per_step": round(1000 * T_ARM1
                                         / max(ARM1["steps"], 1), 3),
               "arm2_s": round(T_ARM2, 3),
               "arm2_ms_per_step": round(1000 * T_ARM2
                                         / max(ARM2["steps"], 1), 3)},
    "limits": ["true position handed to the controller - no "
               "sensor or localization error in the loop",
               "one constant steering bias is the only "
               "disturbance",
               "footprint check samples centre + four corners, "
               "not full polygon overlap",
               "reference rounds the plan's corner (R=6.0 m); "
               "raw-plan measures reported beside the graded "
               "ones",
               "fixed speed - no slowing for the turn",
               "simulation only - narrows the offline label, "
               "does not remove it"],
}
SUMMARY_PATH = os.path.join(BASE, "closed_loop_yard_summary.json")
with open(SUMMARY_PATH, "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2), flush=True)

CSV_PATH = os.path.join(BASE, "closed_loop_yard_trajectory.csv")
with open(CSV_PATH, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["arm", "t_s", "x_m", "y_m", "heading_deg",
                "steer_rad", "error_m", "segment"])
    for name, a in [("arm1", ARM1), ("arm2", ARM2)]:
        for i in range(len(a["t"])):
            w.writerow([name, round(a["t"][i], 2),
                        round(a["x"][i], 4), round(a["y"][i], 4),
                        round(float(np.degrees(a["heading"][i])), 2),
                        round(a["steer"][i], 4),
                        round(a["error"][i], 4),
                        "turn" if a["turn"][i] else "straight"])
print("saved closed_loop_yard_trajectory.csv", flush=True)

ZIP_PATH = os.path.join(BASE, "closed_loop_yard_outputs.zip")
with zipfile.ZipFile(ZIP_PATH, "w") as z:
    for n in ["closed_loop_yard_summary.json",
              "closed_loop_yard_trajectory.csv",
              "yard_map.png", "error_plot.png"]:
        p = os.path.join(BASE, n)
        if os.path.exists(p):
            z.write(p, arcname=n)
print("saved closed_loop_yard_outputs.zip", flush=True)
print(f"TIMING | machine: {MACHINE}", flush=True)
print(f"TIMING | plan {T_PLAN:.3f} s | reference {T_REF:.3f} s | "
      f"arm1 {T_ARM1:.3f} s | arm2 {T_ARM2:.3f} s", flush=True)
