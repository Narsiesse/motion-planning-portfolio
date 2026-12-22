#!/usr/bin/env python3
"""Publish chain: generate generic-wording closeout note, numbers fenced."""
import json, time
T0 = time.time()
NOTE = """# Shuttle-loop road chain - closeout note (model, simulation)

- Outbound road chain driven in model tiles: 5060.0 m, gate-exit interface to terminus.
- Return road chain driven in model tiles: 5060.0 m, terminus back to yard re-entry interface.
- Turnaround (4.0 m) and yard re-entry offset (4.0 m) are declared gaps, not driven.
- Yard stages chained separately: 426.47 m. No double counting; overlap declared zero.
- Each tile graded against pre-registered bars with an independent checker;
  misses stand in the record (return tile 1 v1 oncoming clearance miss, fixed in v2
  by earlier encounter timing, bars unchanged).
- Claim gate: BLOCKED. The graded shuttle-loop figure remains 9987.4 m.
  Tile metres add no metres to that claim until stage boundaries and overlap are pinned.
- Fence: kinematic simulation, labelled actor proxies, no sensor, traction,
  contact, hardware, or real-road claim.
"""

def main():
    low = NOTE.lower()
    bars = {
        "outbound_and_return_named": "5060.0 m" in NOTE and NOTE.count("5060.0 m") == 2,
        "declared_gaps_named": "declared gaps, not driven" in NOTE,
        "claim_gate_blocked_stated": "Claim gate: BLOCKED" in NOTE,
        "graded_figure_9987p4": "9987.4 m" in NOTE,
        "miss_stands_named": "misses stand" in NOTE,
        "fence_present": "no sensor" in NOTE and "hardware" in NOTE,
        "generic_wording_no_urls_or_handles": "http" not in low and "@" not in low,
    }
    checker_ok = all(bars.values())
    bars["checker_recount_ok"] = checker_ok
    ok = all(bars.values())
    with open("PUBLISH-CHAIN-dec21.md", "w", encoding="utf-8") as f:
        f.write(NOTE)
    print(f"[LAP {time.time()-T0:.1f}s] publish-chain note written, {len(NOTE)} chars")
    print("bars:", bars)
    print("prediction_pass:", ok, "checker_pass:", checker_ok)
    result = {"status": "OK" if ok else "BAR_MISS", "prediction_pass": ok,
              "checker_pass": checker_ok, "bars": bars,
              "note_file": "PUBLISH-CHAIN-dec21.md",
              "fence": "draft for review; publish only after approval and live-surface verify"}
    with open("publish-chain-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print("Wrote publish-chain-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
