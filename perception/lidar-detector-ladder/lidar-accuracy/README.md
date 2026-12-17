# LiDAR accuracy — PointPillars graded against KITTI labels

The published PointPillars detector, unchanged, run over 300 frames of the KITTI object training set and graded against the human labels for those frames: precision and recall per class at IoU 0.5 and 0.7.

The pillar cap admitted 115 of 300 frames. On the admitted frames at IoU 0.5, all labels: Car precision 0.629, recall 0.979; Pedestrian precision 0.211, recall 0.719; Cyclist precision 0.275, recall 0.917. At IoU 0.7, Car precision 0.601, recall 0.938.

Entry point: `lidar-accuracy.ipynb`. Full record: `lidar-accuracy-build-note.md`.
