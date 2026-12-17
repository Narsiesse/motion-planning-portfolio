// Planner finds the turn - Yard A - C++ port
// Faithful port of the two Python builds:
//   planner-finds-the-turn/planner-finds-the-turn.py
//     (run with no argument, or: base)
//   planner-finds-the-turn-straight-trailer/
//     planner-finds-the-turn-straight-trailer.py
//     (run with: straight)
// The Python twins differ only in the planner's
// goal: the straight-trailer build adds a fifth
// state component, "run" (consecutive steps in
// the goal heading), and a goal test run >=
// goal_straight. Called without goal_straight,
// run stays 0 and the search is step-for-step
// the base build's - which is exactly how the
// straight-trailer file's own Stages 1 and 2
// call it. So one search function serves both
// files, as in the Python.
//
// The question both files ask: can the planner
// find the driver's turn from a goal that says
// the cell AND the facing AND the job - and, in
// the second file, the trailer straight too?
//
// Plain words (from the Python):
// - the goal cell = STOP (63, 35), on the gate
//   road, north of B7's column.
// - the facing = north. The truck reverses south
//   from STOP into B7, so it must ARRIVE facing
//   north. Facing is part of the goal.
// - the trailer straight = the last 10 m driven
//   straight north, so the trailer (lag 9.575 m)
//   arrives straight behind the tractor.
// - the job = STOP, then line-up (63, 18), then
//   B7 (63, 1) - two reverses the planner does
//   not plan (it has no reverse move), stated.
// - the preset = the driver's own manoeuvre, the
//   benchmark: 158 steps, 156.82 m, cost 1568
//   (pinned BEND_EAST = 0.0, as the Python pins
//   it; the baked E = 5 preset, 168/1668, is
//   computed alongside for the job comparison).
//
// What this does NOT do (stated limit, as in the
// Python): the planner plans the TRACTOR only,
// forward only; the trailer is a judge, not
// planned. The checker checks the MODEL, not the
// real yard. Simulation only.
// The matplotlib drawing at the end of the
// Python files is not ported: under the Agg
// backend it produces no output, so no printed
// number depends on it.
//
// Port notes (fidelity choices):
// - Python's heapq breaks f-ties by the push
//   counter pushed alongside; the priority
//   queue here compares (f, counter) the same
//   way, so the search expands states in the
//   same order and finds the same routes.
// - Python's round() is round-half-even; the
//   arc/straight point counts and the preset
//   cost use a half-even round here too.
// - Printed floats follow Python's formatting
//   (f-string :.1f / :.2f, repr inside tuples).

#include <algorithm>
#include <charconv>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <optional>
#include <queue>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

using std::pair;
using std::string;
using std::vector;

using Cell = pair<int, int>;   // (x, y) grid cell
using Pt = pair<double, double>;  // continuous point

const int YARD_WIDTH = 226;
const int YARD_HEIGHT = 83;
const Cell START{10, 35};   // T, the gate, enter lane
const Cell STOP{63, 35};    // the gate road, north of B7
const Cell LINEUP{63, 18};  // line-up point, 17 m north
const Cell B7{63, 1};       // the open bay, dock face
const int MIN_STRAIGHT = 10;  // radius rule: straights per arc
const double TRACTOR_LEN = 6.0;
const double TRACTOR_WID = 2.6;
const double OVERLAP = 1.5;      // trailer front onto the tractor
const double TRAILER_LEN = 16.15;
const double TRAILER_WID = 2.6;
const double ARTIC_LIMIT = 50.0;   // the working limit, his call
const double ARTIC_OLD = 45.0;     // the old limit, kept visible
const double ARC_R = 6.0;          // the preset's corner arcs
const double BOT_R = 10.0;         // the bottom arc radius, m
const double NORTH_R = 10.0;       // the north turn's radius, m
const double BEND_STRAIGHT = 5.0;  // the square's straight, m
const double BEND_EAST = 0.0;      // PINNED, as in the Python
const double CURB_W = 0.15;        // curb width, m - a choice
const int GOAL_STRAIGHT = 10;      // straight-trailer build only

const double PI = std::acos(-1.0);
// Python's math.radians / math.degrees multiply by
// these precomputed constants - matching that
// exactly keeps every angle bit-identical.
const double DEG_TO_RAD = PI / 180.0;
const double RAD_TO_DEG = 180.0 / PI;

// Python round() - round half to even.
long long py_round(double x) {
    double f = std::floor(x);
    double d = x - f;
    if (d < 0.5) return (long long)f;
    if (d > 0.5) return (long long)f + 1;
    long long fi = (long long)f;
    return (fi % 2 == 0) ? fi : fi + 1;
}

// Python round(x, 2) - via the correctly rounded
// 2-decimal text, like Python's decimal rounding
// of the exact binary value.
double py_round2(double x) {
    char buf[64];
    std::snprintf(buf, sizeof(buf), "%.2f", x);
    return std::strtod(buf, nullptr);
}

// Python f-string float formats.
string f_fmt(double v, const char* spec) {
    char buf[128];
    std::snprintf(buf, sizeof(buf), spec, v);
    return string(buf);
}
string f0(double v) { return f_fmt(v, "%.0f"); }
string f1(double v) { return f_fmt(v, "%.1f"); }
string f2(double v) { return f_fmt(v, "%.2f"); }

// Python repr() of a float: shortest text that
// reads back to the same double, with ".0" on
// whole values.
string py_float(double v) {
    if (std::isnan(v)) return "nan";
    if (std::isinf(v)) return v > 0 ? "inf" : "-inf";
    char buf[64];
    auto res = std::to_chars(buf, buf + sizeof(buf), v);
    string s(buf, res.ptr);
    if (s.find('.') == string::npos &&
        s.find('e') == string::npos &&
        s.find('E') == string::npos)
        s += ".0";
    return s;
}

// Python str() of an int that may be None.
string opt_int(const std::optional<long long>& v) {
    return v ? std::to_string(*v) : string("None");
}

// Python str() of a cell tuple.
string cell_str(const Cell& c) {
    return "(" + std::to_string(c.first) + ", " +
           std::to_string(c.second) + ")";
}

// Python str() of a list of cells.
string cell_list_str(const vector<Cell>& v) {
    string s = "[";
    for (size_t i = 0; i < v.size(); i++) {
        if (i) s += ", ";
        s += cell_str(v[i]);
    }
    return s + "]";
}

// ---- the map (sets become bool grids) ----

int cell_idx(int x, int y) { return y * YARD_WIDTH + x; }

using Grid = vector<char>;
Grid g_blocked, g_grass, g_hard;

Grid cells_to_grid(const vector<Cell>& cells) {
    Grid g(YARD_WIDTH * YARD_HEIGHT, 0);
    for (const Cell& c : cells)
        if (0 <= c.first && c.first < YARD_WIDTH &&
            0 <= c.second && c.second < YARD_HEIGHT)
            g[cell_idx(c.first, c.second)] = 1;
    return g;
}

vector<Cell> paved_cells() {
    vector<Cell> paved;
    auto add = [&](int x, int y) { paved.push_back({x, y}); };
    for (int x = 0; x < 226; x++)          // enter lane, 4 wide
        for (int y : {34, 35, 36, 37}) add(x, y);
    for (int x = 79; x < 226; x++)         // bend north shoulder
        for (int y = 38; y < 42; y++) add(x, y);
    for (int x = 60; x < 68; x++)          // parking lot north
        for (int y : {38, 39}) add(x, y);  // of the gate road
    for (int x = 1; x < 226; x++)          // swing block, open
        for (int y = 18; y < 34; y++) add(x, y);
    for (int x = 1; x < 226; x++)          // apron, 19 deep
        for (int y = 2; y < 21; y++) add(x, y);
    for (int x = 1; x < 33; x++)           // west block, open
        for (int y = 2; y < 42; y++) add(x, y);
    return paved;
}

vector<Cell> building_cells() {
    vector<Cell> building;
    for (int x = 32; x < 226; x++)
        for (int y : {0, 1})
            if (Cell(x, y) != B7) building.push_back({x, y});
    return building;
}

vector<Cell> trailer_cells() {
    vector<Cell> cells;
    for (int c : {55, 59, 67, 71})
        for (int x : {c - 1, c, c + 1})
            for (int y : {0, 1}) cells.push_back({x, y});
    return cells;
}

vector<Cell> pc_parked() {
    vector<Cell> cells;
    for (int x = 66; x < 88; x++)
        for (int y : {30, 31, 32}) cells.push_back({x, y});
    return cells;
}

vector<Cell> fence_cells() {
    vector<Cell> fence;
    for (int y = 0; y < 34; y++) fence.push_back({0, y});
    for (int y = 38; y < 83; y++) fence.push_back({0, y});
    for (int x = 0; x < 226; x++) fence.push_back({x, 82});
    return fence;
}

