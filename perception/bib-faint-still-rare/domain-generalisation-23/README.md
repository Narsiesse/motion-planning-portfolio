# #23 — Domain generalisation as measurement

This study prices how much of a headline detection grade is a domain (date and condition) effect, by re-slicing two existing per-date grade tables \u2014 Arm 1 and the transfer Run 0 \u2014 with pooled recall, per-date recall, leave-one-date-out recall, and each date's share of false negatives. No new inference is run.

Result (from `dg23_summary.json`): Arm 1 Car pooled recall 0.4679 over 10,950 cuboids, with per-date recall 0.5025 (2018_03_06), 0.1515 (2018_03_07) and 0.5502 (2019_02_27), a spread of 0.3987. Arm 1 Pedestrian pooled recall was 0.0813 over 3,458 cuboids. Run 0 Car pooled recall was 0.4545 and Pedestrian 0.1753. All five predictions (DG23-P1 to DG23-P5) held and neither kill criterion fired.

Entry point: `bib-dg-reslice.ipynb`. Full record: `bib-dg-build-note.md`.
