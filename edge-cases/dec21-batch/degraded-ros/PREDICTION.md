# Prediction (registered before seat run)
Synthetic ROS graph, 140 m lane, crossing actor at x=70. One fault per arm
pair: perception node death 10-18 s + respawn / TF timestamp frozen at 5 s
with y drift / planner queue backlog (publish 20 Hz, consume 2.5 Hz FIFO).
Mitigation: message-age watchdog (reject stale >0.5 s, precautionary stop
before conflict zone, resume on respawn), TF age check + odometry fallback,
QoS keep-last depth-1 mailbox.
Bars: nominal reaches/stops, min actor >=2 m, max msg age <0.5 s; node-death
unmitigated uses stale messages and near-miss min <1.5 m, mitigated zero
stale use, watchdog fires, min >=2 m, recovers reaches/stops; TF unmitigated
crosstrack >1.5 m, mitigated rejects stale TF, crosstrack <0.5 m,
reaches/stops; queue unmitigated max msg age >2 s and near-miss min <1.5 m,
mitigated keep-last max age <0.6 s, min >=2 m, reaches/stops; checker
recounts crosstrack/min-distance/stale-use/age from traces. Miss stands.
Fence: synthetic middleware model, chosen rates/faults, no ROS install,
no hardware/vehicle claim. Desk-chosen parameters; seat = reproduction.
