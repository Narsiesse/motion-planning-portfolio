# LiDAR nuScenes-mini — the detector on a second dataset family

The full-scale detector, as-is, run over nuScenes-mini (10 scenes, 404 key frames) and graded with the unchanged Layer-3 machinery — a second-family measurement of a KITTI-trained detector.

At the 0.30 reference threshold and IoU 0.5: Car precision 0.0070967741935483875, recall 0.03260869565217391 (132 TP, 18,468 FP, 3,916 FN); Pedestrian precision 0.0003497726477789437, recall 0.0008818342151675485; Cyclist precision 0.00024319066147859923, recall 0.0035087719298245615.

Entry points: `lidar-nuscenes-mini-local.ipynb` and `lidar-nuscenes-mini-colab.ipynb`. Full record: `lidar-nuscenes-mini-build-note.md`; run summary in `lidar-nuscenes-mini-summary-his-run-nov29.json`.
