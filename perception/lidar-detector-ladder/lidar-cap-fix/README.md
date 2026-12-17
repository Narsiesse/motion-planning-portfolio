# LiDAR pillar-cap fix — reading the skipped frames

A bounded change to the sequence pipeline: frames that exceed the model's 10,000-pillar input are read through seeded pillar sampling instead of being skipped, leaving every other frame's processing unchanged.

Run over the 200-frame sequence: 200 frames run, 22 sampled, 0 skipped. The 178 unsampled frames matched the baseline frame by frame with 0 differing. Whole-run totals were 1,941 Car / 124 Pedestrian / 99 Cyclist, with kept counts at mean 10.82 and median 11. The 22 sampled frames kept a median of 15.0 detections, range 11–18.

Entry point: `lidar-cap-fix.ipynb`. Full record: `lidar-cap-fix-build-note.md`.
