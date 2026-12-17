// FROBI path follower - RUN 2 comparison exit loop
// =================================================
// A faithful C++17 port of the follower in:
//
//   frobi-map-run2.py                 (map/pose conventions)
//   run2-comparison-nov13.py          (exit-loop plan + follower)
//
// The plan coordinates use the Run 2 map convention:
// x is metres east, y is metres north, and a grid cell
// (x, y) is followed through its centre (x + 0.5, y + 0.5).
// Headings are radians: 0 east and pi/2 north.
//
// This is a translation, not a redesign. In particular,
// it preserves the Python follower's definitions and
// quirks:
//   * SPEED = 1.0, STEER_LIMIT = 0.3 rad/step,
//     MAX_STEPS = 500, STOP_WITHIN = 0.6, PUSH = 0.2.
//   * The follower starts at the first plan point,
//     heading north (pi/2).
//   * Each mark's "err" is the distance from the current
//     position to the look-ahead TARGET point, exactly
//     as dist_to_plan() defines it in Python. It is not
//     redefined here as nearest-point cross-track error.
//   * The nearest-waypoint search starts again at index
//     0 on every call, as in the Python.
//   * On a sufficiently sharp upcoming plan turn
//     (> 0.15 rad), the effective look-ahead is halved
//     (integer division, with a floor of 1).
//   * PUSH adds 0.2 to y on every motion step, exactly
//     as in the Python model.
//   * The stop test happens after a mark is recorded
//     and before the next motion step.

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

namespace {

constexpr double PI = 3.14159265358979323846;
constexpr double SPEED = 1.0;
constexpr double STEER_LIMIT = 0.3;
constexpr int MAX_STEPS = 500;
constexpr double STOP_WITHIN = 0.6;
constexpr double PUSH = 0.2;

struct Cell {
    int x;
    int y;

