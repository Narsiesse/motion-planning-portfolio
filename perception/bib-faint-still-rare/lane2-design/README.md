# Lane 2 — Design: camera flags to LiDAR pseudo-labels to detector movement

This folder contains the design for Lane 2: whether camera-space animal and person flags, lifted into LiDAR 3D space as pseudo-labels on the train partition only, can measurably move the frozen validation stand-in grades (Pedestrian, with Cyclist reported) when the detector is trained with those pseudo-labels added.

The design specifies the five-step lift in plain steps, the calibration dependencies, the pre-registered predictions (FB2 and the carried headline set FB-P2 to FB-P5), the kill criteria, the dependency gate, and the data and compute estimate. It contains no build and no run result.

Record: `lane2-design-note.md`.
