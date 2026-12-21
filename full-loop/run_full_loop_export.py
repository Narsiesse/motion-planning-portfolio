"""Full-loop stage export checker + first-query latency. Seat: 3050.
Prediction registered Dec 20 2026 before seat run: see PREDICTION.md.
Chain: yard aggregate 787.4 + road 4600 + road 4600 = 9987.4 m model.
Claim gate blocked by design (overlap unknown). First query per yard
query is timed cold (no warmup), then steady-state median over 100.
Pure stdlib. Writes full-loop-export-results.json."""
import json, platform, statistics, time
from pathlib import Path
from yard_core import BLOCKED, astar, check_path

HERE = Path(__file__).resolve().parent
spec = json.loads((HERE / "stages.json").read_text())
chain = spec["chain"]
total = spec["model_total_m"]

# --- independent handoff checker (does not trust the export) ---
reasons = []
length_sum = round(sum(s["length_m"] for s in chain), 4)
if abs(length_sum - total) > 0.05:
    reasons.append(f"length sum {length_sum} != model total {total}")
handoffs = []
for i, s in enumerate(chain):
    nxt = chain[(i + 1) % len(chain)]
    ok = s["to"] == nxt["from"]
    handoffs.append({"from_stage": s["stage"], "to_stage": nxt["stage"],
                     "node": s["to"], "next_from": nxt["from"], "ok": ok})
    if not ok:
        reasons.append(f"handoff break {s['stage']} -> {nxt['stage']}")
closed = chain[-1]["to"] == chain[0]["from"]
if not closed:
    reasons.append("loop not closed")
gate = spec["claim_gate"]
claim_blocked = gate["new_claim_allowed"] is False and not all(
    gate[k] for k in gate if k != "new_claim_allowed")
if not claim_blocked:
    reasons.append("claim gate not blocked")

# --- yard queries: first-query cold, then steady state ---
def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]

queries = {}
for q in spec["yard_queries"]:
    start, goal = tuple(q["start"]), tuple(q["goal"])
    t0 = time.perf_counter()
    path, cost, expanded = astar(BLOCKED, start, goal)  # cold first query
    first_ms = (time.perf_counter() - t0) * 1000.0
    times = []
    for _ in range(100):
        t0 = time.perf_counter()
        astar(BLOCKED, start, goal)
        times.append((time.perf_counter() - t0) * 1000.0)
    ok, why, checked = check_path(BLOCKED, path, start, goal)
    ok = ok and checked == cost
    if not ok:
        reasons.append(f"query {q['name']} checker: {why}")
    med = statistics.median(times)
    queries[q["name"]] = {
        "start": start, "goal": goal, "path_cells": len(path),
        "cost": cost, "expanded": expanded, "checker_ok": ok,
        "first_query_ms": round(first_ms, 3),
        "steady_median_ms": round(med, 3),
        "steady_p95_ms": round(pct(times, 95), 3),
        "steady_max_ms": round(max(times), 3),
        "first_over_steady_ratio": round(first_ms / med, 2) if med else None,
    }
    print(q["name"], queries[q["name"]])

bars = {
    "length_sum_9987p4": abs(length_sum - 9987.4) <= 0.05,
    "handoffs_closed_zero_breaks": all(h["ok"] for h in handoffs) and closed,
    "claim_gate_blocked_no_new_total": claim_blocked,
    "all_query_paths_checker_ok": all(q["checker_ok"] for q in queries.values()),
    "first_query_lt_50ms_each": all(q["first_query_ms"] < 50 for q in queries.values()),
    "steady_median_lt_10ms_each": all(q["steady_median_ms"] < 10 for q in queries.values()),
}
result = {
    "target_seat": "3050", "python": platform.python_version(),
    "platform": platform.platform(),
    "model_total_m": total, "length_sum_m": length_sum,
    "chain": chain, "handoffs": handoffs, "loop_closed": closed,
    "claim_gate": gate, "fence": spec["fence"],
    "queries": queries, "bars": bars,
    "checker_reasons": reasons,
    "prediction_pass": all(bars.values()),
    "checker_pass": not reasons,
}
(HERE / "full-loop-export-results.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"length_sum_m": length_sum, "bars": bars,
                  "prediction_pass": result["prediction_pass"],
                  "checker_pass": result["checker_pass"]}, indent=2))
print("Wrote full-loop-export-results.json - send this file back.")
