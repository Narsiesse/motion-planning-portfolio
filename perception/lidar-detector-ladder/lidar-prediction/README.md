# LiDAR motion prediction — forecasting detections

Short-horizon motion prediction from raw detections: detections are chained across frames, a two-point constant-velocity forecast is made for each chain, and its error is graded against a zero-velocity baseline at horizons of 1, 3, and 5 frames.

For Car (n = 1,339 / 1,208 / 1,102 at +1 / +3 / +5), constant-velocity median error was 0.162 m at +1, 0.376 m at +3, and 0.612 m at +5, against zero-velocity medians of 0.854 m, 2.528 m, and 4.197 m. The run reproduced the sequence record exactly: 178 frames run, 22 skipped, totals 1,625 Car / 113 Pedestrian / 91 Cyclist.

Entry point: `lidar-prediction.ipynb`. Full record: `lidar-prediction-build-note.md`.
