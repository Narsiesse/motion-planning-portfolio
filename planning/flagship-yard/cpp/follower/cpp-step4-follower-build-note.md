# C++ Step 4 — Follower (look-ahead 2) — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #3 of `../BUILD-PLAN-nov14.md`.
Python twin: run2-comparison-nov13.py follower on the exit loop. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: Exit-loop plan: 142 steps, cost 1520
- P2: Follower: 150 steps, biggest error 3.77 m @ step 26 (north-east up the apron), final error 0.21 m, average 2.24 m
- P3: Reached the gate: YES; tracking checker PASS
- P4: NOT predicted: the tuned-exit figures 2.56 / 0.24 — a different plan, not claimed here

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile, clean temp dir; notebook cells then executed end-to-end, writefile byte-identical, run exit 0):
- Output: plan 142 steps / cost 1520; follower 150 steps; biggest error 3.77 m @ step 26 (north-east up the apron); final 0.21 m; average 2.24 m; reached gate YES; tracking checker PASS.
- Grades: P1–P3 ALL HELD. **Grade (a)** — Python parity exact.
