# LiDAR nuScenes union — the detector under a wider category ruler

The nuScenes-mini detections re-graded under two category rulers: the original ruler, scoring Car against the car category alone, and a union ruler scoring Car against cars, trucks, buses, trailers, and construction vehicles together.

The reproduction gate passed on every row. Under the union ruler at the 0.30 reference and IoU 0.5, Car scored 135 TP against the original ruler's 132, with precision 0.00725689404934688 and recall 0.029411764705882353, against the original ruler's precision 0.0070967741935483875 and recall 0.03260869565217391. Pedestrian and Cyclist rows were identical under both rulers.

Entry point: `lidar-nuscenes-union-local.ipynb`. Full record: `lidar-nuscenes-union-build-note.md`; run summary in `lidar-nuscenes-union-summary-his-run-nov29.json`.
