"""Safety-buffer dynamic actor iteration. Seat: 3050 Windows.
Base (Dec 20 2026 seat, dynamic-results.json): reached B7, 57 steps,
54 replans, 3 waits, 0 collisions, min ego-actor distance 1.0 m
(zero margin beyond the 1-cell ring).
ONE variable changed: SAFETY_BUFFER_CELLS 1 -> 2. Everything else
identical: same yard, start gate->B7, same actor x=35 northbound
y2->33 1 cell/step then parked, replan A* every step, same checker
(same-cell / step-into / swap collisions, static hits, min distance
including actor next cell).
Implementation consequence, stated plainly: ego never WAITS inside
the buffer. With a 2-cell buffer the old wait-inside-ring rule lets
the actor drive into the waiting ego (desk-checked: collision).
So if the buffer reaches ego, ego's own cell is allowed as the A*
start and the planner moves ego out of the buffer instead of holding.
Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib. Writes safety-buffer-results.json."""
import json, math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

SAFETY_BUFFER_CELLS = 2   # <-- the one variable (base was 1)
ACTOR_X = 35; ACTOR_Y0 = 2; ACTOR_Y1 = 33; MAX_STEPS = 400

def actor_at(t):
    return (ACTOR_X, min(ACTOR_Y0 + t, ACTOR_Y1))

def buffer_zone(c):
    r = SAFETY_BUFFER_CELLS
    return {(c[0] + dx, c[1] + dy)
            for dx in range(-r, r + 1) for dy in range(-r, r + 1)}

ego = START; trace = []; replans = 0; waits = 0
min_dist = 1e9; collisions = 0; static_hits = 0
for t in range(MAX_STEPS):
    actor = actor_at(t)
    blocked = BLOCKED | buffer_zone(actor)
    blocked.discard(ego)  # ego may start inside buffer; plan OUT, never wait inside
    path, cost, _ = astar(blocked, ego, B7); replans += 1
    if not path:
        break
    ok, reasons, _ = check_path(blocked, path, ego, B7)
    assert ok, reasons
    nxt = path[1] if len(path) > 1 else ego
    if nxt == ego:
        waits += 1
    prev = ego; ego = nxt
    actor_next = actor_at(t + 1)
    d = min(math.hypot(ego[0] - actor[0], ego[1] - actor[1]),
            math.hypot(ego[0] - actor_next[0], ego[1] - actor_next[1]))
    min_dist = min(min_dist, d)
    if ego == actor or ego == actor_next or (prev == actor_next and ego == actor):
        collisions += 1
    if ego in BLOCKED:
        static_hits += 1
    trace.append({"t": t, "ego": ego, "actor": actor, "dist": round(d, 2)})
    if ego == B7:
        break

res = {
    "target_seat": "3050",
    "goal": B7,
    "reached": ego == B7,
    "steps": len(trace),
    "replans": replans,
    "waits": waits,
    "collisions": collisions,
    "static_blocked_hits": static_hits,
    "min_ego_actor_m": round(min_dist, 2),
    "safety_buffer_cells": SAFETY_BUFFER_CELLS,
    "actor": "x=35 northbound y2->33 1cell/step then parked",
    "base_dec20": {"reached": True, "steps": 57, "replans": 54, "waits": 3,
                   "collisions": 0, "min_ego_actor_m": 1.0,
                   "safety_buffer_cells": 1},
    "prediction_min_gt_1m": bool(min_dist > 1.0),
    "checker_pass": bool(ego == B7 and collisions == 0 and static_hits == 0),
    "trace": trace,
}
with open(Path(__file__).resolve().parent / "safety-buffer-results.json", "w") as f:
    json.dump(res, f, indent=2)
print({k: v for k, v in res.items() if k != "trace"})
print("Wrote safety-buffer-results.json - send this file back.")
