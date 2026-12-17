# LiDAR track bridging — coasting through detector dropouts

A single notebook that prices track bridging in the composed matcher: a track stays eligible for re-matching for extra frames after losing its detection, so a flickering detection stream yields fewer, longer tracks. The notebook sweeps the extra allowance over G = 0, 1, 2, 3, 5 in both matcher arms, derives bridge events from the recorded assignments, and writes a summary and outputs archive.

The folder contains the notebook only. It takes its input record from files placed beside it (the system run's detection archive or the composed run's detections file) and stops with a named message if neither is present. No run summary or graded result is recorded in this folder.

Entry point: `lidar-track-bridging.ipynb`.
