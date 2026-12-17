# C++ Step 3 — Checker / combo evaluator — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #2 of `../BUILD-PLAN-nov14.md`.
Python twin: run2-tuned-preset-nov13.py machinery on the Run 2 map. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: Tuned preset: 91 steps, cost 897, length 89.725623 m
- P2: Route articulation peak 29.239763° @ step 88; entry+bend peak 15.056668° @ step 33
- P3: Trailer-tail clearance to the jog fence line 2.877620 m; west-fence minimum 0.182853 m
- P4: True-geometry judge: grass 0 / hard 0 / curb 0, fence-raster contacts 3 (named, not violations), verdict NO ISSUES (PASS), exit 0
- P5: Raw Run 2 judges reproduce their recorded behaviour: footprint ok=False first fail step 1; combo ok=False worst 29.239763° (Finding 2, reproduced not fixed)

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile in a clean temp dir, builders' binaries NOT reused; then the delivered notebook's own cells executed end-to-end — writefile contents byte-identical to the source .cpp, compile clean with -Wall, run exit 0):
- Precision line printed: length 89.725623, route peak 29.239763, bend peak 15.056668, clearance 2.877620, west min 0.182853, combo worst 29.239763; NO ISSUES: True; raw judges ok=False as recorded.
- Grades: P1–P5 ALL HELD, exact. **Grade (a)** — ran here, output in hand, Python parity exact.
