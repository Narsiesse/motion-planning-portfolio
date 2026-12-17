# LiDAR 3D Object Detection — PointPillars

A pretrained PointPillars detector, exported to ONNX, runs on one KITTI frame of Velodyne point-cloud data. Nothing is trained in this notebook, and its summary records counts for that one frame, with no accuracy metric computed.

Result: the frame contained 17238 points. At a score threshold of 0.3, the detector kept 11 detections: Car 10, Pedestrian 1, Cyclist 0.

Entry point: `lidar-3d-detection.ipynb`.
