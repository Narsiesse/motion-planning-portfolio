# Lane 1B — Pedestrian-only teacher to LiDAR pseudo-labels

Lane 1B takes the Lane 1 teacher's `animal` and `person` flags only, lifts them into LiDAR 3D space as Pedestrian-class pseudo-labels on the train partition, and measures whether training with those pseudo-labels moves the frozen validation Pedestrian grade. Its pre-registered bars include lift recall \u2265 0.50 and validation Pedestrian distance recall \u2265 0.268 against a Run 6 baseline of 0.2483.

This folder contains the built notebook and its verification checks; no run result is recorded in this folder.

Entry point: `lidar-fencebreak-lane1b.ipynb`. Full records: `lane1b-build-note.md` and `lane1b-design-note.md`.