void init_map() {
    Grid paved = cells_to_grid(paved_cells());
    Grid building = cells_to_grid(building_cells());
    Grid trailers = cells_to_grid(trailer_cells());
    Grid pc = cells_to_grid(pc_parked());
    Grid fence = cells_to_grid(fence_cells());
    g_blocked.assign(YARD_WIDTH * YARD_HEIGHT, 0);
    for (int y = 0; y < YARD_HEIGHT; y++)
        for (int x = 0; x < YARD_WIDTH; x++) {
            int i = cell_idx(x, y);
            if (!paved[i]) g_blocked[i] = 1;
            if (building[i] || trailers[i] || pc[i] || fence[i])
                g_blocked[i] = 1;
        }
    g_blocked[cell_idx(B7.first, B7.second)] = 0;  // B7 kept open
    g_hard.assign(YARD_WIDTH * YARD_HEIGHT, 0);
    g_grass.assign(YARD_WIDTH * YARD_HEIGHT, 0);
    for (int i = 0; i < YARD_WIDTH * YARD_HEIGHT; i++) {
        g_hard[i] = (building[i] || trailers[i] || pc[i]) ? 1 : 0;
        g_grass[i] = (g_blocked[i] && !building[i] && !trailers[i] &&
                      !pc[i] && !fence[i]) ? 1 : 0;
    }
}

// Counts the price between two cells using as many
// diagonal steps as it can (14 each), then straight
// steps for what is left (10 each).
// From Lague's Episode 6.
int get_distance(Cell a, Cell b) {
    int dx = std::abs(a.first - b.first);
    int dy = std::abs(a.second - b.second);
    if (dx > dy) return 14 * dy + 10 * (dx - dy);
    return 14 * dx + 10 * (dy - dx);
}

// True if the point's cell is blocked or the point
// is outside the yard.
bool point_blocked(double x, double y) {
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH &&
          0 <= cy && cy < YARD_HEIGHT))
        return true;
    return g_blocked[cell_idx(cx, cy)] != 0;
}

// --- the planner ---
// Hybrid A*, heading states: 8 headings, straight
// 10, 45-degree arc 14, at least MIN_STRAIGHT
// straights between arcs (the radius rule). The
// state is (cell, heading, since, run) - run is
// the straight-trailer build's fifth component
// and stays 0 unless goal_straight is set.
// goal_h: -1 = bare goal cell (any heading);
// 2 = facing north. goal_straight: -1 = no
// straight rule; otherwise the run needed.

const pair<int, int> DIRS[8] = {{1, 0}, {1, 1}, {0, 1}, {-1, 1},
                                {-1, 0}, {-1, -1}, {0, -1}, {1, -1}};
const char* DIR_NAMES[8] = {"E", "NE", "N", "NW",
                            "W", "SW", "S", "SE"};

struct AStarResult {
    bool found = false;
    vector<Cell> cells;
    vector<int> heads;
    int cost = 0;
};

AStarResult hybrid_astar(const Grid& blocked, Cell start,
                         Cell goal, int start_h = 0,
                         int goal_h = -1,
                         int goal_straight = -1) {
    auto encode = [](int x, int y, int h, int since, int run) {
        return ((((x * YARD_HEIGHT + y) * 8 + h) * 11 + since) * 11 +
                run);
    };
    struct Entry {
        int f;
        long long counter;
        int state;
    };
    struct Cmp {
        bool operator()(const Entry& a, const Entry& b) const {
            if (a.f != b.f) return a.f > b.f;
            return a.counter > b.counter;
        }
    };
    std::priority_queue<Entry, vector<Entry>, Cmp> open_list;
    long long counter = 0;
    int start_state = encode(start.first, start.second, start_h,
                             MIN_STRAIGHT, 0);
    open_list.push({get_distance(start, goal), counter, start_state});
    std::unordered_map<int, int> came_from;
    std::unordered_map<int, int> g_score;
    came_from[start_state] = -1;
    g_score[start_state] = 0;
    std::unordered_set<int> closed;
    auto decode = [](int s, int& x, int& y, int& h, int& since,
                     int& run) {
        run = s % 11; s /= 11;
        since = s % 11; s /= 11;
        h = s % 8; s /= 8;
        y = s % YARD_HEIGHT; s /= YARD_HEIGHT;
        x = s;
    };
    while (!open_list.empty()) {
        Entry cur_entry = open_list.top();
        open_list.pop();
        int state = cur_entry.state;
        if (closed.count(state)) continue;
        closed.insert(state);
        int x, y, h, since, run;
        decode(state, x, y, h, since, run);
        if (x == goal.first && y == goal.second &&
            (goal_h < 0 || h == goal_h) &&
            (goal_straight < 0 || run >= goal_straight)) {
            AStarResult out;
            out.found = true;
            vector<Cell> cells;
            vector<int> heads;
            int cur = state;
            while (cur != -1) {
                int cx, cy, ch, cs, cr;
                decode(cur, cx, cy, ch, cs, cr);
                cells.push_back({cx, cy});
                heads.push_back(ch);
                cur = came_from[cur];
            }
            std::reverse(cells.begin(), cells.end());
            std::reverse(heads.begin(), heads.end());
            out.cells = cells;
            out.heads = heads;
            out.cost = g_score[state];
            return out;
        }
        const int step_hs[3] = {h, (h + 1) % 8, (h + 7) % 8};
        const int costs[3] = {10, 14, 14};
        for (int k = 0; k < 3; k++) {
            int step_h = step_hs[k];
            int cost = costs[k];
            bool is_arc = step_h != h;
            if (is_arc && since < MIN_STRAIGHT) continue;
            int since2 = is_arc ? 0
                                : std::min(since + 1, MIN_STRAIGHT);
            int run2;
            if (goal_straight < 0 || goal_h < 0)
                run2 = 0;
            else if (step_h == goal_h)
                run2 = is_arc ? 1
                              : std::min(run + 1, goal_straight);
            else
                run2 = 0;
            int nx = x + DIRS[step_h].first;
            int ny = y + DIRS[step_h].second;
            if (!(0 <= nx && nx < YARD_WIDTH)) continue;
            if (!(0 <= ny && ny < YARD_HEIGHT)) continue;
            if (blocked[cell_idx(nx, ny)]) continue;
            int nxt = encode(nx, ny, step_h, since2, run2);
            int new_g = g_score[state] + cost;
            auto it = g_score.find(nxt);
            if (it == g_score.end() || new_g < it->second) {
                g_score[nxt] = new_g;
                came_from[nxt] = state;
                counter += 1;
                int f = new_g + get_distance({nx, ny}, goal);
                open_list.push({f, counter, nxt});
            }
        }
    }
    return AStarResult{};
}

// --- the judges, tractor side ---

// Heading the route took INTO each cell, degrees.
vector<double> headings_of(const vector<Pt>& path) {
    vector<double> heads;
    for (size_t i = 1; i < path.size(); i++) {
        double dx = path[i].first - path[i - 1].first;
        double dy = path[i].second - path[i - 1].second;
        heads.push_back(std::atan2(dy, dx) * RAD_TO_DEG);
    }
    if (heads.empty()) return heads;
    vector<double> out;
    out.push_back(heads[0]);
    out.insert(out.end(), heads.begin(), heads.end());
    return out;
}

// Heading of each step as an index, 0 to 7.
vector<int> heading_indices(const vector<Cell>& path_cells) {
    vector<int> heads;
    for (size_t i = 0; i + 1 < path_cells.size(); i++) {
        int dx = path_cells[i + 1].first - path_cells[i].first;
        int dy = path_cells[i + 1].second - path_cells[i].second;
        int idx = 0;
        for (int k = 0; k < 8; k++)
            if (DIRS[k].first == dx && DIRS[k].second == dy) idx = k;
        heads.push_back(idx);
    }
    if (!heads.empty()) heads.push_back(heads.back());
    return heads;
}

// Four corners of a rectangle, pulled 0.05 toward
// the centre.
vector<Pt> rect_corners(double cx, double cy, double heading_deg,
                        double length = TRACTOR_LEN,
                        double width = TRACTOR_WID) {
    double a = heading_deg * DEG_TO_RAD;
    double ux = std::cos(a), uy = std::sin(a);
    double px = -uy, py = ux;
    double hl = length / 2.0, hw = width / 2.0;
    vector<Pt> corners;
    for (int s1 : {1, -1})
        for (int s2 : {1, -1}) {
            double ox = s1 * hl * ux + s2 * hw * px;
            double oy = s1 * hl * uy + s2 * hw * py;
            corners.push_back({cx + ox * 0.975, cy + oy * 0.975});
        }
    return corners;
}

// Distance from a point to an axis-aligned
// rectangle - 0 if inside.
double rect_dist(double px, double py, double s_x, double s_y,
                 double e_x, double e_y) {
    double dx = std::max({s_x - px, 0.0, px - e_x});
    double dy = std::max({s_y - py, 0.0, py - e_y});
    return std::hypot(dx, dy);
}

