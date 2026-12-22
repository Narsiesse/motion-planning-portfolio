# Degraded ROS graph (synthetic)
ROS-style nodes/topics modelled in pure stdlib Python on a 140 m lane with a
crossing actor: perception publishes actor pose, TF publishes ego pose,
planner consumes and yields. Seven arms: nominal; perception node death
(unmitigated/mitigated); stale TF with drift (unmitigated/mitigated);
planner queue backlog (unmitigated FIFO / mitigated QoS keep-last depth 1).
Mitigation = message-age watchdog with precautionary stop and resume after
node respawn, TF age rejection with odometry fallback, keep-last mailbox.
Interview sentence (labelled synthetic): "I modelled a degraded ROS graph -
node death, stale TF, and queue backlog - measured stale-message use and
near-misses, and graded age watchdogs, TF rejection, and keep-last QoS
against registered bars."
Fence: synthetic middleware model only; chosen rates/faults; no ROS
install, hardware, or vehicle claim. Pure stdlib, deterministic.
