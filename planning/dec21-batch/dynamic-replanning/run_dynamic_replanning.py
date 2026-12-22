#!/usr/bin/env python3
"""Dynamic replanning vs blind path-following. Pure stdlib.

A new obstacle appears on the planned path after motion starts.
Replan arm: when the obstacle is within sensor range and blocks the
remaining path, replan once from the current cell with A*.
Blind arm: never replans, follows the original path.
Independent checker recounts length / collision / reached from the
exported traces and scenario rectangles only.
"""
import heapq, json, math, time

T0 = time.time()
W, H = 70, 44
START, GOAL = (3, 22), (66, 22)
STATIC = [(20, 5, 24, 14), (50, 30, 54, 39)]   # off the straight line
SENSOR_RANGE_M = 15.0

# name -> (dynamic rect or None, step at which it appears)
SCENARIOS = {
    "early":      ((34, 18, 38, 26), 5),    # appears far ahead
    "late":       ((34, 18, 38, 26), 28),   # appears 3 m ahead
    "clear":      (None, None),             # nothing appears
    "full_block": ((34, 0, 36, 43), 5),     # wall closes every route
}


def cells_of(rects):
    out = set()
    for x0, y0, x1, y1 in rects:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                out.add((x, y))
    return out


def astar(start, blocked):
    if start in blocked or GOAL in blocked:
        return None
    def h(p):
        return math.hypot(p[0] - GOAL[0], p[1] - GOAL[1])
    heap = [(h(start), 0.0, start)]
    came, gscore = {start: None}, {start: 0.0}
    while heap:
        _, g, p = heapq.heappop(heap)
        if g > gscore.get(p, 1e18):
            continue
        if p == GOAL:
            path = []
            while p is not None:
                path.append(p)
                p = came[p]
            return path[::-1]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                q = (p[0] + dx, p[1] + dy)
                if not (0 <= q[0] < W and 0 <= q[1] < H) or q in blocked:
                    continue
                if dx and dy and ((p[0] + dx, p[1]) in blocked
                                  or (p[0], p[1] + dy) in blocked):
                    continue  # no corner cutting
                ng = g + math.hypot(dx, dy)
                if ng < gscore.get(q, 1e18):
                    gscore[q] = ng
                    came[q] = p
                    heapq.heappush(heap, (ng + h(q), ng, q))
    return None


def path_length(path):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1])
               for a, b in zip(path, path[1:]))


def simulate(rect, appear_step, replan):
    static_cells = cells_of(STATIC)
    dyn_cells = cells_of([rect]) if rect else set()
    plan = astar(START, static_cells)
    initial_length = round(path_length(plan), 3)
    pos, idx, step = START, 0, 0
    trace = [pos]
    replans, replan_step, detect_dist = 0, None, None
    outcome = None
    while True:
        if pos == GOAL:
            outcome = "reached"
            break
        active = rect is not None and step >= appear_step
        if replan and active and replans == 0:
            dist = min(math.hypot(pos[0] - c[0], pos[1] - c[1])
                       for c in dyn_cells)
            if dist <= SENSOR_RANGE_M and any(p in dyn_cells
                                              for p in plan[idx:]):
                replans += 1
                replan_step, detect_dist = step, round(dist, 3)
                new_plan = astar(pos, static_cells | dyn_cells)
                if new_plan is None:
                    outcome = "stopped_no_path"
                    break
                plan, idx = new_plan, 0
        idx += 1
        pos = plan[idx]
        step += 1
        trace.append(pos)
        if pos in static_cells or (rect is not None
                                   and step >= appear_step
                                   and pos in dyn_cells):
            outcome = "collision"
            break
        if step > 500:
            outcome = "step_cap"
            break
    return {
        "outcome": outcome,
        "reached": outcome == "reached",
        "collision": outcome == "collision",
        "replans": replans,
        "replan_step": replan_step,
        "detect_dist_m": detect_dist,
        "initial_plan_length_m": initial_length,
        "travelled_length_m": round(path_length(trace), 3),
        "steps": step,
        "trace": [list(p) for p in trace],
    }


