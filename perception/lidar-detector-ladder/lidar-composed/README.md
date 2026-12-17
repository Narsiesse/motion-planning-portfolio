# LiDAR composed perception run — the stack assembled

The stack's three selected improvements — swept per-class thresholds, the ego-motion-compensated matcher, and the persistence filter at K = 3 — assembled and run together on the cap-fix record of KITTI odometry sequence 00 (200 frames).

The record reproduced the cap-fix record on all 200 frames, totals 1,941 Car / 124 Pedestrian / 99 Cyclist at the 0.30 threshold. With thresholds applied, the plain matcher produced 262 tracks; the ego-compensated matcher produced 181 tracks and cut Car lost deaths from 168 to 87, with median Car track length 5. At K = 3 the persistence filter removed 0.029 of the Car stream, 0.614 of Pedestrian, and 0.808 of Cyclist, at a delay cost of 6.3% of persistent-core sightings.

Entry point: `lidar-composed.ipynb`. Full record: `lidar-composed-build-note.md`; run outputs in `colab-outputs-nov26/`.
