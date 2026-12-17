# LiDAR return trip — the fine-tuned detector re-graded on KITTI

This project prices what adaptation cost on the original data: the nuScenes fine-tuned detector and the original full-scale detector are both graded on the 1,496-frame KITTI validation split under unchanged machinery, and the deltas are reported.

The folder contains the local notebook and its build note, including the registered predictions and the reproduction gate the original detector's arm must pass. The build note records the desk smoke execution, run with two random-initialisation checkpoints as seam checks. No graded result from the real checkpoints is recorded in this folder.

Entry point: `lidar-return-trip-local.ipynb`. Full record: `lidar-return-trip-build-note.md`.
