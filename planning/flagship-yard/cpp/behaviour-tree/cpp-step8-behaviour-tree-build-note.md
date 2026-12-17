# C++ Step 8 — Behaviour decider (decision tree) — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #7 of `../BUILD-PLAN-nov14.md`.
Python twin: behaviour-layer-run2-tree. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: Tree timings: 75/75 PASS — A courteous worst 0.67 m, B city horn 0.61 m, C full ladder 0.61 m; release step 161
- P2: Full stdout diff vs the Python build (python-output.txt, 155 lines): zero differences

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk run Nov 26, 2026 (fresh compile, clean temp dir; notebook cells executed end-to-end, both writefiles byte-identical incl. frobi_data.h, run exit 0):
- Fresh C++ stdout is BYTE-IDENTICAL to the build's stored cpp-output.txt (155 lines) — 75/75 PASS record, release step 161, variant worsts 0.67 / 0.61 / 0.61 all reproduced.
- Grade on P2 as written ("zero differences vs Python"): **MISSED, standing.** Diff vs python-output.txt (165 lines) = 10 Python-only lines the port never printed: six Offset-151 driven-judge lines (our/their variants A/B/C), three more driven-judge lines, and the "Picture drawn:" line. Every one of the port's 155 lines appears in the Python output with identical numbers — the port's output is a strict subset, no number disagrees. The Nov 14 BUILD-LOG sentence "full stdout diff vs Python = zero differences across 155 lines" is imprecise and is corrected here, not in the log (the log stands as written; this note is the correction of record).
- Grades: P1 HELD; P2 MISSED as stated, substance = subset-with-zero-numeric-differences. **Grade (a)** for the run itself.

## Port-subset note — of record (Nov 27, 2026, appended; sections above unedited)

Written at his direction (Nov 27, 2026, 14:50) so the subset finding stands as its own note, not only as a grading line. Desk re-diff this date (`python-output.txt` 165 lines vs `cpp-output.txt` 155 lines) confirms the desk-run record above exactly: the diff contains ONLY deletions — every one of the port's 155 lines appears in the Python output with identical numbers, and no port line disagrees with Python on any number.

The 10 Python-only lines, itemized:

1. Six "Offset 151" driven-judge lines (Python lines 117–122): "our driven judge" variants A / B / C (peak 24.4 deg; jog worst tractor −0.76 m, trailer −0.66 m; POST tractor +0.19 m, trailer +0.04 m) and "their driven judge" variants A / B / C (peak 29.2 deg; jog worst tractor −5.20 m, trailer −2.88 m).
2. Three indented "Driven judge:" summary lines inside the scenario blocks (Python lines 129, 136, 144 — the 29.2 deg / −5.20 m / −2.88 m figures).
3. One "Picture drawn:" line (Python line 156) naming the Python build's PNG path.

What this means, stated plainly: the C++ port covers the decider, the behaviour checker, the A/B/C regression and the fakes in full — the graded behaviour of the build. What it does not print is a reporting layer the Python build carries around the driven scenarios (the offset-151 driven-judge summaries) and its picture-drawing line. That is the port's scope as built; it is recorded here so no reader has to discover it from a diff.

His Colab run (Nov 27, 2026, ~14:47, photo-verified) reproduced the port's record line for line — A PASS 0 waits, B PASS 5 waits, C PASS 5 waits with person closest 0.58 m; doctored total, replayed D failure and fresh no-tree D all FAIL as designed — so the subset is now verified on both sides. Prediction P2's grade stands as recorded above: MISSED as written ("zero differences"), substance = subset with zero numeric differences.
