# C++ Step 9 — Standing lines graded by the C++ judges — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #8 of `../BUILD-PLAN-nov14.md`.
Python twin: run2-exit-post-fixed-nov13.py (F7-6) + behaviour-layer-run2-coop (wide line), points baked as data. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: F7-6: 180 steps, cost 1741, length 174.121426 m, combo peak 44.852262° @ step 117, post tractor +0.143987 / trailer +0.038239, worst corner 6.959166 m west of gate foot, 0 corners past the 7.0 m line, gate move reports 9 cells
- P2: Wide line: 173 steps, cost 1707, length 170.746529 m, peak 24.378830° @ step 33, post +0.192502 / +0.037487, worst corner 6.951368 m
- P3: True-line bar True for both; strict raster bar False for both (named seam contacts inside the true line — the Nov 13 ruling), in C++ as in Python

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile, clean temp dir; notebook cells executed end-to-end, both writefiles byte-identical incl. lines_data.h, run exit 0):
- Fresh stdout BYTE-IDENTICAL to the stored cpp-output.txt. Precision lines: F7-6 length 174.121426, peak 44.852262, post 0.143987 / 0.038239, seam worst 6.959166; wide length 170.746529, peak 24.378830, post 0.192502 / 0.037487, seam worst 6.951368; true-line bar True for both.
- Grades: P1–P3 ALL HELD, exact. **Grade (a)**.
