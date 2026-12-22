# Dec 21 seat-graded batch (generic wording)

Simulation / synthetic only where stated in each pack. No hardware claim.
Graded shuttle-loop figure 9987.4 m unchanged; claim gate BLOCKED.
Road chain: 5060 m out + 5060 m back, model tiles, 8 m declared gaps not driven.
Research count 36/50 unchanged; misses stand, listed below.

## VM
- [PASS] ROS census
- [PASS] Nav2 plan Phase 2
- [PASS] Gazebo drive v7
- [PASS] Yard stages chained 426.47m
- [PASS] Road tiles outbound chain 5060m model
- [PASS] Road return chain 5060m model
- [MISS_STANDS] Return1 v1 oncoming 1.551m
- [BLOCKED] Claim gate BLOCKED 9987.4m unchanged
- [PASS] Stitch ledger 10120m driven 8m declared gaps
- [PASS] Publish chain draft

## 3050
- [PASS] Probabilistic prediction
- [PASS] MPC vs PID
- [PASS] Degraded ROS
- [PASS] Own plugin vs Smac-like
- [PASS] DWB vs MPPI
- [PASS] Patch13 instrument
- [PASS] One-loop integration
- [PASS] Safety shield
- [PASS] Trajectory smoothing
- [PASS] Speed profile
- [PASS] RRT planner
- [PASS] Stanley vs pure-pursuit
- [PASS] Costmap inflation
- [PASS] EKF localization
- [PASS] Occupancy grid
- [PASS] Behaviour tree
- [PASS] State lattice
- [PASS] Dubins path
- [PASS] Dynamic replanning
- [PASS] Particle filter
- [PASS] Frenet planner
- [PASS] HAL synthetic bus mock
- [PASS] Log replay
- [PASS] Latency jitter
- [PASS] Dynamics traction
- [PASS] SITL transfer
- [PASS] Regression v2 26/26
- [MISS_STANDS] Calibration ECE gate
- [MISS_STANDS] Prediction independence
- [MISS_STANDS] Prediction retune tuning bars
- [MISS_STANDS] Prediction tube-cap tuning min

## 3060
- [PASS] NightOwls stage1 ready
- [BLOCKED] NightOwls stage2 v3 install/train

## Fence
Each item: prediction registered first, independent checker, seat run is the claim.
Desk grade for this batch pack: (a) generator/checker ran; seat copy/commit still owed.

<!-- DEC21-CORRECTED-MANIFEST-START -->
## Dec 21 corrected counts
- 43 items: 37 PASS, 5 MISS_STANDS, 1 BLOCKED.
- NightOwls stage 2 PASS: fine-tuned beat pretrained recall at 0.1 FP/image, checker PASS; 36/50 unchanged.
- Calibration ECE gate BAR_MISS stands; calibration bootstrap BLOCKED.
- Claim gate BLOCKED, 9987.4 m unchanged, 8 m declared gaps not driven, no hardware claim.
- Named seat PASS builds kept: one-loop integration, probabilistic prediction, MPC vs PID, degraded ROS, own plugin vs Smac-like, DWB vs MPPI, Patch13 instrument, safety shield, trajectory smoothing, speed profile, RRT planner, Stanley vs pure pursuit, costmap inflation, EKF localization, occupancy grid, behaviour tree, state lattice, Dubins path, dynamic replanning, particle filter, Frenet planner, HAL, log-replay, latency-jitter, dynamics traction, SITL transfer.
<!-- DEC21-CORRECTED-MANIFEST-END -->
