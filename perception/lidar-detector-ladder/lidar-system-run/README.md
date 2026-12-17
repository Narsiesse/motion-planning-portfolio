# LiDAR system run — the full stack on sequence 00

The full-scale detector feeding the complete perception stack — per-class thresholds, both matcher arms, the Kalman arm, and the persistence accounting — run over the 200 frames of KITTI odometry sequence 00, with a regression harness over the run's outputs.

The detection record totalled 15,773 at the 0.30 threshold (Car 9,711, Pedestrian 3,562, Cyclist 2,500); at the stack picks the stream carried Car 7,912, Pedestrian 3,180, and Cyclist 1,796. The plain matcher produced 1,998 Car tracks; the ego-compensated matcher produced 1,730 Car tracks with 1,659 lost deaths and median Car track length 2.0. Sequence 00 carries no labels, so the run is graded structurally: no precision or recall is computed.

Entry points: `lidar-system-run-local.ipynb` and `lidar-system-run-colab.ipynb`. Full record: `lidar-system-run-build-note.md`; run summaries in `lidar-system-run-summary-his-run-nov29.json` and `lidar-system-run-summary-his-run2-harness-complete-nov29.json`.
