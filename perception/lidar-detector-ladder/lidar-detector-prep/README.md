# LiDAR detector — data preparation

Data preparation for the project's own detector: the 300-frame KITTI object slice is pillarized and its labels encoded as centre-based training targets, with a checker that decodes the targets back and compares them against the original labels.

Encoded totals: Car 1,077, Pedestrian 141, Cyclist 71, over a 240 train / 60 validation split; 185 frames were cap-sampled. The checker matched Car 86/86, Pedestrian 10/10, and Cyclist 3/3, with worst centre error 3.257012765246649e-09 m and worst matched IoU 0.999999840828553. Desk, Colab, and PC runs reproduced the same figures.

Entry points: `lidar-detector-prep-local.ipynb`, `lidar-detector-prep-colab.ipynb`, and the script vehicle `lidar-detector-prep-run.py`. Full record: `lidar-detector-prep-build-note.md`; run summaries in `colab-outputs-nov26/` and `pc-outputs-nov26/`.
