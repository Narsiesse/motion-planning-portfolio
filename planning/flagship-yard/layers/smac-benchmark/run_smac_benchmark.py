# =====================================================
# RUN - Dec 7, 2026, Ubuntu 24.04 VM, ROS 2 Jazzy + Nav2
# =====================================================
# The ROS-side runner for the Smac benchmark. It runs
# on the install machine, AFTER the map server and the planner
# server are up with this package's files:
#
#   yard_map.yaml / yard_map.pgm  -> nav2_map_server
#   smac_params.yaml              -> nav2_planner
#                                    (planner_server)
#
# The full bring-up commands are in README.md
# ("Completing the Smac row after the install").
#
# What it does, once ROS is up:
#   1. Sends ONE ComputePathToPose request to the
#      planner server: START (92.5, 65.7) -> STOP
#      (67, 45) on the exported yard, planner
#      "GridBased" (the Smac Hybrid A* of
#      smac_params.yaml).
#   2. Writes the returned path to smac_path.csv
#      beside this file: one row per pose,
#      x, y, heading_deg, in the MODEL frame (the
#      export's origin makes ROS map coordinates
#      identical to model coordinates).
#   3. benchmark.py then grades that CSV with his
#      combo judge and fills in the third row.
#
# THE HEADINGS ON THE REQUEST, stated plainly:
# Nav2 plans to a POSE - position AND heading; it
# cannot take the bare cell goal his own planners
# were asked for. Start heading is east (0 deg),
# the same convention as the local lanes. Goal
# heading is north (90 deg): the facing his job
# needs at STOP, because the truck reverses south
# from STOP into B7 (the facing goal of
# planner-finds-the-turn). The difference from the
# local lanes' bare goal is a stated caveat of the
# benchmark, not a hidden advantage.
import math
import os
import sys

try:
    import rclpy
    from rclpy.action import ActionClient
    from rclpy.node import Node
    from geometry_msgs.msg import PoseStamped
    from nav2_msgs.action import ComputePathToPose
except ImportError:
    print("rclpy / nav2_msgs not available - this "
          "runner needs a ROS 2 + Nav2 install. "
          "See README.md, 'Completing the "
          "Smac row after the install'.")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
START_XY = (92.5, 65.7)     # START_PT, model frame
STOP_XY = (67.0, 45.0)      # STOP_PT, model frame
START_YAW = 0.0             # east
GOAL_YAW = math.pi / 2.0    # north - see header
PLANNER_ID = "GridBased"


def make_pose(x, y, yaw, frame="map"):
    pose = PoseStamped()
    pose.header.frame_id = frame
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.position.z = 0.0
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                      1.0 - 2.0 * (q.y * q.y
                                   + q.z * q.z))


class SmacBenchmarkRunner(Node):
    def __init__(self):
        super().__init__("smac_benchmark_runner")
        self.client = ActionClient(
            self, ComputePathToPose,
            "compute_path_to_pose")

    def run(self):
        if not self.client.wait_for_server(
                timeout_sec=30.0):
            self.get_logger().error(
                "compute_path_to_pose action server "
                "not available - is the planner "
                "server up and activated?")
            return 1
        goal = ComputePathToPose.Goal()
        goal.start = make_pose(START_XY[0],
                               START_XY[1], START_YAW)
        goal.goal = make_pose(STOP_XY[0], STOP_XY[1],
                              GOAL_YAW)
        goal.planner_id = PLANNER_ID
        goal.use_start = True
        send = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send)
        handle = send.result()
        if not handle.accepted:
            self.get_logger().error("goal rejected")
            return 1
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(
            self, result_future)
        result = result_future.result().result
        poses = result.path.poses
        if not poses:
            self.get_logger().error(
                "planner returned an empty path")
            return 1
        plan_s = (result.planning_time.sec
                  + result.planning_time.nanosec
                  / 1e9)
        out = os.path.join(HERE, "smac_path.csv")
        length = 0.0
        with open(out, "w") as f:
            f.write(f"# planning_time_s: "
                    f"{plan_s:.4f}\n")
            f.write("x,y,heading_deg\n")
            prev = None
            for p in poses:
                x = p.pose.position.x
                y = p.pose.position.y
                hd = math.degrees(
                    yaw_of(p.pose.orientation))
                f.write(f"{x:.3f},{y:.3f},"
                        f"{hd:.2f}\n")
                if prev is not None:
                    length += math.hypot(
                        x - prev[0], y - prev[1])
                prev = (x, y)
        self.get_logger().info(
            f"Smac path: {len(poses)} poses, "
            f"{length:.2f} m, planning time "
            f"{plan_s:.4f} s -> {out}")
        self.get_logger().info(
            "Now run benchmark.py - it grades this "
            "CSV with the combo judge and fills in "
            "the Smac row.")
        return 0


def main():
    rclpy.init()
    node = SmacBenchmarkRunner()
    try:
        code = node.run()
    finally:
        node.destroy_node()
        rclpy.shutdown()
    sys.exit(code)


if __name__ == "__main__":
    main()