// Signed distance to the nearest grass edge,
// measured over the cells around the point.
double edge_distance(double x, double y) {
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH &&
          0 <= cy && cy < YARD_HEIGHT))
        return 99.0;
    bool on_grass = g_grass[cell_idx(cx, cy)] != 0;
    for (int span : {1, 2, 3}) {
        std::optional<double> best;
        for (int gy = cy - span; gy <= cy + span; gy++)
            for (int gx = cx - span; gx <= cx + span; gx++) {
                if (!(0 <= gx && gx < YARD_WIDTH &&
                      0 <= gy && gy < YARD_HEIGHT))
                    continue;
                if ((g_grass[cell_idx(gx, gy)] != 0) == on_grass)
                    continue;
                double d = rect_dist(x, y, gx, gy, gx + 1, gy + 1);
                if (!best || d < *best) best = d;
            }
        if (best) return on_grass ? *best : -*best;
    }
    return on_grass ? 99.0 : -99.0;
}

// A corner failure, Python tuple shapes:
// (step, (x, y), 'grass') / (step, (x, y), (cx, cy)).
struct CornerFail {
    bool has = false;
    int step = 0;
    double cx = 0, cy = 0;
    bool has_cell = false;
    int cellx = 0, celly = 0;
    string tag;  // used when has_cell is false
};
string corner_fail_str(const CornerFail& ff) {
    string third = ff.has_cell
        ? "(" + std::to_string(ff.cellx) + ", " +
              std::to_string(ff.celly) + ")"
        : "'" + ff.tag + "'";
    return "(" + std::to_string(ff.step) + ", (" +
           py_float(ff.cx) + ", " + py_float(ff.cy) + "), " +
           third + ")";
}

// A curb contact: (step, (x, y), rounded distance).
struct CurbInfo {
    bool has = false;
    int step = 0;
    double cx = 0, cy = 0;
    double dist = 0;
};
string curb_str(const CurbInfo& ci) {
    return "(" + std::to_string(ci.step) + ", (" +
           py_float(ci.cx) + ", " + py_float(ci.cy) + "), " +
           py_float(ci.dist) + ")";
}

struct FootResult {
    bool ok = false;
    std::optional<long long> first;
    CornerFail first_fail;
    int grass = 0;
    std::optional<long long> worst_step;
    int worst_count = 0;
    int curb = 0;
    CurbInfo first_curb;
};

// STRICT footprint: every 6 x 2.6 corner on
// pavement; no grass, no hard obstacle, no curb
// riding (0.15 m).
FootResult footprint_check(const vector<Pt>& points,
                           const vector<double>& headings,
                           double length = TRACTOR_LEN,
                           double width = TRACTOR_WID) {
    FootResult r;
    size_t n = std::min(points.size(), headings.size());
    for (size_t i = 0; i < n; i++) {
        vector<Pt> corners = rect_corners(points[i].first,
                                          points[i].second,
                                          headings[i], length, width);
        if (!r.first) r.first = (long long)i;
        int step_grass = 0;
        for (const Pt& c : corners) {
            int cx = (int)std::floor(c.first);
            int cy = (int)std::floor(c.second);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!r.first_fail.has)
                    r.first_fail = {true, (int)i, c.first, c.second,
                                    false, 0, 0, "outside the yard"};
                continue;
            }
            if (g_hard[cell_idx(cx, cy)]) {
                if (!r.first_fail.has)
                    r.first_fail = {true, (int)i, c.first, c.second,
                                    true, cx, cy, ""};
                continue;
            }
            if (point_blocked(c.first, c.second)) {
                step_grass += 1;
                if (!r.first_fail.has)
                    r.first_fail = {true, (int)i, c.first, c.second,
                                    false, 0, 0, "grass"};
            } else {
                double d = edge_distance(c.first, c.second);
                if (d >= -CURB_W - 1e-9) {
                    r.curb += 1;
                    if (!r.first_curb.has)
                        r.first_curb = {true, (int)i, c.first,
                                        c.second, py_round2(-d)};
                }
            }
        }
        r.grass += step_grass;
        if (step_grass > r.worst_count) {
            r.worst_count = step_grass;
            r.worst_step = (long long)i;
        }
    }
    r.ok = !r.first_fail.has && r.curb == 0;
    return r;
}

struct StepFail {
    bool has = false;
    int step = 0;
    double amount = 0;
};
string step_fail_str(const StepFail& sf) {
    return "(" + std::to_string(sf.step) + ", " +
           py_float(sf.amount) + ")";
}

// No heading change over 45 degrees in one step.
pair<bool, StepFail> turn_check(const vector<double>& headings) {
    for (size_t i = 1; i < headings.size(); i++) {
        double jump = headings[i] - headings[i - 1];
        while (jump > 180) jump -= 360;
        while (jump <= -180) jump += 360;
        if (std::abs(jump) > 45.0 + 1e-9)
            return {false, {true, (int)i, jump}};
    }
    return {true, {}};
}

// No 90 degrees of heading change inside 5 steps.
pair<bool, StepFail> fold_check(const vector<double>& headings,
                                double limit = 90.0, int window = 5) {
    vector<double> changes;
    for (size_t i = 1; i < headings.size(); i++) {
        double d = headings[i] - headings[i - 1];
        while (d > 180) d -= 360;
        while (d <= -180) d += 360;
        changes.push_back(std::abs(d));
    }
    long long top = std::max(
        0LL, (long long)changes.size() - window + 1);
    for (long long w = 0; w < top; w++) {
        double total = 0;
        for (int k = 0; k < window; k++) total += changes[w + k];
        if (total >= limit - 1e-9)
            return {false, {true, (int)(w + 1), total}};
    }
    return {true, {}};
}

// Steps driven against the lane flow.
int flow_check(const vector<Pt>& points) {
    int count = 0;
    for (size_t i = 1; i < points.size(); i++) {
        double px = points[i - 1].first, py = points[i - 1].second;
        double x = points[i].first, y = points[i].second;
        if ((int)std::floor(py) == 35 &&
            (int)std::floor(y) == 35 && x < px - 0.01)
            count += 1;
        if ((int)std::floor(px) == 97 &&
            (int)std::floor(x) == 97 && y > py + 0.01)
            count += 1;
    }
    return count;
}

// How far each point sits from the nearest preset
// point: (biggest, average).
pair<double, double> deviation_from_preset(
        const vector<Pt>& points, const vector<Pt>& preset_pts) {
    double worst = 0.0, total = 0.0;
    for (const Pt& pt : points) {
        double d = 1e300;
        for (const Pt& c : preset_pts)
            d = std::min(d, std::hypot(pt.first - c.first,
                                       pt.second - c.second));
        worst = std::max(worst, d);
        total += d;
    }
    return {worst, total / std::max<size_t>(1, points.size())};
}

// --- the preset (the benchmark) ---

vector<Pt> arc_points(double cx, double cy, double r, double a0,
                      double a1, double step = 1.0) {
    double turn = a1 - a0;
    double length = std::abs(turn) * PI / 180.0 * r;
    long long n = std::max(1LL, py_round(length / step));
    vector<Pt> pts;
    for (long long k = 1; k <= n; k++) {
        double a = (a0 + turn * (double)k / (double)n) * DEG_TO_RAD;
        pts.push_back({cx + r * std::cos(a), cy + r * std::sin(a)});
    }
    return pts;
}

vector<Pt> straight_pts(double x0, double y0, double x1, double y1,
                        double step = 1.0) {
    double dx = x1 - x0, dy = y1 - y0;
    double length = std::hypot(dx, dy);
    long long n = std::max(1LL, py_round(length / step));
    vector<Pt> pts;
    for (long long k = 1; k <= n; k++)
        pts.push_back({x0 + dx * (double)k / (double)n,
                       y0 + dy * (double)k / (double)n});
    return pts;
}

// The driver's preset as a smooth route: east,
// the bend as a square with rounded corners,
// south, the bottom arc west, west, the corner
// north, north up STOP's column to STOP.
vector<Pt> preset_points(double bend_straight = BEND_STRAIGHT,
                         double bend_east = BEND_EAST,
                         double bottom_r = BOT_R,
                         double north_r = NORTH_R) {
    double c45 = std::cos(45.0 * DEG_TO_RAD);
    double a1x = 91.5 + bend_east + ARC_R * c45;
    double a1y = 29.5 + ARC_R * c45;
    double d = bend_straight * c45;
    double sx = a1x + d;
    double sy = a1y - d;
    double cx2 = sx - ARC_R * c45;
    double cy2 = sy - ARC_R * c45;
    double exit_x = cx2 + ARC_R;
    double exit_y = cy2;
    vector<Pt> pts = {{START.first + 0.5, START.second + 0.5}};
    auto add = [&](const vector<Pt>& more) {
        pts.insert(pts.end(), more.begin(), more.end());
    };
    add(straight_pts(10.5, 35.5, 91.5 + bend_east, 35.5));
    add(arc_points(91.5 + bend_east, 29.5, ARC_R, 90.0, 45.0));
    add(straight_pts(a1x, a1y, sx, sy));
    add(arc_points(cx2, cy2, ARC_R, 45.0, 0.0));
    add(straight_pts(exit_x, exit_y, exit_x, 14.5 + bottom_r));
    add(arc_points(exit_x - bottom_r, 14.5 + bottom_r, bottom_r,
                   0.0, -90.0));
    add(straight_pts(exit_x - bottom_r, 14.5, 63.5 + north_r, 14.5));
    add(arc_points(63.5 + north_r, 14.5 + north_r, north_r,
                   270.0, 180.0));
    add(straight_pts(63.5, 14.5 + north_r, 63.5, 35.5));
    return pts;
}

