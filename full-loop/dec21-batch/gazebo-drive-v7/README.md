# Gazebo drive v7 (overlay)
Unzip OVER ~/gazebo-drive-dec21 on the VM (v1 yard_map/yard_core/
poses/nav2_params stay). Replaces runner, world, bridge.
Fixes goal orbit + blocked clips + 301 s; PosePublisher on model.
Bars unchanged. See PREDICTION.md.


V4 fix: base_link raised 0.12 m, base cylinder length 0.2 m so it no longer rests on ground plane anchoring robot while wheel odometry integrates. Consistency gate: odom displacement >5 m with true displacement <25% aborts BLOCKED_POSE_INCONSISTENT. Bars unchanged.
V4: casters + explicit friction + self_collide off + lighter base;
v3 ratio 0.249 wheel-slip/body-drag fix. Bars unchanged.

V7: terminal waypoint (63.5,3.5) then vertical descent, avoids [62,1]. Bars unchanged.
