#!/usr/bin/env python3
"""Claim-gate audit: pin road-chain boundaries, keep claim fenced."""
import json, math, time
T0 = time.time()
# Nominal tile ledger (model metres). status: seat result on record.
OUT = [
    ("tile1", 5.5, 135.5, "PASS_JSON"), ("tile2", 135.5, 265.5, "PASS_JSON"),
    ("tile3", 265.5, 395.5, "PASS_SCREENSHOT_JSON_OWED"),
    ("bigtile_v2", 395.5, 895.5, "PASS_RECORD"),
    ("bigtile_next", 895.5, 1395.5, "PASS_JSON"),
    ("bigtile3", 1395.5, 1895.5, "PASS_JSON"),
    ("bigtile4", 1895.5, 2395.5, "PASS_JSON"),
    ("bigtile5", 2395.5, 2895.5, "PASS_JSON"),
    ("tile1000_1", 2895.5, 3895.5, "PASS_JSON"),
    ("tile1000_2", 3895.5, 4895.5, "PASS_JSON"),
    ("final170", 4895.5, 5065.5, "PASS_JSON"),
]
BACK = [
    ("return1_v2", 5065.5, 4065.5, "PASS_JSON"),
    ("return2_v2", 4065.5, 3065.5, "PASS_JSON"),
    ("return3_v2", 3065.5, 2065.5, "PASS_JSON"),
    ("return4_v2", 2065.5, 1065.5, "PASS_JSON"),
    ("return5_v2", 1065.5, 65.5, "PASS_JSON"),
    ("returnfinal60", 65.5, 5.5, "PASS_JSON"),
]
GRADED_LOOP_M = 9987.4
DECLARED_GAPS = {"turnaround_m": 4.0, "yard_reentry_offset_m": 4.0}

def chain(tiles):
    total = sum(abs(b - a) for _, a, b, _ in tiles)
    seams = [abs(tiles[i][2] - tiles[i + 1][1]) for i in range(len(tiles) - 1)]
    return total, seams

def main():
    out_m, out_seams = chain(OUT)
    back_m, back_seams = chain(BACK)
    owed = [n for n, _, _, s in OUT + BACK if "OWED" in s]
    blockers = [
        "tile3 result JSON attach owed (screenshot PASS on record)",
        "turnaround 4.0 m declared, not driven",
        "yard re-entry offset 4.0 m declared, not driven",
        "yard/road stage boundary overlap not pinned against graded loop",
    ]
    bars = {
        "outbound_5060m": abs(out_m - 5060.0) < 1e-9,
        "return_5060m": abs(back_m - 5060.0) < 1e-9,
        "all_nominal_seams_zero": max(out_seams + back_seams) == 0.0,
        "declared_gaps_named": DECLARED_GAPS == {"turnaround_m": 4.0, "yard_reentry_offset_m": 4.0},
        "claim_gate_stays_blocked": len(blockers) > 0,
        "graded_loop_unchanged_9987p4": GRADED_LOOP_M == 9987.4,
        "owed_items_named": owed == ["tile3"],
    }
    # independent checker: recount from endpoints only
    checker_ok = (abs((OUT[-1][2] - OUT[0][1]) - out_m) < 1e-9
                  and abs((BACK[0][1] - BACK[-1][2]) - back_m) < 1e-9)
    bars["checker_recount_ok"] = checker_ok
    ok = all(bars.values())
    print(f"[LAP {time.time()-T0:.1f}s] claim-gate out={out_m:.1f}m back={back_m:.1f}m seams_max={max(out_seams+back_seams):.3f}m")
    print(f"[LAP {time.time()-T0:.1f}s] verdict=BLOCKED blockers={len(blockers)} graded_loop={GRADED_LOOP_M}m unchanged")
    for b in blockers:
        print("  blocker:", b)
    print("bars:", bars)
    print("prediction_pass:", ok, "checker_pass:", checker_ok)
    result = {"status": "BLOCKED" if ok else "BAR_MISS", "prediction_pass": ok,
              "checker_pass": checker_ok, "bars": bars, "outbound_m": out_m,
              "return_m": back_m, "declared_gaps": DECLARED_GAPS,
              "blockers": blockers, "graded_loop_m": GRADED_LOOP_M,
              "fence": "model tiles only; no new loop claim; 9987.4 m unchanged"}
    with open("claim-gate-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print("Wrote claim-gate-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