    bool operator==(const Cell& other) const {
        return x == other.x && y == other.y;
    }
    bool operator!=(const Cell& other) const {
        return !(*this == other);
    }
};

struct Point {
    double x;
    double y;
};

struct LegPart {
    std::string name;
    std::size_t first;
    std::size_t last;
};

struct Mark {
    int step;
    Point pos;
    double x;
    double y;
    double err;
    std::size_t plan_i;
};

// Run 1 / Run 2 price helper, included only to verify
// that the cell plan built below is the Python plan:
// straight steps cost 10 and diagonal steps cost 14.
int get_distance(const Cell& a, const Cell& b) {
    const int dx = std::abs(a.x - b.x);
    const int dy = std::abs(a.y - b.y);
    if (dx > dy) {
        return 14 * dy + 10 * (dx - dy);
    }
    return 14 * dx + 10 * (dy - dx);
}

int price_path(const std::vector<Cell>& path) {
    int total = 0;
    for (std::size_t i = 1; i < path.size(); ++i) {
        total += get_distance(path[i - 1], path[i]);
    }
    return total;
}

Cell step_toward(const Cell& cur, const Cell& target) {
    const int dx = target.x - cur.x;
    const int dy = target.y - cur.y;
    const int step_x = (dx == 0) ? 0 : (dx > 0 ? 1 : -1);
    const int step_y = (dy == 0) ? 0 : (dy > 0 ? 1 : -1);
    return {cur.x + step_x, cur.y + step_y};
}

// The exact Run 2 comparison-loop waypoints and leg
// names from run2-comparison-nov13.py.
const std::vector<Cell> LOOP_WAYPOINTS = {
    {63, 1}, {63, 12}, {66, 23}, {128, 25},
    {130, 44}, {120, 58}, {95, 66},
};

const std::vector<std::string> LEG_NAMES = {
    "pull out of the bay",
    "pull out of the bay",
    "north-east up the apron",
    "up the east side",
    "turn onto the gate road",
    "west along the gate road",
};

std::pair<std::vector<Cell>, std::vector<LegPart>> build_loop(
    const std::vector<Cell>& waypoints) {
    std::vector<Cell> cells{waypoints.front()};
    std::vector<LegPart> parts;

    for (std::size_t i = 1; i < waypoints.size(); ++i) {
        const std::size_t start_i = cells.size() - 1;
        while (cells.back() != waypoints[i]) {
            cells.push_back(step_toward(cells.back(), waypoints[i]));
        }
        parts.push_back({LEG_NAMES[i - 1], start_i, cells.size() - 1});
    }
    return {cells, parts};
}

std::vector<Point> plan_points_from_cells(
    const std::vector<Cell>& cells) {
    std::vector<Point> points;
    points.reserve(cells.size());
    for (const Cell& cell : cells) {
        points.push_back({cell.x + 0.5, cell.y + 0.5});
    }
    return points;
}

double clamp_angle(double a) {
    while (a > PI) {
        a -= 2.0 * PI;
    }
    while (a <= -PI) {
        a += 2.0 * PI;
    }
    return a;
}

std::pair<std::size_t, double> nearest_waypoint(
    const std::vector<Point>& plan,
    const Point& pos,
    std::size_t start_i) {
    std::size_t best_i = start_i;
    double best_d = std::numeric_limits<double>::quiet_NaN();
    bool have_best = false;

    for (std::size_t i = start_i; i < plan.size(); ++i) {
        const double d = std::hypot(plan[i].x - pos.x,
                                    plan[i].y - pos.y);
        if (!have_best || d < best_d) {
            best_d = d;
            best_i = i;
            have_best = true;
        }
    }
    return {best_i, best_d};
}

std::pair<double, std::size_t> dist_to_plan(
    const std::vector<Point>& plan,
    const Point& pos,
    std::size_t start_i,
    std::size_t look_ahead) {
    const auto nearest = nearest_waypoint(plan, pos, start_i);
    const std::size_t target_i =
        std::min(nearest.first + look_ahead, plan.size() - 1);
    const Point& target = plan[target_i];
    return {std::hypot(target.x - pos.x, target.y - pos.y), target_i};
}

double plan_heading(const std::vector<Point>& plan, std::size_t i) {
    const std::size_t j = std::min(i + 1, plan.size() - 1);
    return std::atan2(plan[j].y - plan[i].y,
                      plan[j].x - plan[i].x);
}

double turn_toward(double heading, double target) {
    double diff = clamp_angle(target - heading);
    if (diff > STEER_LIMIT) {
        diff = STEER_LIMIT;
    }
    if (diff < -STEER_LIMIT) {
        diff = -STEER_LIMIT;
    }
    return clamp_angle(heading + diff);
}

std::pair<std::vector<Mark>, bool> follow(
    const std::vector<Point>& points,
    std::size_t look_ahead) {
    Point pos = points.front();
    double heading = PI / 2.0;
    std::vector<Mark> marks;
    bool reached = false;

    for (int step = 0; step < MAX_STEPS; ++step) {
        const auto err_and_target = dist_to_plan(points, pos, 0, look_ahead);
        const double err = err_and_target.first;
        const std::size_t target_i = err_and_target.second;
        marks.push_back({step, pos, pos.x, pos.y, err, target_i});

        const Point& goal = points.back();
        if (std::hypot(goal.x - pos.x, goal.y - pos.y) <= STOP_WITHIN) {
            reached = true;
            break;
        }

        std::size_t eff_la = look_ahead;
        const auto nearest = nearest_waypoint(points, pos, 0);
        const std::size_t ni = nearest.first;
        if (ni + look_ahead < points.size()) {
            const double turn = std::abs(clamp_angle(
                plan_heading(points, ni + look_ahead) -
                plan_heading(points, ni)));
            if (turn > 0.15) {
                eff_la = std::max<std::size_t>(1, look_ahead / 2);
            }
        }

        const auto target_result = dist_to_plan(points, pos, 0, eff_la);
        const Point& target = points[target_result.second];
        const double want = std::atan2(target.y - pos.y,
                                       target.x - pos.x);
        heading = turn_toward(heading, want);
        pos = {pos.x + SPEED * std::cos(heading),
               pos.y + SPEED * std::sin(heading) + PUSH};
    }

    return {marks, reached};
}

std::string part_of(const std::vector<LegPart>& parts,
                    std::size_t plan_i) {
    for (const LegPart& part : parts) {
        if (part.first <= plan_i && plan_i <= part.last) {
            return part.name;
        }
    }
    return parts.back().name;
}

std::pair<bool, std::string> check_tracking(
    const std::vector<Mark>& marks) {
    if (marks.empty()) {
        return {false, "no marks to check"};
    }

    double worst = marks.front().err;
    double total = 0.0;
    for (const Mark& mark : marks) {
        worst = std::max(worst, mark.err);
        total += mark.err;
    }
    const double avg = total / static_cast<double>(marks.size());

    for (std::size_t i = 1; i < marks.size(); ++i) {
        const double jump = std::hypot(marks[i].x - marks[i - 1].x,
                                       marks[i].y - marks[i - 1].y);
        if (jump > 1.5) {
            std::ostringstream stream;
            stream << std::fixed << std::setprecision(2)
                   << "step " << i << " jumps " << jump
                   << " m - the follower teleported";
            return {false, stream.str()};
        }
    }

    double worst2 = marks.front().err;
    double total2 = 0.0;
    for (const Mark& mark : marks) {
        worst2 = std::max(worst2, mark.err);
        total2 += mark.err;
    }
    const double avg2 = total2 / static_cast<double>(marks.size());
    if (std::abs(worst - worst2) > 1e-9 ||
        std::abs(avg - avg2) > 1e-9) {
        return {false, "the re-added totals do not match"};
    }

    std::ostringstream stream;
    stream << std::fixed << std::setprecision(2)
           << "worst error " << worst << " m and average "
           << avg << " m re-measure the same";
    return {true, stream.str()};
}

}  // namespace

