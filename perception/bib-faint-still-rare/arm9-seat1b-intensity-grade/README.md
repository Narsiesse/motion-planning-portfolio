# Arm 9, Seat 1(b) — The intensity-convention grade

This study grades two LiDAR intensity conventions (\u00d7255 vs \u00d71) on the frozen CADC test partition under the Arm 1 protocol, per class, with the same detector and configuration in both passes. The convention question arises from a 20-frame validation check recorded in this folder: \u00d7255 gave 153.2 mean post-NMS detections per frame at \u2265 0.10, and \u00d71 gave 119.9, a swing of 27.8%.

Verification checks in this folder cover the grading arithmetic, the verdict logic, and the run guards on synthetic fixtures, including a planted \u00d7255 case and a planted 3.33% volume swing. The two-convention test grade itself is not recorded in this folder.

Entry points: `bib-intensity-grade.ipynb` and `run_all.py`. Full record: `bib-intensity-grade-build-note.md`.
