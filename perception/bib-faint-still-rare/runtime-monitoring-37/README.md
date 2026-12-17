# #37 — Runtime distribution monitoring

This study asks whether a statistic watching the input stream, without labels, would have flagged the weakest detection date in advance. It computes per-feature Kolmogorov\u2013Smirnov statistics and multivariate MMD\u00b2 between each test date's per-frame detector-output features and the remaining dates (leave-one-date-out), and specifies an alarm rule on those statistics.

Result (from `rm37_summary.json`): MMD\u00b2 was 0.3347 for 2018_03_07, against 0.0992 (2018_03_06) and 0.0991 (2019_02_27); the backtest returned ALARM for 2018_03_07, WARN for 2019_02_27, and OK for 2018_03_06. The Spearman correlation between MMD\u00b2 and Car recall was -1.0. All five predictions (RM37-P1 to RM37-P5) held and neither kill criterion fired.

Entry points: `bib-runtime-monitoring.ipynb` and `run_all.py`. Full record: `bib-runtime-monitoring-build-note.md`.
