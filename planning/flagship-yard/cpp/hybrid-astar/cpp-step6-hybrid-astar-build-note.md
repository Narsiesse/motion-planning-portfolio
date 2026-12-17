# C++ Step 6 — Hybrid A* combo planner — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #5 of `../BUILD-PLAN-nov14.md`.
Python twin: planner-finds-the-turn.py + planner-finds-the-turn-straight-trailer.py. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: Base Stage 1: 53 steps, cost 530, ends facing E; Stage 2: 54 steps, cost 556, arrival fold 47.5°; whole job 88 steps, cost 896
- P2: Straight-trailer Stage 3: 63 steps, cost 646, arrival articulation 0.0°; whole job 97 steps, cost 986
- P3: Full stdout byte-for-byte identical to the Python builds in both modes (the Nov 14 record); desk re-run must reproduce it again
- P4: Runtime: tens of milliseconds vs ~20 s for the Python builds

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile, clean temp dir, both modes; notebook cells executed end-to-end, writefile byte-identical, runs exit 0):
- Base: 53/530 ends E; 54/556 arrival fold 47.5°; job 88/896; baked preset 168/1668 worst 34.9°. Straight: 63/646 arrival 0.0°; job 97/986.
- Grades: P1–P3 HELD. P4 (runtime tens of ms) — the desk runs completed inside the batch timing; order-of-magnitude consistent, not separately stopwatched — recorded as consistent-not-measured. **Grade (a)**.
