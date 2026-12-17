# Calibration — One temperature on frozen validation data

This study fits a single temperature-scaling parameter to the detector's scores on the frozen CADC validation partition, with the fit and grading halves kept separate, and measures the change in expected calibration error (ECE).

Verification checks on synthetic populations with imposed temperatures T = 2.0 / 0.5 / 1.0 recovered T = 1.974 / 0.501 / 1.007; out-of-sample ECE on the T = 2.0 population fell from 0.0881 to 0.0101 (\u221288.5%). A split-half flow test fitted T = 1.712 against an imposed 1.8, with check ECE falling from 0.0713 to 0.0105. No fitted temperature on real validation detections is recorded in this folder.

Entry point: `bib-calibration.ipynb`. Full record: `calibration-build-note.md`.
