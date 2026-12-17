# LiDAR detector — model and smoke train

The project's own centre-based detector model and a 6-epoch smoke train on the prepared KITTI data, graded on 60 validation frames at threshold 0.25.

Total loss fell from 0.5563 at epoch 1 to 0.3778 at epoch 6. Smoke grade: Car matched 132 of 189 labels (0.698), Pedestrian 3 of 28 (0.107), Cyclist 6 of 16 (0.375); 60 of 60 frames produced at least one decoded box, with 8,966 decoded in total.

Entry points: `lidar-detector-train-local.ipynb`, `lidar-detector-train-colab.ipynb`, and the script vehicle `lidar-detector-train-run.py`. Full record: `lidar-detector-train-build-note.md`; run summary in `desk-run/lidar_detector_train_summary.json`.
