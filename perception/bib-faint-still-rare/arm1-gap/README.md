# Arm 1 — The Gap: baseline detection measurement

Arm 1 measures the existing detector, unchanged, on the frozen CADC winter test partition, per class and per condition, and grades the ground-residual (height-above-road) layer as a detector in its own right. It provides the baseline against which the later arms are measured.

Result: 14 drives, 1,353 frames, every frame graded. Car recall was 0.468 (IoU 0.5) and Pedestrian recall was 0.100 (2.0 m gate). The animal in drive 0079 received 0 detector hits in its 19 graded frames, while the residual signal was present in 12 of 19 frames and residual blind clusters matched it in 13 of 19. Blind residual clusters totalled 158,067, of which 143,468 matched no annotated cuboid (106.0 false clusters per frame). Car recall on the 2018_03_07 snow date was 0.152. Prediction score: 5 held, 3 missed, 1 ungradeable.

Entry point: `edge-case-gap.py`. Full record: `edge-case-gap-build-note.md`.
