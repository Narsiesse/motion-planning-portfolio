// frobi_planner / planner_node
//
// FIRST ROS 2 HOUSING of the FROBI Run 2 planner (see ../../README.md).
// The planner/checker split from the Python builds, moved into ROS
// unchanged in spirit: this node PROPOSES a path, the checker node
// VERIFIES it. They talk only through the "frobi/path" topic.
//
// HONEST SCOPE: the A* below runs on a SIMPLIFIED coarse grid (2 m
// cells) with a small embedded obstacle list (island ellipse + two
// rectangles). It is NOT the full Run 2 raster map from the Python
// builds (frobi-map-run2.py). The node structure is the point of this
// first ROS step; the README states what is real and what is simplified.
//
// Problem (real numbers, from the Run 2 record):
//   yard frame 226 x 95 m, START (92.5, 65.7) at the gate,
//   STOP (67.0, 45.0) per the Nov 13 resurvey.

#include <algorithm>
#include <cmath>
#include <limits>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "nav_msgs/msg/path.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"

namespace frobi
{

// ---- simplified yard model (constants restated in checker_node.cpp) ----
constexpr double kWorldW = 226.0;
constexpr double kWorldH = 95.0;
constexpr double kCell = 2.0;              // metres per cell (coarse on purpose)
constexpr int kGridW = 113;                // 226 / 2
constexpr int kGridH = 48;                 // ceil(95 / 2)
constexpr double kStartX = 92.5, kStartY = 65.7;   // Run 2 START (gate)
constexpr double kStopX = 67.0, kStopY = 45.0;     // Run 2 STOP (resurvey)

// entrance island: ellipse 20 x 10 m centred (91.0, 57.8) — Run 2 template v6
constexpr double kIslandCx = 91.0, kIslandCy = 57.8;
constexpr double kIslandRx = 10.0, kIslandRy = 5.0;
// rectangles {x_min, y_min, x_max, y_max}
constexpr double kRects[][4] = {
  {104.0, 40.0, 120.15, 42.6},   // parked combo, simplified block (16.15 x 2.6 m)
  {74.3, 1.0, 76.9, 17.15}       // one docked trailer at the face, simplified block
};

bool point_blocked(double x, double y)
{
  const double ex = (x - kIslandCx) / kIslandRx;
  const double ey = (y - kIslandCy) / kIslandRy;
  if (ex * ex + ey * ey <= 1.0) { return true; }
  for (const auto & r : kRects) {
    if (x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]) { return true; }
  }
  return false;
}

bool cell_blocked(int cx, int cy)
{
  return point_blocked((cx + 0.5) * kCell, (cy + 0.5) * kCell);
}

// Grid A* (8-connected, no corner cutting, octile heuristic).
// Returns the cell path start..goal, or an empty vector if none exists.
std::vector<std::pair<int, int>> astar(int sx, int sy, int gx, int gy)
{
  const int W = kGridW, H = kGridH;
  auto idx = [&](int x, int y) { return y * W + x; };
  auto heuristic = [&](int x, int y) {
      const int dx = std::abs(x - gx), dy = std::abs(y - gy);
      const int mn = std::min(dx, dy), mx = std::max(dx, dy);
      return (mx - mn) + mn * std::sqrt(2.0);
    };

  const double INF = std::numeric_limits<double>::infinity();
  std::vector<double> g(W * H, INF);
  std::vector<int> came(W * H, -1);
  std::vector<char> closed(W * H, 0);

  using Node = std::tuple<double, double, int>;  // (f, g, cell index)
  std::priority_queue<Node, std::vector<Node>, std::greater<Node>> open;
  g[idx(sx, sy)] = 0.0;
  open.emplace(heuristic(sx, sy), 0.0, idx(sx, sy));

  const int DIRS[8][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1},
    {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

  while (!open.empty()) {
    auto [f, gc, cur] = open.top(); open.pop();
    (void)f;
    if (closed[cur]) { continue; }
    closed[cur] = 1;
    const int cx = cur % W, cy = cur / W;
    if (cx == gx && cy == gy) {
      std::vector<std::pair<int, int>> path;
      for (int c = cur; c != -1; c = came[c]) {
        path.emplace_back(c % W, c / W);
      }
      std::reverse(path.begin(), path.end());
      return path;
    }
    for (const auto & d : DIRS) {
      const int nx = cx + d[0], ny = cy + d[1];
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) { continue; }
      if (cell_blocked(nx, ny)) { continue; }
      const bool diag = (d[0] != 0 && d[1] != 0);
      if (diag && (cell_blocked(cx + d[0], cy) || cell_blocked(cx, cy + d[1]))) {
        continue;  // no corner cutting
      }
      const double step = diag ? std::sqrt(2.0) : 1.0;
      const double ng = gc + step;
      const int ni = idx(nx, ny);
      if (ng < g[ni]) {
        g[ni] = ng;
        came[ni] = cur;
        open.emplace(ng + heuristic(nx, ny), ng, ni);
      }
    }
  }
  return {};
}

}  // namespace frobi

