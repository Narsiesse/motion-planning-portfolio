# Scan Matching on Real KITTI Scans

ICP and NDT run on real Velodyne scans from KITTI odometry sequence 00, over 60 consecutive frame pairs (frames 1220-1280), graded against the benchmark's ground-truth poses.

Result: ICP with identity initialisation recorded rotation error median 0.097 degrees and translation error median 0.066 m, with 0 diverged pairs. NDT with identity initialisation recorded yaw error median 0.017 degrees and horizontal translation error median 0.029 m.

Entry point: `scan-matching-kitti.ipynb`.
