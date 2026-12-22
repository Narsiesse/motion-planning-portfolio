# ROS 2 interface + fault injection — Dec 22, 2026 (VM)

Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt —
*Faint, Still, Rare: night, winter, small animals*. 36 of 50, no adds.
Simulation only; no drivers, no hardware claim. Graded loop 9,987.4 m
unchanged.

The doorway a real vehicle would fill with drivers, defined and graded
in simulation: synthetic publishers (LaserScan/Image/NavSatFix/Imu
shaped, 10 Hz, declared frames lidar_link/camera_link/gnss_link/
imu_link, sensor-data QoS best-effort keep-last) -> fault injector ->
consumer. Consumer rejects messages older than 0.5 s on arrival,
watchdog-stops (cmd_vel zero) when any topic has no fresh message for
0.5 s, recovers automatically on fresh data. Publishes
/interface/cmd_vel and /interface/state.

Arms, one fault variable each, fault window 5-9 s of a 14 s arm:
nominal; drop_burst (all dropped); delay (0.8 s buffer, stamps age
past the 0.5 s bar); stale_stamp (stamp shifted -2.0 s).

Joins the Dec 21 HAL contract + degraded-ROS model + log replay to
real rclpy nodes on the VM seam Nav2 used. Cut by design: stub-only
driver files and recorded-bag replay (no verified bags on hand);
synthetic publishers are the honest version.

Independent checker (checker.py) recounts bars from trace fields only,
never runner verdicts. Desk self-test simulates the same pure logic
plus negative controls; seat JSON is the claim. Census gate: missing
ROS stack writes BLOCKED_MISSING_STACK, installs nothing.