def checker(results):
    """Recount from exported traces + scenario rects only."""
    ok = True
    static_cells = cells_of(STATIC)
    for name, (rect, appear_step) in SCENARIOS.items():
        dyn_cells = cells_of([rect]) if rect else set()
        for arm in ("replan", "blind"):
            r = results[name][arm]
            trace = [tuple(p) for p in r["trace"]]
            if trace[0] != START:
                ok = False
            if any(max(abs(b[0] - a[0]), abs(b[1] - a[1])) != 1
                   for a, b in zip(trace, trace[1:])):
                ok = False
            if abs(round(path_length(trace), 3)
                   - r["travelled_length_m"]) > 0.001:
                ok = False
            if r["reached"] != (trace[-1] == GOAL):
                ok = False
            hit = any(p in static_cells
                      or (rect is not None and i >= appear_step
                          and p in dyn_cells)
                      for i, p in enumerate(trace))
            if hit != r["collision"]:
                ok = False
            if r["steps"] != len(trace) - 1:
                ok = False
    return bool(ok)


def main():
    print("[LAP 0.0s] dynamic-replanning start - replan vs blind",
          flush=True)
    results = {}
    for name, (rect, appear_step) in SCENARIOS.items():
        results[name] = {
            "replan": simulate(rect, appear_step, replan=True),
            "blind": simulate(rect, appear_step, replan=False),
        }
        for arm in ("replan", "blind"):
            r = results[name][arm]
            print("[LAP %4.1fs] %s %s outcome=%s replans=%d "
                  "travelled=%s initial=%s" % (
                      time.time() - T0, name, arm, r["outcome"],
                      r["replans"], r["travelled_length_m"],
                      r["initial_plan_length_m"]), flush=True)

    checker_ok = checker(results)
    def g(scen, arm, key):
        return results[scen][arm][key]
    bars = {
        "replan_reaches_early_late_no_collision": all(
            g(s, "replan", "reached") and not g(s, "replan", "collision")
            for s in ("early", "late")),
        "blind_collides_early_late_full_block": all(
            g(s, "blind", "collision")
            for s in ("early", "late", "full_block")),
        "replan_detour_longer_than_initial": all(
            g(s, "replan", "travelled_length_m")
            > g(s, "replan", "initial_plan_length_m")
            for s in ("early", "late")),
        "late_detection_costs_more_than_early": (
            g("late", "replan", "detect_dist_m")
            < g("early", "replan", "detect_dist_m")
            and g("late", "replan", "travelled_length_m")
            > g("early", "replan", "travelled_length_m")),
        "clear_no_needless_replan_same_length": (
            g("clear", "replan", "replans") == 0
            and g("clear", "replan", "reached")
            and g("clear", "replan", "travelled_length_m")
            == g("clear", "blind", "travelled_length_m")),
        "full_block_replan_stops_no_collision": (
            g("full_block", "replan", "outcome") == "stopped_no_path"
            and not g("full_block", "replan", "collision")
            and not g("full_block", "replan", "reached")),
        "checker_recount_ok": checker_ok,
    }
    prediction_pass = all(bars.values())
    out = {
        "build": "dynamic-replanning dec21",
        "status": "OK" if prediction_pass else "BAR_MISS",
        "grid": [W, H], "start": list(START), "goal": list(GOAL),
        "static_rects": STATIC, "sensor_range_m": SENSOR_RANGE_M,
        "scenarios": {name: {"dynamic_rect": rect,
                             "appear_step": appear_step}
                      for name, (rect, appear_step) in SCENARIOS.items()},
        "results": results,
        "bars": bars,
        "prediction_pass": bool(prediction_pass),
        "checker_pass": bool(checker_ok),
        "fence": ("Synthetic 2D grid, 1 m cells, chosen rectangles, "
                  "homemade A*, perfect detection inside chosen sensor "
                  "range; no sensor/hardware/standards claim; adds no "
                  "study, 36/50 unchanged."),
    }
    with open("dynamic-replanning-results-dec21.json", "w",
              encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("bars:", bars, flush=True)
    print("prediction_pass:", prediction_pass,
          "checker_pass:", checker_ok, flush=True)
    print("Wrote dynamic-replanning-results-dec21.json - "
          "send this file back.", flush=True)
    return 0 if prediction_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
