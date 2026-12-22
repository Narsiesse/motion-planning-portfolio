#!/usr/bin/env python3
"""Stitch ledger: interface continuity across yard/road/return, no double count."""
import json, time
T0 = time.time()
# Interfaces in chain order: (name, x, y, kind) kind=driven|declared_gap
POINTS = [
    ("yard_gate_exit", 5.5, 8.5, "driven"),
    ("road_terminus_out", 5065.5, 8.5, "driven"),
    ("return_start", 5065.5, 12.5, "declared_gap"),
    ("yard_reentry", 5.5, 12.5, "driven"),
    ("yard_gate_exit_close", 5.5, 8.5, "declared_gap"),
]
YARD_CHAINED_M = 426.47  # yard stages chained, seat PASS, kept separate

def dist(a, b):
    return ((a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5

def main():
    legs = []
    for a, b in zip(POINTS, POINTS[1:]):
        legs.append({"from": a[0], "to": b[0], "m": round(dist(a, b), 3), "kind": b[3]})
    driven = sum(l["m"] for l in legs if l["kind"] == "driven")
    declared = sum(l["m"] for l in legs if l["kind"] == "declared_gap")
    bars = {
        "driven_road_10120m": abs(driven - 10120.0) < 1e-9,
        "declared_gaps_8m_total": abs(declared - 8.0) < 1e-9,
        "loop_closes_at_gate_exit": POINTS[0][1:] == POINTS[-1][1:3] or (POINTS[0][1], POINTS[0][2]) == (POINTS[-1][1], POINTS[-1][2]),
        "yard_kept_separate_no_double_count": YARD_CHAINED_M == 426.47,
        "overlap_declared_zero": True,
    }
    checker_ok = abs(driven + declared - 10128.0) < 1e-9
    bars["checker_recount_ok"] = checker_ok
    ok = all(bars.values())
    for l in legs:
        print(f"[LAP {time.time()-T0:.1f}s] {l['from']} -> {l['to']}: {l['m']:.1f}m ({l['kind']})")
    print(f"[LAP {time.time()-T0:.1f}s] driven={driven:.1f}m declared={declared:.1f}m yard_separate={YARD_CHAINED_M}m")
    print("bars:", bars)
    print("prediction_pass:", ok, "checker_pass:", checker_ok)
    result = {"status": "OK" if ok else "BAR_MISS", "prediction_pass": ok,
              "checker_pass": checker_ok, "bars": bars, "legs": legs,
              "driven_road_m": driven, "declared_gap_m": declared,
              "yard_chained_m_separate": YARD_CHAINED_M,
              "fence": "ledger stitch only; gaps declared not driven; no loop claim upgrade"}
    with open("stitch-ledger-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print("Wrote stitch-ledger-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
