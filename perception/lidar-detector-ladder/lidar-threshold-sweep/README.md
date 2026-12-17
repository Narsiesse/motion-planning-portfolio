# LiDAR threshold sweep — choosing the operating point

The accuracy-graded detector swept across 17 reporting thresholds, with per-class operating points chosen by a stated rule: the highest threshold that keeps recall at or above a per-class floor.

The picks: Car 0.40, at precision 0.701 and recall 0.962 (from 0.629 / 0.979 at the 0.30 reference); Pedestrian 0.35, at precision 0.274 and recall 0.708 (from 0.211 / 0.719); Cyclist 0.40, at precision 0.500 and recall 0.917 (from 0.275 / 0.917). The sweep was measured on the 115 of 300 KITTI frames admitted by the pillar cap.

Entry point: `lidar-threshold-sweep.ipynb`. Full record: `lidar-threshold-sweep-build-note.md`.
