# Prediction (registered before seat run)
One variable: optimizer. Same unicycle dynamics, rollout cost
(path-align/dist, obstacle clearance, progress), horizon 1.2 s, limits.
DWB arm = dynamic-window (v,w) grid, constant-command rollouts, best wins.
MPPI arm = 120 sampled control sequences, exponential cost weighting,
nominal-sequence update with smoothing, seed 20261221.
Scenarios: 48 m sine path, 3 near-path obstacles; dynamic variant swaps
the middle obstacle for a triggered crossing actor (ego x>18, vy=-0.75).
Predicted trade-off: DWB cheaper per step and tighter crosstrack;
MPPI larger min clearance in both scenarios; both reach/stop, zero hits,
crosstrack <1 m. Bars in runner; miss stands.
Desk-chosen parameters; seat run is reproduction, not independent sample.
