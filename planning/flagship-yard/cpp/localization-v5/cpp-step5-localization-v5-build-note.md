# C++ Step 5 — Localization v5 estimator (adopted configuration) — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #4 of `../BUILD-PLAN-nov14.md`.
Python twin: localization-run2-v5.py. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: S5 mode C, worst of 10 seeds: max 1.42 m, mean 0.30 m, final 0.07 m, heading 7.4° (worst seed 33: 1.423883 / 0.296238 / 0.069335 / 7.416483°)
- P2: S4 row 1.84 / 0.31 / 0.12 / 7.0°; Mode A max 4.96; Mode B max 4.50; integrator check 0.000 / 0.000 PASS
- P3: Gate-post payoff: true trailer clearance +1.01 m; follow-model belief +0.58 m; hitch belief +0.88 m
- P4: Match grade predicted EXACT, not just statistical: the port reimplements CPython MT19937 + gauss, so the noise stream is draw-for-draw identical

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile, clean temp dir; notebook cells executed end-to-end, both writefiles byte-identical incl. v5_data.h, run exit 0):
- S5 mode C: max 1.42 / mean 0.30 / final 0.07 / heading 7.4°; per-seed block reproduced incl. seed 33 at full precision (1.423883 / 0.296238 / 0.069335 / 7.416483); S4, Modes A/B, integrator, and the +0.58 / +0.88 payoff all reproduced.
- Grades: P1–P4 ALL HELD — EXACT match confirmed again, draw-for-draw RNG claim stands. **Grade (a)**.