class PlannerNode : public rclcpp::Node
{
public:
  PlannerNode()
  : Node("frobi_planner")
  {
    pub_ = create_publisher<nav_msgs::msg::Path>("frobi/path", 10);

    const int sx = static_cast<int>(frobi::kStartX / frobi::kCell);
    const int sy = static_cast<int>(frobi::kStartY / frobi::kCell);
    const int gx = static_cast<int>(frobi::kStopX / frobi::kCell);
    const int gy = static_cast<int>(frobi::kStopY / frobi::kCell);
    cells_ = frobi::astar(sx, sy, gx, gy);

    path_ = to_path(cells_);
    double length = 0.0;
    for (size_t i = 1; i < path_.poses.size(); ++i) {
      const auto & a = path_.poses[i - 1].pose.position;
      const auto & b = path_.poses[i].pose.position;
      length += std::hypot(b.x - a.x, b.y - a.y);
    }
    if (cells_.empty()) {
      RCLCPP_ERROR(get_logger(),
        "FROBI planner: NO PATH on the simplified grid from START (%.1f, %.1f) "
        "to STOP (%.1f, %.1f). Publishing the empty path; the checker will judge it.",
        frobi::kStartX, frobi::kStartY, frobi::kStopX, frobi::kStopY);
    } else {
      RCLCPP_INFO(get_logger(),
        "FROBI planner: path found on simplified grid — %zu cells, %.1f m of "
        "cell-centre line, START (%.1f, %.1f) -> STOP (%.1f, %.1f). "
        "Publishing on frobi/path at 1 Hz.",
        cells_.size(), length, frobi::kStartX, frobi::kStartY,
        frobi::kStopX, frobi::kStopY);
    }

    timer_ = create_wall_timer(
      std::chrono::seconds(1),
      [this]() {
        path_.header.stamp = now();
        pub_->publish(path_);
      });
  }

private:
  nav_msgs::msg::Path to_path(const std::vector<std::pair<int, int>> & cells)
  {
    nav_msgs::msg::Path p;
    p.header.frame_id = "map";
    for (const auto & c : cells) {
      geometry_msgs::msg::PoseStamped ps;
      ps.header.frame_id = "map";
      ps.pose.position.x = (c.first + 0.5) * frobi::kCell;
      ps.pose.position.y = (c.second + 0.5) * frobi::kCell;
      ps.pose.position.z = 0.0;
      ps.pose.orientation.w = 1.0;
      p.poses.push_back(ps);
    }
    return p;
  }

  rclcpp::Publisher<nav_msgs::msg::Path>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  std::vector<std::pair<int, int>> cells_;
  nav_msgs::msg::Path path_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<PlannerNode>());
  rclcpp::shutdown();
  return 0;
}
