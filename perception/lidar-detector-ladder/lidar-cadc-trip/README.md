# LiDAR CADC trip — the full-scale detector in winter conditions

The full-scale detector, unmodified, graded on the frozen CADC winter test split under the Layer-3 grading protocol.

The desk run recorded in `desk-run-0079/lidar-cadc-trip-summary.json` graded 84 frames. At the 0.3 reference threshold and IoU 0.5: Car precision 0.0203, recall 0.4312 (141 TP, 6,820 FP, 186 FN); Pedestrian precision 0.0, recall 0.0; Cyclist precision 0.0, recall 0.0. At the stack picks, Car precision 0.0261, recall 0.4312.

Entry point: `lidar-cadc-trip.py`. Full record: `lidar-cadc-trip-build-note.md`.
