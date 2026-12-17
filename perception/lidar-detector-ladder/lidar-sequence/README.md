# LiDAR sequence evaluation — PointPillars over 200 frames

The published PointPillars detector run over 200 consecutive frames of KITTI odometry sequence 00, measuring the stability of its per-frame detection counts over a continuous drive.

178 frames ran and 22 were skipped at the model's 10,000-pillar input cap (frames 000088–000109). Kept detections: mean 10.28, median 10, range 4–15, with no zero-detection frames; totals 1,625 Car / 113 Pedestrian / 91 Cyclist.

Entry point: `lidar-sequence.ipynb`. Full record: `lidar-sequence-build-note.md`.
