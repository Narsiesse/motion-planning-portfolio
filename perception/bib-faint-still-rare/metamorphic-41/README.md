# #41 — Metamorphic testing of the programme's own graders

This study applies coverage-guided and metamorphic testing to the grading machinery itself: oracle-free relations (identity, label shuffle, intensity rescaling, ranking, frame drop) are run against a reference grader on synthetic fixtures, and the real Arm 1 grader's functions are inventoried.

Result (from `mt41_summary.json`): all five predictions held \u2014 MT41-P1, P2, P3, P4 and P5 are true. The fixed-threshold intensity swing measured 0.264, the ranking relation's Spearman coefficient was 1.0, and the frame-drop recall gap was 0.0125. Functions exercised: `detect` and `grade_counts`; the real grader's seven listed functions were present and compiled.

Entry point: `bib-metamorphic-graders.ipynb`. Full record: `bib-metamorphic-build-note.md`.
