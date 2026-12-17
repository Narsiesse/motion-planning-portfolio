# LiDAR persistence filter — trust only what stays

A persistence filter over the tracking output: a detection is reported only once its track has been observed for K frames. The filter is priced structurally on KITTI odometry sequence 00 — what it removes, what the surviving stream is made of, and the delay it costs — at K = 1, 2, and 3.

At K = 3 the filter removed 0.082 of the Car stream, 0.646 of Pedestrian, and 0.791 of Cyclist; every removal came from tracks of length 1–2. The persistent share of the reported stream rose to 0.967 for Car, 0.450 for Pedestrian, and 0.474 for Cyclist. The delay cost at K = 3 was 8.3% of persistent-core sightings delivered late. All six registered predictions held.

Entry point: `lidar-persistence.ipynb`. Full record: `lidar-persistence-build-note.md`; run outputs in `colab-outputs-nov25/`.
