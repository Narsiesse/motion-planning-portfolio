# LiDAR Kalman tracking — a filtered velocity in the matcher

The tracking matcher extended with a per-track Kalman-filtered velocity, compared in three arms on the composed record: thresholds with the plain matcher, with ego-motion compensation, and with ego-motion compensation plus the Kalman prediction.

Total tracks: arm A 262, arm B 181, arm C 182. For Car, lost deaths were 168 in arm A, 87 in arm B, and 88 in arm C; median Car track length was 5 in both arms B and C, and the share of Car detections in tracks of length 5 or more was 0.966 in arm B and 0.965 in arm C. Pedestrian and Cyclist results were identical in arms B and C on every field.

Entry points: `lidar-kalman-tracking.ipynb` and `lidar-kalman-tracking-run.py`. Full record: `lidar-kalman-tracking-build-note.md`.
