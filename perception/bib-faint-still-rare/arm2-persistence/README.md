# Arm 2 — Persistence over detector candidates

Arm 2 tests a k-of-n evidence rule (k = 3, n = 5, gate 5.0 m) over the detector's sub-threshold candidate stream on the frozen CADC winter test partition, and measures the recall and precision change against the per-frame baseline.

Result: 14 drives, 1,353 frames. Distance recall rose from 0.490 to 0.579 for Car (+0.089) and from 0.100 to 0.216 for Pedestrian (+0.116); Car precision fell from 0.450 to 0.232. The rule added 14,610 detections, with a median promotion latency of 2 frames. The animal received 0 hits: candidates within 2.0 m of its centre numbered 0 in all 26 LiDAR-visible frames. Prediction score: 5 held, 1 missed.

Entry point: `edge-case-persistence.py`. Full record: `edge-case-persistence-build-note.md`.
