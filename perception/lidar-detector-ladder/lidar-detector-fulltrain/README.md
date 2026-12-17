# LiDAR detector — full train

Full training of the project's own centre-based detector (40 epochs configured) with grading under the Layer-3 protocol at the 0.30 reference threshold.

The run recorded in this folder is an 8-epoch prefix of that training, in `desk-run/lidar_detector_fulltrain_summary.json`: total loss fell from 0.5587 at epoch 1 to 0.3500 at epoch 8. The prefix model graded at IoU 0.5, all labels: Car 38 TP / 6,312 FP / 151 FN, precision 0.006, recall 0.201; Pedestrian precision 0.000, recall 0.000; Cyclist precision 0.001, recall 0.188.

Entry points: `lidar-detector-fulltrain-local.ipynb`, `lidar-detector-fulltrain-colab.ipynb`, and the script vehicle `lidar-detector-fulltrain-run.py`. Full record: `lidar-detector-fulltrain-build-note.md`.