double preset_length(const vector<Pt>& path_pts) {
    double total = 0.0;
    for (size_t i = 1; i < path_pts.size(); i++)
        total += std::hypot(path_pts[i].first - path_pts[i - 1].first,
                            path_pts[i].second - path_pts[i - 1].second);
    return total;
}

// The line-up: straight south from STOP to the
// line-up point, as continuous points.
vector<Pt> lineup_points() {
    vector<Pt> pts = {{STOP.first + 0.5, STOP.second + 0.5}};
    vector<Pt> rest = straight_pts(63.5, 35.5, 63.5, 18.5);
    pts.insert(pts.end(), rest.begin(), rest.end());
    return pts;
}

// Preset globals, filled by init_preset_globals().
vector<Pt> PRESET_PTS;
double PRESET_LEN = 0.0;
long long PRESET_COST = 0;
vector<Cell> LINEUP_CELLS, BACKUP_CELLS;

// --- the trailer model (a judge, not a planner) ---

vector<double> arc_lengths(const vector<Pt>& points) {
    vector<double> out = {0.0};
    for (size_t i = 1; i < points.size(); i++)
        out.push_back(out.back() +
                      std::hypot(points[i].first - points[i - 1].first,
                                 points[i].second - points[i - 1].second));
    return out;
}

pair<Pt, double> point_at_arc(const vector<Pt>& points,
                              const vector<double>& arcs, double s) {
    if (s <= 0) return {points[0], headings_of(points)[0]};
    for (size_t i = 1; i < points.size(); i++) {
        if (arcs[i] >= s) {
            double seg_len = arcs[i] - arcs[i - 1];
            double t = seg_len == 0 ? 0.0 : (s - arcs[i - 1]) / seg_len;
            double x = points[i - 1].first +
                       (points[i].first - points[i - 1].first) * t;
            double y = points[i - 1].second +
                       (points[i].second - points[i - 1].second) * t;
            double h = std::atan2(points[i].second - points[i - 1].second,
                                  points[i].first - points[i - 1].first) *
                       RAD_TO_DEG;
            return {{x, y}, h};
        }
    }
    vector<double> heads = headings_of(points);
    return {points.back(), heads.back()};
}

// The trailer centre rides the route a lag behind
// the tractor's centre; its heading points from
// its centre toward the hitch.
pair<vector<std::optional<Pt>>, vector<std::optional<double>>>
trailer_follow(const vector<Pt>& points,
               const vector<double>& headings,
               double trailer_len = TRAILER_LEN) {
    vector<double> arcs = arc_lengths(points);
    double lag = OVERLAP + trailer_len / 2.0;
    vector<std::optional<Pt>> out_pts;
    vector<std::optional<double>> out_heads;
    for (size_t i = 0; i < points.size(); i++) {
        if (arcs[i] < lag - 1e-9) {
            out_pts.push_back(std::nullopt);
            out_heads.push_back(std::nullopt);
            continue;
        }
        auto tc = point_at_arc(points, arcs, arcs[i] - lag);
        Pt t_centre = tc.first;
        double a = headings[i] * DEG_TO_RAD;
        Pt hitch = {points[i].first - OVERLAP * std::cos(a),
                    points[i].second - OVERLAP * std::sin(a)};
        double dx = hitch.first - t_centre.first;
        double dy = hitch.second - t_centre.second;
        out_pts.push_back(t_centre);
        out_heads.push_back(std::atan2(dy, dx) * RAD_TO_DEG);
    }
    return {out_pts, out_heads};
}

// The angle between tractor and trailer headings,
// folded into 0 to 180.
double articulation(double tractor_head, double trailer_head) {
    double d = std::fmod(std::abs(tractor_head - trailer_head), 360.0);
    if (d > 180.0) d = 360.0 - d;
    return d;
}

// A trailer failure: ('trailer grass', (step,
// (x, y), (cx, cy))) in Python tuple form.
struct ComboFail {
    bool has = false;
    string kind;
    int step = 0;
    double cx = 0, cy = 0;
    bool has_cell = false;
    int cellx = 0, celly = 0;
};
string combo_fail_str(const ComboFail& ff) {
    string inner = "(" + std::to_string(ff.step) + ", (" +
                   py_float(ff.cx) + ", " + py_float(ff.cy) + ")";
    if (ff.has_cell)
        inner += ", (" + std::to_string(ff.cellx) + ", " +
                 std::to_string(ff.celly) + ")";
    inner += ")";
    return "('" + ff.kind + "', " + inner + ")";
}

struct ComboResult {
    bool ok = false;
    std::optional<long long> first;
    double worst = 0.0;
    std::optional<long long> worst_step;
    std::optional<long long> fo45;
    double fa45 = 0.0;
    std::optional<long long> fo50;
    double fa50 = 0.0;
    ComboFail first_fail;
    int grass = 0;
    int curb = 0;
    CurbInfo first_curb;
};

// Follows the trailer along the route: measures
// articulation at every step, checks every
// trailer corner sits on pavement. ok is: no
// fail AND no curb AND under the working 50.
ComboResult combo_check(const vector<Pt>& points,
                        const vector<double>& headings,
                        double trailer_len = TRAILER_LEN) {
    auto followed = trailer_follow(points, headings, trailer_len);
    const vector<std::optional<Pt>>& t_pts = followed.first;
    const vector<std::optional<double>>& t_heads = followed.second;
    ComboResult r;
    for (size_t i = 0; i < t_pts.size(); i++) {
        if (!t_pts[i]) continue;
        Pt tp = *t_pts[i];
        double th = *t_heads[i];
        if (!r.first) r.first = (long long)i;
        double ang = articulation(headings[i], th);
        if (ang > r.worst) {
            r.worst = ang;
            r.worst_step = (long long)i;
        }
        if (ang > ARTIC_OLD + 1e-9 && !r.fo45) {
            r.fo45 = (long long)i;
            r.fa45 = ang;
        }
        if (ang > ARTIC_LIMIT + 1e-9 && !r.fo50) {
            r.fo50 = (long long)i;
            r.fa50 = ang;
        }
        vector<Pt> corners = rect_corners(tp.first, tp.second, th,
                                          trailer_len, TRAILER_WID);
        for (const Pt& c : corners) {
            int cx = (int)std::floor(c.first);
            int cy = (int)std::floor(c.second);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!r.first_fail.has)
                    r.first_fail = {true, "trailer outside yard",
                                    (int)i, c.first, c.second,
                                    false, 0, 0};
                continue;
            }
            if (g_hard[cell_idx(cx, cy)]) {
                if (!r.first_fail.has)
                    r.first_fail = {true, "trailer hard contact",
                                    (int)i, c.first, c.second,
                                    true, cx, cy};
                continue;
            }
            if (point_blocked(c.first, c.second)) {
                r.grass += 1;
                if (!r.first_fail.has)
                    r.first_fail = {true, "trailer grass", (int)i,
                                    c.first, c.second, true, cx, cy};
            } else {
                double d = edge_distance(c.first, c.second);
                if (d >= -CURB_W - 1e-9) {
                    r.curb += 1;
                    if (!r.first_curb.has)
                        r.first_curb = {true, (int)i, c.first,
                                        c.second, py_round2(-d)};
                }
            }
        }
    }
    r.ok = !r.first_fail.has && !r.fo50 && r.curb == 0;
    return r;
}

struct Measure {
    double length = 0.0;
    long long cost = 0;
    ComboResult combo;
    FootResult foot;
};

// Re-measures a turn: length, cost, worst
// articulation, trailer grass and curb, tractor
// grass and curb.
Measure measure_turn(const vector<Pt>& points,
                     const vector<double>& headings) {
    Measure m;
    m.length = preset_length(points);
    m.cost = py_round(10 * m.length);
    m.combo = combo_check(points, headings);
    m.foot = footprint_check(points, headings);
    return m;
}

// --- the checker (it does not trust any planner) ---

bool segment_free(const Pt& a, const Pt& b) {
    double dx = b.first - a.first;
    double dy = b.second - a.second;
    double dist = std::hypot(dx, dy);
    int steps = std::max(1, (int)(dist / 0.1) + 1);
    for (int i = 0; i <= steps; i++) {
        double t = (double)i / steps;
        if (point_blocked(a.first + dx * t, a.second + dy * t))
            return false;
    }
    return true;
}

