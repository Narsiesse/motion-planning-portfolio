// frobi_planner / checker_node
//
// FIRST ROS 2 HOUSING of the FROBI checker (see ../../README.md).
// Subscribes to "frobi/path" and VERIFIES the planner's proposal —
// the independent-checker half of the project's standing discipline:
// the planner proposes, the checker verifies, neither grades its own work.
//
// Checks (basic rules, by design — this is the first ROS step):
//   1. the path is non-empty (at least 2 poses);
//   2. steps are continuous (no jump larger than kMaxStep between
//      consecutive poses);
//   3. no pose lies inside the obstacle list (the checker's OWN
//      restatement of the simplified obstacle numbers below);
//   4. the first pose is near the Run 2 START and the last near STOP.
// Logs PASS, or FAIL with every reason found.
//
// HONEST SCOPE: the obstacle numbers are the same simplified values the
// planner used (island ellipse + two rectangles), restated here so the
// checking logic is independent code. The full Run 2 combo evaluator
// (footprint / articulation / grass / curb) is a separate C++ build
// (cpp-frobi/checker-evaluator), not this node.

#include <cmath>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "nav_msgs/msg/path.hpp"

namespace frobi_check
{

// ---- the checker's own copy of the simplified yard numbers ----
constexpr double kStartX = 92.5, kStartY = 65.7;   // Run 2 START (gate)
constexpr double kStopX = 67.0, kStopY = 45.0;     // Run 2 STOP (resurvey)
constexpr double kIslandCx = 91.0, kIslandCy = 57.8;
constexpr double kIslandRx = 10.0, kIslandRy = 5.0;
constexpr double kRects[][4] = {
  {104.0, 40.0, 120.15, 42.6},   // parked combo, simplified block
  {74.3, 1.0, 76.9, 17.15}       // one docked trailer, simplified block
};
constexpr double kMaxStep = 3.0;        // 2 m cell diagonal is 2.83 m
constexpr double kEndpointTol = 4.0;    // cell-centre snapping allowance

bool point_in_obstacle(double x, double y)
{
  const double ex = (x - kIslandCx) / kIslandRx;
  const double ey = (y - kIslandCy) / kIslandRy;
  if (ex * ex + ey * ey <= 1.0) { return true; }
  for (const auto & r : kRects) {
    if (x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]) { return true; }
  }
  return false;
}

}  // namespace frobi_check

class CheckerNode : public rclcpp::Node
{
public:
  CheckerNode()
  : Node("frobi_checker")
  {
    sub_ = create_subscription<nav_msgs::msg::Path>(
      "frobi/path", 10,
      [this](const nav_msgs::msg::Path & msg) { check(msg); });
    RCLCPP_INFO(get_logger(), "FROBI checker: listening on frobi/path.");
  }

private:
  void check(const nav_msgs::msg::Path & msg)
  {
    std::vector<std::string> failures;
    const auto & poses = msg.poses;

    // 1. non-empty
    if (poses.size() < 2) {
      failures.push_back("path is empty or a single pose");
    }

    double length = 0.0;
    for (size_t i = 0; i < poses.size(); ++i) {
      const double x = poses[i].pose.position.x;
      const double y = poses[i].pose.position.y;
      // 3. obstacle
      if (frobi_check::point_in_obstacle(x, y)) {
        failures.push_back(
          "pose " + std::to_string(i) + " at (" + std::to_string(x) + ", " +
          std::to_string(y) + ") lies inside an obstacle");
      }
      // 2. continuity
      if (i > 0) {
        const double px = poses[i - 1].pose.position.x;
        const double py = poses[i - 1].pose.position.y;
        const double d = std::hypot(x - px, y - py);
        length += d;
        if (d > frobi_check::kMaxStep) {
          failures.push_back(
            "step " + std::to_string(i) + " jumps " + std::to_string(d) +
            " m (max " + std::to_string(frobi_check::kMaxStep) + ")");
        }
      }
    }

    // 4. endpoints
    if (poses.size() >= 2) {
      const auto & a = poses.front().pose.position;
      const auto & b = poses.back().pose.position;
      if (std::hypot(a.x - frobi_check::kStartX, a.y - frobi_check::kStartY) >
        frobi_check::kEndpointTol)
      {
        failures.push_back("first pose is not near the Run 2 START");
      }
      if (std::hypot(b.x - frobi_check::kStopX, b.y - frobi_check::kStopY) >
        frobi_check::kEndpointTol)
      {
        failures.push_back("last pose is not near the Run 2 STOP");
      }
    }

    if (failures.empty()) {
      RCLCPP_INFO(get_logger(),
        "FROBI CHECK: PASS — %zu poses, %.1f m, steps continuous, "
        "no pose inside an obstacle, endpoints at START/STOP.",
        poses.size(), length);
    } else {
      for (const auto & f : failures) {
        RCLCPP_ERROR(get_logger(), "FROBI CHECK: FAIL — %s", f.c_str());
      }
    }
  }

  rclcpp::Subscription<nav_msgs::msg::Path>::SharedPtr sub_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CheckerNode>());
  rclcpp::shutdown();
  return 0;
}