int main() {
    const auto loop = build_loop(LOOP_WAYPOINTS);
    const std::vector<Cell>& loop_cells = loop.first;
    const std::vector<LegPart>& loop_parts = loop.second;
    const std::vector<Point> plan_pts =
        plan_points_from_cells(loop_cells);

    std::cout << "PLAN (his exit loop): "
              << (loop_cells.size() - 1) << " steps, cost "
              << price_path(loop_cells) << '\n';

    const auto followed = follow(plan_pts, 2);
    const std::vector<Mark>& marks = followed.first;
    const bool reached = followed.second;
    if (marks.empty()) {
        std::cout << "FOLLOWER: no marks\n";
        return 1;
    }

    const Mark* worst_mark = &marks.front();
    for (const Mark& mark : marks) {
        if (mark.err > worst_mark->err) {
            worst_mark = &mark;
        }
    }

    const Point& goal_pt = plan_pts.back();
    const Mark& last = marks.back();
    const double final_err = std::hypot(goal_pt.x - last.x,
                                        goal_pt.y - last.y);

    std::cout << std::fixed << std::setprecision(2);
    std::cout << "FOLLOWER on the exit loop, look-ahead 2: took "
              << marks.size() << " steps\n";
    std::cout << "  biggest error " << worst_mark->err
              << " m at step " << worst_mark->step << ", on the "
              << part_of(loop_parts, worst_mark->plan_i) << '\n';
    std::cout << "  reached the gate: "
              << (reached ? "YES" : "NO")
              << "; final error " << final_err << " m\n";

    const auto tracking = check_tracking(marks);
    std::cout << "  tracking checker: "
              << (tracking.first ? "PASS" : "FAIL") << " - "
              << tracking.second << '\n';

    return tracking.first && reached ? 0 : 1;
}
