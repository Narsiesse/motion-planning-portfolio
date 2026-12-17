# LiDAR beam thinning — pricing reduced sensor density

This project measures what vertical sampling density alone costs the full-scale detector: KITTI frames are thinned from 64 rings to the 32 even rings and the detector is re-graded on the thinned input against the full-ring result.

The folder contains the local notebook and its build note. The build note records the ring-recovery validation on real frames: exactly 64 centres recovered, all 64 rings populated per frame, and even-ring thinning keeping 47.6–49.1% of points. No graded detector result is recorded in this folder.

Entry point: `lidar-beam-thinning-local.ipynb`. Full record: `lidar-beam-thinning-build-note.md`.