pair<bool, string> check_continuous(const vector<Pt>& path,
                                    double reported_len) {
    if (path.empty()) return {false, "no route to check"};
    if (std::hypot(path[0].first - (START.first + 0.5),
                   path[0].second - (START.second + 0.5)) > 0.01)
        return {false, "does not start at the gate"};
    if (std::hypot(path.back().first - (STOP.first + 0.5),
                   path.back().second - (STOP.second + 0.5)) > 0.01)
        return {false, "does not end at STOP"};
    for (size_t i = 1; i < path.size(); i++)
        if (!segment_free(path[i - 1], path[i]))
            return {false, "segment " + std::to_string(i) +
                           " is blocked"};
    double length = 0.0;
    for (size_t i = 1; i < path.size(); i++)
        length += std::hypot(path[i].first - path[i - 1].first,
                             path[i].second - path[i - 1].second);
    if (std::abs(length - reported_len) > 0.01)
        return {false, "length " + f2(reported_len) +
                        ", measured " + f2(length)};
    return {true, "OK"};
}

pair<bool, string> check_turn(const vector<Pt>& points,
                              const vector<double>& headings,
                              double reported_len,
                              long long reported_cost) {
    auto cont = check_continuous(points, reported_len);
    if (!cont.first) return {false, "continuous: " + cont.second};
    auto tc = turn_check(headings);
    if (!tc.first) return {false, "turn: " + step_fail_str(tc.second)};
    auto fc = fold_check(headings);
    if (!fc.first) return {false, "fold: " + step_fail_str(fc.second)};
    Measure m = measure_turn(points, headings);
    if (m.cost != reported_cost)
        return {false, "cost " + std::to_string(reported_cost) +
                       ", measured " + std::to_string(m.cost)};
    if (m.combo.fo50)
        return {false, "over the working 50 at step " +
                        std::to_string(*m.combo.fo50) + " (" +
                        f1(m.combo.fa50) + " deg)"};
    if (m.combo.first_fail.has)
        return {false, "trailer: " + combo_fail_str(m.combo.first_fail)};
    if (m.combo.curb > 0 || m.foot.curb > 0)
        return {false, "curb: " + curb_str(m.combo.first_curb)};
    if (m.foot.grass > 0) return {false, "tractor grass"};
    string report = "OK - " + std::to_string(points.size() - 1) +
        " steps, length " + f2(m.length) + " m, cost " +
        std::to_string(m.cost) + ", worst articulation " +
        f1(m.combo.worst) + " deg at step " +
        opt_int(m.combo.worst_step) + ", grass " +
        std::to_string(m.combo.grass) + ", curb " +
        std::to_string(m.combo.curb);
    return {true, report};
}

pair<bool, string> check_articulation(const vector<Pt>& points,
                                      const vector<double>& headings,
                                      double claimed) {
    Measure m = measure_turn(points, headings);
    if (std::abs(m.combo.worst - claimed) > 0.05)
        return {false, "claimed peak " + f1(claimed) +
                        " deg, measured " + f1(m.combo.worst) +
                        " deg at step " + opt_int(m.combo.worst_step)};
    return {true, "OK - peak " + f1(m.combo.worst) + " deg at step " +
                  opt_int(m.combo.worst_step)};
}

pair<bool, string> check_route(const Grid& blocked,
                               const vector<Cell>& path, Cell start,
                               Cell goal, long long reported) {
    if (path.empty()) return {false, "no route to check"};
    if (path[0] != start)
        return {false, "starts at " + cell_str(path[0]) +
                        ", not " + cell_str(start)};
    if (path.back() != goal)
        return {false, "ends at " + cell_str(path.back()) +
                        ", not " + cell_str(goal)};
    long long total = 0;
    for (size_t i = 1; i < path.size(); i++) {
        int px = path[i - 1].first, py = path[i - 1].second;
        int x = path[i].first, y = path[i].second;
        if (!(0 <= x && x < YARD_WIDTH && 0 <= y && y < YARD_HEIGHT))
            return {false, "step " + std::to_string(i) + " " +
                            cell_str(path[i]) + " is outside"};
        if (blocked[cell_idx(x, y)])
            return {false, "step " + std::to_string(i) + " " +
                            cell_str(path[i]) + " is blocked"};
        int dx = x - px, dy = y - py;
        if (std::abs(dx) > 1 || std::abs(dy) > 1)
            return {false, "step " + std::to_string(i) +
                            " jumps from " + cell_str(path[i - 1]) +
                            " to " + cell_str(path[i]) +
                            " - not one cell"};
        total += get_distance(path[i - 1], path[i]);
    }
    if (total != reported)
        return {false, "total " + std::to_string(reported) +
                        ", measured " + std::to_string(total)};
    return {true, "OK"};
}

int price_path(const vector<Cell>& path) {
    int total = 0;
    for (size_t i = 1; i < path.size(); i++)
        total += get_distance(path[i - 1], path[i]);
    return total;
}

pair<bool, string> check_hybrid(const vector<Cell>& cells,
                                const vector<int>& headings,
                                long long reported,
                                int min_straight = MIN_STRAIGHT) {
    if (cells.empty()) return {false, "no route to check"};
    if (cells[0] != START)
        return {false, "starts at " + cell_str(cells[0]) +
                        ", not " + cell_str(START)};
    if (cells.back() != STOP)
        return {false, "ends at " + cell_str(cells.back()) +
                        ", not " + cell_str(STOP)};
    long long total = 0;
    int since = min_straight;
    for (size_t i = 1; i < cells.size(); i++) {
        int px = cells[i - 1].first, py = cells[i - 1].second;
        int x = cells[i].first, y = cells[i].second;
        if (g_blocked[cell_idx(x, y)])
            return {false, "step " + std::to_string(i) + " " +
                            cell_str(cells[i]) + " is blocked"};
        int dx = x - px, dy = y - py;
        if (std::abs(dx) > 1 || std::abs(dy) > 1)
            return {false, "step " + std::to_string(i) +
                            " jumps from " + cell_str(cells[i - 1]) +
                            " to " + cell_str(cells[i]) +
                            " - not one cell"};
        int turn = headings[i] - headings[i - 1];
        while (turn > 4) turn -= 8;
        while (turn <= -4) turn += 8;
        if (std::abs(turn) > 1)
            return {false, "step " + std::to_string(i) + " turns " +
                            std::to_string(turn * 45) +
                            " degrees - not an arc"};
        if (turn != 0 && since < min_straight)
            return {false, "step " + std::to_string(i) +
                            " arcs after only " +
                            std::to_string(since) +
                            " straights - radius rule needs " +
                            std::to_string(min_straight)};
        since = turn != 0 ? 0 : std::min(since + 1, min_straight);
        total += turn == 0 ? 10 : 14;
    }
    if (total != reported)
        return {false, "total " + std::to_string(reported) +
                        ", measured " + std::to_string(total)};
    return {true, "OK"};
}

pair<bool, string> check_hybrid_facing(const vector<Cell>& cells,
                                       const vector<int>& headings,
                                       long long reported,
                                       int goal_h = 2,
                                       int min_straight = MIN_STRAIGHT) {
    if (cells.empty()) return {false, "no route to check"};
    if (headings.back() != goal_h)
        return {false, string("ends facing ") +
                        DIR_NAMES[headings.back()] + ", not " +
                        DIR_NAMES[goal_h]};
    return check_hybrid(cells, headings, reported, min_straight);
}

// Straight-trailer build only: the facing check,
// then the last goal_straight headings must all
// be the goal heading.
pair<bool, string> check_hybrid_straight(
        const vector<Cell>& cells, const vector<int>& headings,
        long long reported, int goal_h = 2,
        int goal_straight = 10, int min_straight = MIN_STRAIGHT) {
    auto fr = check_hybrid_facing(cells, headings, reported, goal_h,
                                  min_straight);
    if (!fr.first) return fr;
    if ((long long)headings.size() < goal_straight)
        return {false, "route shorter than the run"};
    for (size_t i = headings.size() - goal_straight;
         i < headings.size(); i++)
        if (headings[i] != goal_h)
            return {false, string("last straight run is not all ") +
                           DIR_NAMES[goal_h]};
    return {true, "OK"};
}

pair<bool, string> check_job_total(long long facing_cost,
                                   long long reported) {
    int lu = price_path(LINEUP_CELLS);
    int bu = price_path(BACKUP_CELLS);
    long long expect = facing_cost + lu + bu;
    if (reported != expect)
        return {false, "job total " + std::to_string(reported) +
                        ", measured " + std::to_string(expect)};
    return {true, "OK"};
}

// Compresses runs of the same heading.
vector<pair<string, int>> heading_runs(const vector<int>& heads) {
    vector<pair<string, int>> runs;
    for (size_t i = 1; i < heads.size(); i++) {
        string name = DIR_NAMES[heads[i]];
        if (!runs.empty() && runs.back().first == name)
            runs.back().second += 1;
        else
            runs.push_back({name, 1});
    }
    return runs;
}

