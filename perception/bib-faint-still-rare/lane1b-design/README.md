# Lane 1B — Design: pedestrian-only teacher to LiDAR pseudo-labels

This folder contains the design for Lane 1B: whether the camera-trap teacher's `animal` and `person` flags alone, lifted into LiDAR 3D space as Pedestrian-class pseudo-labels on the train partition only, can measurably move the frozen validation Pedestrian grade when the detector is trained with those pseudo-labels added.

The design specifies the five-step lift, the pre-registered predictions (FB1B), the kill criteria, the data and compute estimate, and the dependency and queue position. It contains no build and no run result.

Record: `lane1b-design-note.md`.
