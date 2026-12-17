# LiDAR tracking fix — ego-motion compensation and predict-then-match

The minimal tracker repaired and re-graded in three arms: the original sensor-frame matcher, an ego-motion-compensated matcher, and ego-motion compensation plus predict-then-match, all against the baseline the first arm must reproduce exactly.

Total tracks: arm A 320, arm B 266, arm C 275. For Car, lost deaths fell from 152 in arm A to 102 in arm B and 114 in arm C; Car tracks fell from 181 to 129 in arm B, and the share of Car detections in tracks of length 5 or more rose from 88.7% to 93.2%. Median Car track length was 2 in all three arms.

Entry point: `lidar-tracking-fix.ipynb`. Full record: `lidar-tracking-fix-build-note.md`.