string heading_runs_str(const vector<pair<string, int>>& runs) {
    string s = "[";
    for (size_t i = 0; i < runs.size(); i++) {
        if (i) s += ", ";
        s += "('" + runs[i].first + "', " +
             std::to_string(runs[i].second) + ")";
    }
    return s + "]";
}

// Runs every judge on a route and prints the
// verdict.
void judge(const string& name, const vector<Pt>& points,
           const vector<double>& headings, bool is_grid,
           long long cost = 0, double length = 0.0) {
    auto tc = turn_check(headings);
    auto fc = fold_check(headings);
    FootResult foot = footprint_check(points, headings);
    int against = flow_check(points);
    auto dev = deviation_from_preset(points, PRESET_PTS);
    ComboResult combo = combo_check(points, headings);
    std::cout << "--- " << name << " ---\n";
    if (is_grid)
        std::cout << "  Steps: " << (points.size() - 1)
                  << ", cost: " << cost << "\n";
    else
        std::cout << "  Segments: " << (points.size() - 1)
                  << ", length: " << f2(length) << " (preset "
                  << f2(PRESET_LEN) << ")\n";
    std::cout << "  Turns: " << (tc.first ? "PASS" : "FAIL")
              << (tc.first ? "" : " - " + step_fail_str(tc.second))
              << "\n";
    std::cout << "  Fold (90 deg in 5 steps): "
              << (fc.first ? "PASS" : "FAIL")
              << (fc.first ? "" : " - " + step_fail_str(fc.second))
              << "\n";
    string foot_txt = foot.ok ? "none"
        : (foot.first_fail.has ? corner_fail_str(foot.first_fail)
                               : "curb " + curb_str(foot.first_curb));
    string curb_txt = foot.first_curb.has
        ? curb_str(foot.first_curb) : "none";
    std::cout << "  Footprint 6x2.6 strict: "
              << (foot.ok ? "PASS" : "FAIL")
              << " - first off-pavement corner " << foot_txt
              << " (first checked step " << opt_int(foot.first)
              << ")\n";
    std::cout << "  Grass overhang: " << foot.grass
              << " corners total, worst " << foot.worst_count
              << " at step " << opt_int(foot.worst_step) << "\n";
    std::cout << "  Curb (0.15 m): " << foot.curb
              << " contacts, first " << curb_txt << "\n";
    std::cout << "  Against the flow: " << against << " steps\n";
    std::cout << "  Off the preset: worst " << f2(dev.first)
              << " m, avg " << f2(dev.second) << " m\n";
    string over45 = combo.fo45
        ? "first over 45 at step " + std::to_string(*combo.fo45) +
              " (" + f1(combo.fa45) + " deg)"
        : "none over the old 45";
    string over50 = combo.fo50
        ? "first over 50 at step " + std::to_string(*combo.fo50) +
              " (" + f1(combo.fa50) + " deg)"
        : "none over the working 50";
    std::cout << "  Combo 16.15 m trailer: "
              << (combo.ok ? "PASS" : "FAIL") << " - worst "
              << "articulation " << f1(combo.worst) << " deg at step "
              << opt_int(combo.worst_step) << ", " << over45 << ", "
              << over50 << "\n";
    std::cout << "    first checked step " << opt_int(combo.first)
              << ", trailer fail: "
              << (combo.first_fail.has
                      ? combo_fail_str(combo.first_fail)
                      : string("None"))
              << ", grass corners: " << combo.grass
              << ", curb: " << combo.curb << "\n";
}

// --- shared setup and the preset block ---

long long BAKED_STEPS = 0, BAKED_COST = 0;
double BAKED_LEN = 0.0, BAKED_WORST = 0.0;
int LU_COST = 0, BU_COST = 0;

void prologue(bool straight_variant) {
    using std::cout;
    cout << "GetDistance check: 3 across, 1 up = "
         << get_distance({0, 0}, {3, 1}) << " (expect 34)\n";
    cout << "GetDistance check: 2 across, 2 up = "
         << get_distance({0, 0}, {2, 2}) << " (expect 28)\n";
    cout << "Setup done. Yard A, 226 x 83 m, 1-m cells,\n"
            "the whole yard. Start T (gate) (10, 35),\n"
            "STOP (63, 35), line-up (63, 18), B7 (63, 1).\n"
            "Grass is no-drive here - pavement only, by\n"
            "design. Benchmark: the driver's preset, 158\n"
            "steps, about 156.82 m - east, south, west,\n"
            "north, ending at STOP heading NORTH.\n";
    cout << "Planner ready: Hybrid A*, heading states,\n"
            "straight 10, 45-degree arc 14, radius rule:\n"
            "at least 10 straights between arcs (about\n"
            "10 m). Goal takes a heading now: None = bare\n";
    if (!straight_variant) {
        cout << "goal cell, 2 = facing north at STOP.\n";
    } else {
        cout << "goal cell, 2 = facing north at STOP. The\n"
                "straight goal adds: the last 10 m straight\n"
                "north, so the trailer arrives straight.\n";
    }
    cout << "Checker ready: it does not trust any planner.\n";
    PRESET_PTS = preset_points();
    PRESET_LEN = preset_length(PRESET_PTS);
    PRESET_COST = py_round(10 * PRESET_LEN);
    cout << "Preset path length (continuous): " << f2(PRESET_LEN)
         << "\n";
    cout << "Preset steps: " << (PRESET_PTS.size() - 1)
         << ", cost (10 per metre): " << PRESET_COST << "\n";
    vector<Pt> baked = preset_points(BEND_STRAIGHT, 5.0, BOT_R,
                                     NORTH_R);
    BAKED_LEN = preset_length(baked);
    BAKED_COST = py_round(10 * BAKED_LEN);
    BAKED_STEPS = (long long)baked.size() - 1;
    BAKED_WORST = combo_check(baked, headings_of(baked)).worst;
    cout << "Baked preset (E = 5): " << BAKED_STEPS << " steps, "
         << f2(BAKED_LEN) << " m, cost " << BAKED_COST
         << ", worst articulation " << f1(BAKED_WORST) << " deg\n";
    for (int y = 35; y >= 18; y--) LINEUP_CELLS.push_back({63, y});
    for (int y = 18; y >= 1; y--) BACKUP_CELLS.push_back({63, y});
    LU_COST = price_path(LINEUP_CELLS);
    BU_COST = price_path(BACKUP_CELLS);
    cout << "Line-up cells: " << (LINEUP_CELLS.size() - 1)
         << " steps, cost " << LU_COST << "\n";
    cout << "Back-up cells: " << (BACKUP_CELLS.size() - 1)
         << " steps, cost " << BU_COST << "\n";
}

struct Stages12 {
    AStarResult bare, facing;
    vector<Pt> pts_b, pts_f;
    vector<double> heads_b_deg, heads_f_deg;
};

// Stages 1 and 2 - identical in both Python
// files: the bare goal cell, then the facing
// goal.
Stages12 run_stages_1_2() {
    using std::cout;
    Stages12 s;
    judge("Driver preset (the benchmark)", PRESET_PTS,
          headings_of(PRESET_PTS), false, 0, PRESET_LEN);
    cout << "=== Stage 1 - bare goal cell ===\n";
    s.bare = hybrid_astar(g_blocked, START, STOP);
    cout << "  Steps: " << (s.bare.cells.size() - 1)
         << " Cost: " << s.bare.cost << "\n";
    cout << "  Final heading: " << DIR_NAMES[s.bare.heads.back()]
         << "\n";
    cout << "  Heading runs: "
         << heading_runs_str(heading_runs(s.bare.heads)) << "\n";
    cout << "  Route: " << cell_list_str(s.bare.cells) << "\n";
    for (const Cell& c : s.bare.cells)
        s.pts_b.push_back({c.first + 0.5, c.second + 0.5});
    for (int h : s.bare.heads) s.heads_b_deg.push_back(h * 45.0);
    judge("Bare goal cell (the lane run)", s.pts_b, s.heads_b_deg,
          true, s.bare.cost);
    cout << "=== Stage 2 - goal cell AND facing north ===\n";
    s.facing = hybrid_astar(g_blocked, START, STOP, 0, 2);
    cout << "  Steps: " << (s.facing.cells.size() - 1)
         << " Cost: " << s.facing.cost << "\n";
    cout << "  Final heading: " << DIR_NAMES[s.facing.heads.back()]
         << "\n";
    cout << "  Heading runs: "
         << heading_runs_str(heading_runs(s.facing.heads)) << "\n";
    cout << "  Route: " << cell_list_str(s.facing.cells) << "\n";
    for (const Cell& c : s.facing.cells)
        s.pts_f.push_back({c.first + 0.5, c.second + 0.5});
    for (int h : s.facing.heads) s.heads_f_deg.push_back(h * 45.0);
    judge("Facing north at STOP", s.pts_f, s.heads_f_deg, true,
          s.facing.cost);
    auto tf = trailer_follow(s.pts_f, s.heads_f_deg);
    double arr_f = articulation(s.heads_f_deg.back(),
                                *tf.second.back());
    vector<double> hd_p = headings_of(PRESET_PTS);
    auto tp = trailer_follow(PRESET_PTS, hd_p);
    double arr_p = articulation(hd_p.back(), *tp.second.back());
    cout << "  At STOP: tractor " << f0(s.heads_f_deg.back())
         << " deg, trailer " << f1(*tf.second.back())
         << " deg, articulation " << f1(arr_f) << " deg\n";
    cout << "  Preset at STOP: tractor " << f0(hd_p.back())
         << " deg, trailer " << f1(*tp.second.back())
         << " deg, articulation " << f1(arr_p) << " deg\n";
    cout << "  The planner's route arrives folded: the last\n"
            "  arc (NE to N) folds the trailer, and only\n"
            "  one step of north follows it. The preset's\n"
            "  last 11 m are straight north, so its trailer\n"
            "  arrives straight - and the reverse can start.\n";
    return s;
}

