# LiDAR tracking — from detections to objects

A minimal tracker — per-class greedy nearest-centre association with a 2.0 m gate and death after 3 consecutive misses — applied to the PointPillars detections over the 200-frame sequence, stitching per-frame boxes into tracks.

The run chained 1,829 detections into 320 unique tracks. Car: 1,625 detections in 181 tracks, median length 2, with 88.7% of Car detections in tracks of length 5 or more. Pedestrian: 113 detections in 74 tracks, median length 1. Cyclist: 91 detections in 65 tracks, median length 1. The detection table reproduced the sequence run digit-for-digit: 178 frames run, 22 skipped.

Entry point: `lidar-tracking.ipynb`. Full record: `lidar-tracking-build-note.md`.
