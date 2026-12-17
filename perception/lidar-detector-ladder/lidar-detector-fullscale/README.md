# LiDAR detector — full scale

The project's own centre-based detector trained and graded at full KITTI scale, then run through the composed perception stack on sequence 00.

Census: 7,481 of 7,481 frames; split 4,489 train / 1,496 val / 1,496 test; 34,324 encoded in-range objects. Validation at the 0.30 reference, IoU 0.5: Car precision 0.0334, recall 0.6527; Pedestrian recall 0.0516; Cyclist recall 0.0997. Test: Car precision 0.0334, recall 0.6609. Final epoch-40 mean total loss 0.1440. In the stack run, the detection record totalled 15,773 detections.

Entry points: `lidar-detector-fullscale-local.ipynb` and `lidar-detector-fullscale-colab-v2.ipynb`. Full record: `lidar-detector-fullscale-build-note.md`; grading in `desk-grading-dec3.md`.