// The line-up reverse, checked with the trailer
// judge - shared by both files' job stage.
void lineup_reverse_block(const Stages12& s) {
    using std::cout;
    vector<Pt> pts_l = lineup_points();
    vector<Pt> pts_lc(pts_l.rbegin(), pts_l.rend());
    vector<double> hd_lc(pts_lc.size(), 90.0);
    ComboResult lc = combo_check(pts_lc, hd_lc);
    cout << "  Line-up reverse (facing north): worst "
         << "articulation " << f1(lc.worst) << " deg at step "
         << opt_int(lc.worst_step) << ", first checked step "
         << opt_int(lc.first) << ", fail "
         << (lc.first_fail.has ? combo_fail_str(lc.first_fail)
                               : string("None"))
         << ", grass corners " << lc.grass << ", curb " << lc.curb
         << "\n";
    cout << "  (expect 0.0 deg - a straight line has no\n"
            "  turn in it, so the trailer never swings.)\n";
    cout << "  The bare lane run ends facing "
         << DIR_NAMES[s.bare.heads.back()]
         << " - it cannot start the line-up reverse, which "
            "needs north.\n";
}

vector<Cell> fake_grass_route() {
    vector<Cell> r;
    for (int y = 35; y <= 40; y++) r.push_back({10, y});
    for (int x = 11; x <= 63; x++) r.push_back({x, 40});
    for (int y = 39; y >= 35; y--) r.push_back({63, y});
    return r;
}

// Fakes 2 to 5 - identical in both Python files.
void run_fakes_2_to_5(const Stages12& s) {
    using std::cout;
    auto f2r = check_articulation(s.pts_f, s.heads_f_deg, 0.0);
    cout << "Fake 2 - doctored peak (claims 0.0 deg): "
         << (f2r.first ? "PASS" : "FAIL") << " - " << f2r.second
         << "\n";
    cout << "  (expect FAIL - the checker re-measures the "
            "peak itself.)\n";
    vector<Cell> fg = fake_grass_route();
    auto f3 = check_route(g_blocked, fg, START, STOP,
                          price_path(fg));
    cout << "Fake 3 - grass-cutting route: "
         << (f3.first ? "PASS" : "FAIL") << " - " << f3.second
         << "\n";
    cout << "  (expect FAIL - step 28, (33, 40), is grass:\n"
            "  north of the lane past the west block.)\n";
    vector<Cell> fj = {START, {12, 35}, STOP};
    auto f4 = check_route(g_blocked, fj, START, STOP,
                          price_path(fj));
    cout << "Fake 4 - jumping route: "
         << (f4.first ? "PASS" : "FAIL") << " - " << f4.second
         << "\n";
    cout << "  (expect FAIL - (10, 35) to (12, 35) is 2 m.)\n";
    auto f5 = check_hybrid_facing(s.bare.cells, s.bare.heads,
                                  s.bare.cost, 2);
    cout << "Fake 5 - lane run claimed facing north: "
         << (f5.first ? "PASS" : "FAIL") << " - " << f5.second
         << "\n";
    cout << "  (expect FAIL - it ends facing east. The\n"
            "  cell is right and the facing is wrong.)\n";
}

// === the base build: planner-finds-the-turn.py ===
void run_base() {
    using std::cout;
    Stages12 s = run_stages_1_2();
    cout << "=== Stage 3 - the job ===\n";
    cout << "  The facing leg ends at STOP heading north,\n"
            "  so the job can start: line-up, then back-up.\n"
            "  Both are reverses - the truck faces north\n"
            "  and moves south. This planner has no reverse\n"
            "  move, so the reverses are NOT planned: they\n"
            "  are the driver's straight lines, checked,\n"
            "  not found. The job is a waypoint sequence,\n"
            "  and the planner only finds its first leg.\n";
    long long job_steps = (long long)s.facing.cells.size() - 1 + 17 + 17;
    long long job_cost = (long long)s.facing.cost + LU_COST + BU_COST;
    cout << "  Job: facing leg " << (s.facing.cells.size() - 1)
         << " steps, cost " << s.facing.cost << ", + line-up 17/"
         << LU_COST << " + back-up 17/" << BU_COST << " = "
         << job_steps << " steps, cost " << job_cost << "\n";
    long long baked_job_steps = BAKED_STEPS + 17 + 17;
    long long baked_job_cost = BAKED_COST + LU_COST + BU_COST;
    cout << "  Preset job (baked E = 5): " << BAKED_STEPS
         << " + 17 + 17 = " << baked_job_steps << " steps, cost "
         << BAKED_COST << " + 170 + 170 = " << baked_job_cost
         << "\n";
    auto jf = check_hybrid_facing(s.facing.cells, s.facing.heads,
                                  s.facing.cost, 2);
    cout << "  Job leg 1 (drive to STOP, facing north): "
         << (jf.first ? "PASS" : "FAIL") << " - " << jf.second
         << "\n";
    auto jl = check_route(g_blocked, LINEUP_CELLS, STOP, LINEUP,
                          LU_COST);
    cout << "  Job leg 2 (line-up, reverse south): "
         << (jl.first ? "PASS" : "FAIL") << " - " << jl.second
         << "\n";
    auto jb = check_route(g_blocked, BACKUP_CELLS, LINEUP, B7,
                          BU_COST);
    cout << "  Job leg 3 (back-up into B7): "
         << (jb.first ? "PASS" : "FAIL") << " - " << jb.second
         << "\n";
    lineup_reverse_block(s);
    cout << "--- The three stages, side by side ---\n";
    cout << "  Bare goal: " << (s.bare.cells.size() - 1)
         << " steps, cost " << s.bare.cost << ", ends "
         << DIR_NAMES[s.bare.heads.back()] << "\n";
    cout << "  Facing north: " << (s.facing.cells.size() - 1)
         << " steps, cost " << s.facing.cost << ", ends "
         << DIR_NAMES[s.facing.heads.back()] << "\n";
    cout << "  Job (facing + reverses): " << job_steps
         << " steps, cost " << job_cost << "\n";
    cout << "  Preset (baked E = 5): " << BAKED_STEPS
         << " steps, cost " << BAKED_COST << ", worst "
         << f1(BAKED_WORST) << "\n";
    cout << "  Preset job (baked E = 5): " << baked_job_steps
         << " steps, cost " << baked_job_cost << "\n";
    auto f1r = check_hybrid_facing(s.facing.cells, s.facing.heads,
                                   s.facing.cost + 10, 2);
    cout << "Fake 1 - doctored facing total: "
         << (f1r.first ? "PASS" : "FAIL") << " - " << f1r.second
         << "\n";
    cout << "  (expect FAIL - the measured total is real.)\n";
    run_fakes_2_to_5(s);
    auto f6 = check_job_total(s.facing.cost, job_cost + 10);
    cout << "Fake 6 - doctored job total: "
         << (f6.first ? "PASS" : "FAIL") << " - " << f6.second
         << "\n";
    cout << "  (expect FAIL - the job re-adds to facing "
            "+ 170 + 170.)\n";
    auto c1 = check_hybrid_facing(s.facing.cells, s.facing.heads,
                                  s.facing.cost, 2);
    cout << "Control - facing route as reported: "
         << (c1.first ? "PASS" : "FAIL") << " - " << c1.second
         << "\n";
    auto c2 = check_job_total(s.facing.cost, job_cost);
    cout << "Control - job total as reported: "
         << (c2.first ? "PASS" : "FAIL") << " - " << c2.second
         << "\n";
    auto c3 = check_continuous(PRESET_PTS, PRESET_LEN);
    cout << "Control - preset route: "
         << (c3.first ? "PASS" : "FAIL") << " - " << c3.second
         << "\n";
    cout << "  (expect all three PASS - the checker is not "
            "just failing everything.)\n";
    cout << "Done. This draft closes when you can explain, in\n"
            "your own words: what the facing adds, what the\n"
            "job adds, and why the cheapest facing route\n"
            "arrives with the trailer folded.\n";
}

