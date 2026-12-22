"""Stale map vs fresh map, FROBI gate->B7.

Degraded-conditions study (Dec 20, 2026): gravel routes lacking mapped features and seasonal change
altering the environment. This pack studies the stale-map problem in grid sim. No hardware, field, or equivalence claim.

Design, one variable: MAP STATE. Same yard, same start gate
(10,35) -> B7 (63,1), same A* planner, same checker. Truth has a
new snowbank on the planned diagonal that the stale map does not
know, and the stale map still shows a removed trailer (ghost) on
the diagonal that truth no longer has.
  new snowbank (truth only): (40,24),(41,23),(42,22),(43,21)
  ghost trailer (map only):  (30,34),(31,33),(32,32),(33,31),
                             (34,30),(35,29)
  fresh_map        planner map = truth
  stale_corrected  planner map = stale, sensor range 3 m corrects
                   the map (adds sensed snowbank cells, clears
                   sensed ghost cells), replan every step
  stale_naive      planner trusts the stale map, no correction;
                   expected to drive through the snowbank. This arm
                   is the finding that prices the correction, its
                   hits stand, they are not a checker failure.

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib. Writes stale-map-results.json.
"""
import json
import math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar

NEW_SNOWBANK = {(40, 24), (41, 23), (42, 22), (43, 21)}
GHOST_TRAILER = {(30, 34), (31, 33), (32, 32), (33, 31), (34, 30), (35, 29)}
SENSOR_RANGE_M = 3.0
MAX_STEPS = 400


def run_arm(mode):
    true = START
    trace = []
    learned_new, cleared_ghost = set(), set()
    discovered_at = ghost_cleared_at = None
    replans = 0
    for t in range(1, MAX_STEPS + 1):
        if true == B7:
            break
        events = []
        if mode == "fresh_map":
            perceived = set(BLOCKED) | NEW_SNOWBANK
        elif mode == "stale_naive":
            perceived = set(BLOCKED) | GHOST_TRAILER
        else:  # stale_corrected
            for c in sorted(NEW_SNOWBANK):
                d = math.hypot(true[0] - c[0], true[1] - c[1])
                if d <= SENSOR_RANGE_M and c not in learned_new:
                    learned_new.add(c)
                    events.append(f"learned_new{list(c)}")
                    if discovered_at is None:
                        discovered_at = round(d, 2)
            for c in sorted(GHOST_TRAILER):
                d = math.hypot(true[0] - c[0], true[1] - c[1])
                if d <= SENSOR_RANGE_M and c not in cleared_ghost:
                    cleared_ghost.add(c)
                    events.append(f"cleared_ghost{list(c)}")
                    if ghost_cleared_at is None:
                        ghost_cleared_at = round(d, 2)
            perceived = (set(BLOCKED) | GHOST_TRAILER | learned_new) \
                - cleared_ghost
        path, _cost, _exp = astar(perceived - {true}, true, B7)
        replans += 1
        assert path, f"no path t={t} mode={mode} true={true}"
        nxt = path[1] if len(path) > 1 else true
        trace.append({
            "t": t, "true": list(true), "next_true": list(nxt),
            "map_correction_events": events,
        })
        true = nxt
    corrections = len(learned_new) + len(cleared_ghost)
    return trace, replans, corrections, discovered_at, ghost_cleared_at


def check_trace(trace):
    """Independent checker: recomputes from trace only. Hits are
    counted, not hidden; naive-arm hits are the expected finding."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    hits = 0
    prev_next = list(START)
    for row in trace:
        if row["true"] != prev_next:
            reasons.append(f"t={row['t']} true pose discontinuity")
        step = max(abs(row["next_true"][0] - row["true"][0]),
                   abs(row["next_true"][1] - row["true"][1]))
        if step != 1:
            reasons.append(f"t={row['t']} move step {step} != 1")
        if tuple(row["next_true"]) in BLOCKED or \
                tuple(row["next_true"]) in NEW_SNOWBANK:
            hits += 1
        prev_next = row["next_true"]
    return reasons, hits


arms = {}
for mode in ("fresh_map", "stale_corrected", "stale_naive"):
    trace, replans, corrections, discovered_at, ghost_cleared_at = \
        run_arm(mode)
    reasons, hits = check_trace(trace)
    arms[mode] = {
        "reached_b7": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace),
        "moves": len(trace),
        "replans": replans,
        "true_blocked_or_snowbank_hits": hits,
        "map_corrections": corrections,
        "snowbank_discovered_at_m": discovered_at,
        "ghost_cleared_at_m": ghost_cleared_at,
        "checker_reasons": reasons,
        "checker_consistent": not reasons,
    }

fresh = arms["fresh_map"]
corr = arms["stale_corrected"]
naive = arms["stale_naive"]
bars = {
    "fresh_and_corrected_reach_b7": (
        fresh["reached_b7"] and corr["reached_b7"]),
    "zero_hits_fresh_and_corrected": (
        fresh["true_blocked_or_snowbank_hits"] == 0
        and corr["true_blocked_or_snowbank_hits"] == 0),
    "all_10_map_corrections_made": corr["map_corrections"] == 10,
    "snowbank_discovered_within_sensor_range": (
        corr["snowbank_discovered_at_m"] is not None
        and corr["snowbank_discovered_at_m"] <= SENSOR_RANGE_M),
    "corrected_extra_moves_le_6_vs_fresh": (
        corr["moves"] - fresh["moves"] <= 6),
    "naive_stale_map_hits_snowbank_finding": (
        naive["true_blocked_or_snowbank_hits"] >= 1),
    "independent_checker_consistent_all_arms": all(
        a["checker_consistent"] for a in arms.values()),
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "new_snowbank_cells_truth_only": sorted(list(c) for c in NEW_SNOWBANK),
    "ghost_trailer_cells_map_only": sorted(list(c) for c in GHOST_TRAILER),
    "sensor_range_m": SENSOR_RANGE_M,
    "one_variable": ("map state fresh/stale and correction on/off; "
                     "yard/planner/checker fixed"),
    "arms": arms,
    "trade": {
        "fresh_moves": fresh["moves"],
        "stale_corrected_moves": corr["moves"],
        "extra_moves_for_stale_map": corr["moves"] - fresh["moves"],
        "naive_hits_without_correction":
            naive["true_blocked_or_snowbank_hits"],
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": all(a["checker_consistent"] for a in arms.values()),
}
out = Path(__file__).resolve().parent / "stale-map-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
print("Wrote stale-map-results.json - send this file back.")
