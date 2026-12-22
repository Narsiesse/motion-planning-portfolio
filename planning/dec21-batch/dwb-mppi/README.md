# DWB vs MPPI local controllers
Synthetic reimplementation of the two method kinds (Nav2 DWB and MPPI
controllers are the reference kinds): dynamic-window grid search vs
sampled-sequence cost-weighted averaging, identical cost/dynamics so the
optimizer is the only variable. Fence: not the Nav2 plugins, no ROS,
vehicle, or hardware claim; chosen path/obstacles/weights.
Independent checker recounts crosstrack/clearance/smoothness from traces.