// === the variant: planner-finds-the-turn-straight-trailer.py ===
void run_straight() {
    using std::cout;
    Stages12 s = run_stages_1_2();
    cout << "=== Stage 3 - goal cell AND facing north AND\n"
            "    trailer straight (last 10 m straight) ===\n";
    AStarResult st = hybrid_astar(g_blocked, START, STOP, 0, 2,
                                  GOAL_STRAIGHT);
    vector<Pt> pts_s;
    vector<double> heads_s_deg;
    double arr_s = 0.0;
    long long job_steps = 0, job_cost = 0;
    if (!st.found) {
        cout << "  NO ROUTE - the planner finds nothing\n"
                "  with the trailer straight. That is the\n"
                "  result, not a failure: the goal asks\n"
                "  for 10 m of straight north into STOP,\n"
                "  and no route on this grid meets it.\n"
                "  The job cannot start - there is no\n"
                "  straight leg to start it from.\n";
    } else {
        cout << "  Steps: " << (st.cells.size() - 1)
             << " Cost: " << st.cost << "\n";
        cout << "  Final heading: " << DIR_NAMES[st.heads.back()]
             << "\n";
        cout << "  Heading runs: "
             << heading_runs_str(heading_runs(st.heads)) << "\n";
        cout << "  Route: " << cell_list_str(st.cells) << "\n";
        for (const Cell& c : st.cells)
            pts_s.push_back({c.first + 0.5, c.second + 0.5});
        for (int h : st.heads) heads_s_deg.push_back(h * 45.0);
        judge("Trailer straight at STOP", pts_s, heads_s_deg, true,
              st.cost);
        auto ts = trailer_follow(pts_s, heads_s_deg);
        arr_s = articulation(heads_s_deg.back(), *ts.second.back());
        cout << "  At STOP: tractor " << f0(heads_s_deg.back())
             << " deg, trailer " << f1(*ts.second.back())
             << " deg, articulation " << f1(arr_s) << " deg\n";
        cout << "  (the rule asked for 10 m straight north;\n"
                "  the trailer judge MEASURED the arrival -\n"
                "  the two must agree, or the rule is wrong.)\n";
        cout << "  The facing route arrives folded because\n"
                "  its last arc (NE to N) is followed by\n"
                "  only one step of north. This route turns\n"
                "  onto STOP's column earlier and drives\n"
                "  north 10 m, so the trailer straightens\n"
                "  out before arrival - like the preset's\n"
                "  last 11 m straight north.\n";
    }
    cout << "=== Stage 4 - the job (from the straight leg) ===\n";
    cout << "  The straight leg ends at STOP heading north\n"
            "  with the trailer straight, so the job can\n"
            "  start: line-up, then back-up. Both are\n"
            "  reverses - the truck faces north and moves\n"
            "  south. This planner has no reverse move, so\n"
            "  the reverses are NOT planned: they are the\n"
            "  driver's straight lines, checked, not\n"
            "  found. The job is a waypoint sequence, and\n"
            "  the planner only finds its first leg.\n";
    if (!st.found) {
        cout << "  Job: NO straight leg, so no job total.\n";
    } else {
        job_steps = (long long)st.cells.size() - 1 + 17 + 17;
        job_cost = (long long)st.cost + LU_COST + BU_COST;
        cout << "  Job: straight leg " << (st.cells.size() - 1)
             << " steps, cost " << st.cost << ", + line-up 17/"
             << LU_COST << " + back-up 17/" << BU_COST << " = "
             << job_steps << " steps, cost " << job_cost << "\n";
    }
    long long baked_job_steps = BAKED_STEPS + 17 + 17;
    long long baked_job_cost = BAKED_COST + LU_COST + BU_COST;
    cout << "  Preset job (baked E = 5): " << BAKED_STEPS
         << " + 17 + 17 = " << baked_job_steps << " steps, cost "
         << BAKED_COST << " + 170 + 170 = " << baked_job_cost
         << "\n";
    if (st.found) {
        auto jf = check_hybrid_straight(st.cells, st.heads, st.cost,
                                        2, GOAL_STRAIGHT);
        cout << "  Job leg 1 (drive to STOP, trailer "
             << "straight): " << (jf.first ? "PASS" : "FAIL")
             << " - " << jf.second << "\n";
    }
    auto jl = check_route(g_blocked, LINEUP_CELLS, STOP, LINEUP,
                          LU_COST);
    cout << "  Job leg 2 (line-up, reverse south): "
         << (jl.first ? "PASS" : "FAIL") << " - " << jl.second
         << "\n";
    auto jb = check_route(g_blocked, BACKUP_CELLS, LINEUP, B7,
                          BU_COST);
    cout << "  Job leg 3 (back-up into B7): "
         << (jb.first ? "PASS" : "FAIL") << " - " << jb.second
         << "\n";
    lineup_reverse_block(s);
    cout << "--- The stages, side by side ---\n";
    cout << "  Bare goal: " << (s.bare.cells.size() - 1)
         << " steps, cost " << s.bare.cost << ", ends "
         << DIR_NAMES[s.bare.heads.back()] << "\n";
    cout << "  Facing north: " << (s.facing.cells.size() - 1)
         << " steps, cost " << s.facing.cost << ", ends "
         << DIR_NAMES[s.facing.heads.back()]
         << ", arrives folded 47.5 deg\n";
    if (st.found) {
        cout << "  Trailer straight: " << (st.cells.size() - 1)
             << " steps, cost " << st.cost << ", ends "
             << DIR_NAMES[st.heads.back()] << ", arrives "
             << f1(arr_s) << " deg\n";
        cout << "  Job (straight + reverses): " << job_steps
             << " steps, cost " << job_cost << "\n";
    } else {
        cout << "  Trailer straight: NO ROUTE\n";
        cout << "  Job (straight + reverses): no job\n";
    }
    cout << "  Preset (baked E = 5): " << BAKED_STEPS
         << " steps, cost " << BAKED_COST << ", worst "
         << f1(BAKED_WORST) << "\n";
    cout << "  Preset job (baked E = 5): " << baked_job_steps
         << " steps, cost " << baked_job_cost << "\n";
    if (st.found) {
        auto f1r = check_hybrid_straight(st.cells, st.heads,
                                         st.cost + 10, 2,
                                         GOAL_STRAIGHT);
        cout << "Fake 1 - doctored straight total: "
             << (f1r.first ? "PASS" : "FAIL") << " - " << f1r.second
             << "\n";
        cout << "  (expect FAIL - the measured total is real.)\n";
    } else {
        cout << "Fake 1 - skipped, no straight route.\n";
    }
    run_fakes_2_to_5(s);
    if (st.found) {
        auto f6 = check_job_total(st.cost, job_cost + 10);
        cout << "Fake 6 - doctored job total: "
             << (f6.first ? "PASS" : "FAIL") << " - " << f6.second
             << "\n";
        cout << "  (expect FAIL - the job re-adds to "
                "straight + 170 + 170.)\n";
    } else {
        cout << "Fake 6 - skipped, no straight route.\n";
    }
    auto c1 = check_hybrid_facing(s.facing.cells, s.facing.heads,
                                  s.facing.cost, 2);
    cout << "Control - facing route as reported: "
         << (c1.first ? "PASS" : "FAIL") << " - " << c1.second
         << "\n";
    if (st.found) {
        auto c2 = check_job_total(st.cost, job_cost);
        cout << "Control - job total as reported: "
             << (c2.first ? "PASS" : "FAIL") << " - " << c2.second
             << "\n";
    }
    auto c3 = check_continuous(PRESET_PTS, PRESET_LEN);
    cout << "Control - preset route: "
         << (c3.first ? "PASS" : "FAIL") << " - " << c3.second
         << "\n";
    if (st.found) {
        auto c4 = check_hybrid_straight(st.cells, st.heads, st.cost,
                                        2, GOAL_STRAIGHT);
        cout << "Control - straight route as reported: "
             << (c4.first ? "PASS" : "FAIL") << " - " << c4.second
             << "\n";
        double worst_s = combo_check(pts_s, heads_s_deg).worst;
        auto c5 = check_articulation(pts_s, heads_s_deg, worst_s);
        cout << "Control - straight peak as measured: "
             << (c5.first ? "PASS" : "FAIL") << " - " << c5.second
             << "\n";
    }
    cout << "  (expect all PASS - the checker is not "
            "just failing everything.)\n";
    cout << "Done. This draft closes when you can explain, in\n"
            "your own words: what the straight run adds,\n"
            "what it costs, and why the trailer arrives\n"
            "straight at STOP this time.\n";
}

int main(int argc, char** argv) {
    bool straight = argc > 1 && string(argv[1]) == "straight";
    init_map();
    prologue(straight);
    if (straight)
        run_straight();
    else
        run_base();
    return 0;
}
