# LiDAR persistence, labelled — the filter graded on town frames

The persistence filter graded against labels on 250 consecutive frames of KITTI tracking sequence 0015, read through the seeded pillar-sampling pipeline so that all 250 frames are admitted: 250 of 250 ran, 0 skipped.

At IoU 0.5, moving from K = 1 to K = 3: Car precision 0.431 → 0.501 with recall 0.885 → 0.876; Pedestrian precision 0.205 → 0.242 with recall 0.505 → 0.491; Cyclist precision 0.232 → 0.309 with recall 0.421 → 0.411. At K = 3, 7.1% of K = 1 true sightings were delivered late.

Entry point: `lidar-persistence-labelled.ipynb`. Full record: `lidar-persistence-labelled-build-note.md`.
