# Lane 2 — Camera flags to LiDAR pseudo-labels to detector movement

Lane 2 consumes Lane 1B's teacher outputs, lifts the `animal` and `person` flags into LiDAR 3D space as pseudo-labels, trains the detector with the accepted pool merged as Pedestrian positives, and grades the movement on frozen validation data. Its pre-registered bars include lift recall \u2265 0.50 and validation Pedestrian distance recall \u2265 0.268 against a Run 6 baseline of 0.2483.

This folder contains the built notebook and its verification checks; no run result is recorded in this folder.

Entry point: `lidar-fencebreak-lane2.ipynb`. Full records: `lane2-build-note.md` and `lane2-design-note.md`.
