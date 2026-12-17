// FROBI comparison - RUN 2 - C++ PORT
// ====================================
// A faithful C++17 port of the Python build:
//   frobi-map-run2.py          (the Run 2 map module)
//   run2-comparison-nov13.py   (the comparison build)
// Same map, same logic, same costs - not a redesign.
// The port covers the computation: the map raster,
// A*, the preset, the back-up, the exit loop, the
// follower, and Run 1's judges/checkers. Only the
// matplotlib pictures are not ported.
//
// Python semantics mirrored deliberately:
//  - heapq pops (f, counter, cell): the counter
//    tie-break is reproduced so the A* path itself,
//    not just its cost, matches the Python build.
//  - round() is Python's round-half-even; the cell
//    counts in straight_pts / arc_points and the
//    route cost use it (py_round below).
//  - int() truncation toward zero matches C++'s
//    double-to-int cast for the values used here.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <charconv>
#include <algorithm>
#include <map>
#include <optional>
#include <queue>
#include <set>
#include <string>
#include <utility>
#include <vector>

using Cell = std::pair<int, int>;        // (gx, gy)
using Pt = std::pair<double, double>;    // (x, y) metres

static const double PI = std::acos(-1.0);

// Python round(): round half to even.
static long py_round(double x) {
    double f = std::floor(x);
    double d = x - f;
    if (d > 0.5) return (long)f + 1;
    if (d < 0.5) return (long)f;
    long fl = (long)f;
    return (fl % 2 == 0) ? fl : fl + 1;
}

static std::string fmt_cell(const Cell& c) {
    char buf[64];
    std::snprintf(buf, sizeof(buf), "(%d, %d)", c.first,
                  c.second);
    return buf;
}

// Shortest round-trip formatting, like Python's repr.
static std::string fmt_double(double v) {
    char buf[40];
    auto res = std::to_chars(buf, buf + sizeof(buf), v);
    return std::string(buf, res.ptr);
}

static std::string fmt_pt(const Pt& p) {
    return "(" + fmt_double(p.first) + ", " +
           fmt_double(p.second) + ")";
}

// --- Run 1 constants, unchanged (frobi-map-run2.py) ---
static const int YARD_WIDTH = 226;
static const int YARD_HEIGHT = 95;
static const Cell START(92, 65);         // cell of START
static const Pt START_PT(92.5, 65.7);
static const Pt GATE_PT(96.0, 67.0);
static const Cell STOP_CELL(67, 45);
static const Pt STOP_PT(67.0, 45.0);
static const Cell B7(63, 1);
static const Pt B7_PT(63.0, 1.0);
static const double TRACTOR_LEN = 6.0;
static const double TRACTOR_WID = 2.6;
static const double OVERLAP = 1.5;
static const double TRAILER_LEN = 16.15;
static const double TRAILER_WID = 2.6;
static const double COMBO_LEN = 20.65;
static const double ARTIC_LIMIT = 50.0;
static const double ARTIC_OLD = 45.0;
static const double ARC_R = 6.0;
static const double BOT_R = 10.0;
static const double NORTH_R = 10.0;
static const double BEND_STRAIGHT = 5.0;
static const double CURB_W = 0.15;

// --- Corrected-yard geometry ---
static const Pt FENCE_A(24.0, 79.0);
static const Pt FENCE_B(155.0, 51.0);
static const Pt GATE_FOOT(95.1, 64.0);
static const Pt FACE_A(30.0, 0.0);
static const Pt FACE_B(104.0, 6.0);
static const std::vector<Pt> LOT_POLY = {
    {24.0, 79.0}, {155.0, 51.0}, {170.0, 48.0},
    {165.0, 32.0}, {134.0, 18.0}, {104.0, 6.0},
    {30.0, 0.0}, {10.0, 2.0}, {8.0, 22.0}};
static const Pt ISLAND_C(91.0, 57.8);
static const double ISLAND_A = 10.0;
static const double ISLAND_B = 5.0;
static const double PATCH[4] = {133.0, 21.0, 147.0, 31.0};
static const Pt PC_CENTRE(95.0, 49.0);
static const Cell STOPC = STOP_CELL;

static Pt unit_vec(double dx, double dy) {
    double n = std::hypot(dx, dy);
    return {dx / n, dy / n};
}

static Pt FACE_DIR, FACE_N, FENCE_DIR, FENCE_N;

static bool in_poly(double x, double y,
                    const std::vector<Pt>& poly) {
    bool inside = false;
    int n = (int)poly.size();
    for (int i = 0; i < n; i++) {
        double x1 = poly[i].first, y1 = poly[i].second;
        double x2 = poly[(i + 1) % n].first;
        double y2 = poly[(i + 1) % n].second;
        if ((y1 > y) != (y2 > y)) {
            double xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1);
            if (x < xin) inside = !inside;
        }
    }
    return inside;
}

static double seg_dist(double px, double py, double ax,
                       double ay, double bx, double by) {
    double dx = bx - ax, dy = by - ay;
    double length2 = dx * dx + dy * dy;
    if (length2 == 0) return std::hypot(px - ax, py - ay);
    double t = ((px - ax) * dx + (py - ay) * dy) / length2;
    t = std::max(0.0, std::min(1.0, t));
    return std::hypot(px - (ax + t * dx),
                      py - (ay + t * dy));
}

static std::set<Cell> rect_cells(double cx, double cy,
                                 double ux, double uy,
                                 double hl, double hw) {
    std::set<Cell> cells;
    double r = hl + hw + 1.0;
    for (int gx = (int)(cx - r); gx <= (int)(cx + r); gx++)
        for (int gy = (int)(cy - r); gy <= (int)(cy + r);
             gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - cx) * ux + (py - cy) * uy;
            double dv = (px - cx) * (-uy) + (py - cy) * ux;
            if (std::fabs(du) <= hl && std::fabs(dv) <= hw)
                cells.insert({gx, gy});
        }
    return cells;
}

static Pt face_point(double face_x) {
    double t = (face_x - FACE_A.first) /
               (FACE_B.first - FACE_A.first);
    return {FACE_A.first + t * (FACE_B.first - FACE_A.first),
            FACE_A.second + t * (FACE_B.second - FACE_A.second)};
}

static std::set<Cell> lot_cells() {
    std::set<Cell> cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++)
            if (in_poly(gx + 0.5, gy + 0.5, LOT_POLY))
                cells.insert({gx, gy});
    return cells;
}

static std::set<Cell> band_cells() {
    std::set<Cell> cells;
    double ax = FENCE_A.first, ay = FENCE_A.second;
    double bx = FENCE_B.first, by = FENCE_B.second;
    double dx = bx - ax, dy = by - ay;
    double length2 = dx * dx + dy * dy;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double t = ((px - ax) * dx + (py - ay) * dy) /
                       length2;
            if (t < 0.0 || t > 1.0) continue;
            double dist = (px - ax) * FENCE_N.first +
                          (py - ay) * FENCE_N.second;
            double width = (ax + t * dx) < GATE_FOOT.first
                               ? 7.0
                               : 8.2;
            if (0.0 <= dist && dist <= width)
                cells.insert({gx, gy});
        }
    return cells;
}

static std::set<Cell> island_cells() {
    std::set<Cell> cells;
    double ux = FENCE_DIR.first, uy = FENCE_DIR.second;
    double vx = -uy, vy = ux;
    double cx = ISLAND_C.first, cy = ISLAND_C.second;
    for (int gx = (int)(cx - 13); gx <= (int)(cx + 13); gx++)
        for (int gy = (int)(cy - 13); gy <= (int)(cy + 13);
             gy++) {
            double px = gx + 0.5 - cx, py = gy + 0.5 - cy;
            double du = px * ux + py * uy;
            double dv = px * vx + py * vy;
            double a = du / ISLAND_A, b = dv / ISLAND_B;
            if (a * a + b * b <= 1.0) cells.insert({gx, gy});
        }
    return cells;
}

static std::set<Cell> patch_cells() {
    std::set<Cell> cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            if (PATCH[0] <= px && px <= PATCH[2] &&
                PATCH[1] <= py && py <= PATCH[3])
                cells.insert({gx, gy});
        }
    return cells;
}

static std::set<Cell> building_cells() {
    std::set<Cell> cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - FACE_A.first) * FACE_DIR.first +
                        (py - FACE_A.second) * FACE_DIR.second;
            double dv = (px - FACE_A.first) * FACE_N.first +
                        (py - FACE_A.second) * FACE_N.second;
            if (dv >= 0.0) continue;
            if (du < -2.0) continue;
            double face_x = FACE_A.first + du;
            if (61.0 <= face_x && face_x <= 65.0 &&
                dv >= -2.5)
                continue;          // the B7 bay notch
            cells.insert({gx, gy});
        }
    return cells;
}

static std::vector<std::pair<double, std::set<Cell>>>
docked_trailer_cells() {
    std::vector<std::pair<double, std::set<Cell>>> out;
    const double fxs[5] = {75.6, 83.2, 90.6, 97.5, 103.5};
    for (double fx : fxs) {
        Pt b = face_point(fx);
        double cx = b.first + FACE_N.first * (TRAILER_LEN / 2.0);
        double cy = b.second + FACE_N.second * (TRAILER_LEN / 2.0);
        out.push_back({fx, rect_cells(cx, cy, FACE_N.first,
                                      FACE_N.second,
                                      TRAILER_LEN / 2.0,
                                      TRAILER_WID / 2.0)});
    }
    return out;
}

static std::set<Cell> staging_cells() {
    std::set<Cell> cells;
    const double cys[3] = {38.0, 42.0, 46.0};
    for (double cy : cys) {
        auto s = rect_cells(155.0, cy, FACE_DIR.first,
                            FACE_DIR.second, TRAILER_LEN / 2.0,
                            TRAILER_WID / 2.0);
        cells.insert(s.begin(), s.end());
    }
    return cells;
}

static std::set<Cell> dropped_cells() {
    std::set<Cell> cells;
    const double cc[5][2] = {{13, 15}, {19, 12}, {23, 13},
                             {27, 8}, {29, 11}};
    for (auto& c : cc) {
        auto s = rect_cells(c[0], c[1], 0.0, 1.0,
                            TRAILER_LEN / 2.0,
                            TRAILER_WID / 2.0);
        cells.insert(s.begin(), s.end());
    }
    return cells;
}

static std::set<Cell> trailer_cells() {
    std::set<Cell> cells;
    for (auto& pr : docked_trailer_cells())
        cells.insert(pr.second.begin(), pr.second.end());
    auto st = staging_cells();
    cells.insert(st.begin(), st.end());
    auto dr = dropped_cells();
    cells.insert(dr.begin(), dr.end());
    return cells;
}

static std::set<Cell> pc_parked() {
    return rect_cells(PC_CENTRE.first, PC_CENTRE.second,
                      FACE_DIR.first, FACE_DIR.second,
                      COMBO_LEN / 2.0, TRAILER_WID / 2.0);
}

static std::set<Cell> fence_cells() {
    std::set<Cell> cells;
    double mouth = 4.0;
    double gx0 = GATE_FOOT.first, gy0 = GATE_FOOT.second;
    double jx0 = gx0 + FENCE_N.first * 8.2;
    double jy0 = gy0 + FENCE_N.second * 8.2;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double d_west = seg_dist(px, py, FENCE_A.first,
                                     FENCE_A.second, gx0, gy0);
            double d_gate = std::hypot(px - gx0, py - gy0);
            if (d_west <= 0.55 && d_gate > mouth) {
                cells.insert({gx, gy});
                continue;
            }
            double d_jog = seg_dist(
                px, py, jx0, jy0,
                FENCE_B.first + FENCE_N.first * 8.2,
                FENCE_B.second + FENCE_N.second * 8.2);
            double d_hook = seg_dist(
                px, py, FENCE_B.first + FENCE_N.first * 8.2,
                FENCE_B.second + FENCE_N.second * 8.2,
                FENCE_B.first, FENCE_B.second);
            if (d_jog <= 0.55 || d_hook <= 0.55)
                cells.insert({gx, gy});
        }
    return cells;
}

static std::set<Cell> bay_cells() {
    std::set<Cell> cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - FACE_A.first) * FACE_DIR.first +
                        (py - FACE_A.second) * FACE_DIR.second;
            double dv = (px - FACE_A.first) * FACE_N.first +
                        (py - FACE_A.second) * FACE_N.second;
            double face_x = FACE_A.first + du;
            if (61.0 <= face_x && face_x <= 65.0 &&
                -2.5 <= dv && dv <= 0.0)
                cells.insert({gx, gy});
        }
    return cells;
}

// The map sets, built once (frobi-map-run2.py module
// level).
static std::set<Cell> LOT, BAND, ISLAND, PATCHC, BUILDING,
    TRAILERS, PC, FENCE, BAY, PAVEMENT, HARD, BLOCKED, GRASS;

static void build_map() {
    FACE_DIR = unit_vec(FACE_B.first - FACE_A.first,
                        FACE_B.second - FACE_A.second);
    FACE_N = {-FACE_DIR.second, FACE_DIR.first};
    FENCE_DIR = unit_vec(FENCE_B.first - FENCE_A.first,
                         FENCE_B.second - FENCE_A.second);
    FENCE_N = {-FENCE_DIR.second, FENCE_DIR.first};
    LOT = lot_cells();
    BAND = band_cells();
    ISLAND = island_cells();
    PATCHC = patch_cells();
    BUILDING = building_cells();
    TRAILERS = trailer_cells();
    PC = pc_parked();
    FENCE = fence_cells();
    BAY = bay_cells();
    PAVEMENT = LOT;
    PAVEMENT.insert(BAND.begin(), BAND.end());
    PAVEMENT.insert(BAY.begin(), BAY.end());
    HARD = BUILDING;
    HARD.insert(TRAILERS.begin(), TRAILERS.end());
    HARD.insert(PC.begin(), PC.end());
    HARD.insert(FENCE.begin(), FENCE.end());
    for (int gy = 0; gy < YARD_HEIGHT; gy++)
        for (int gx = 0; gx < YARD_WIDTH; gx++)
            if (!PAVEMENT.count({gx, gy}))
                BLOCKED.insert({gx, gy});
    BLOCKED.insert(ISLAND.begin(), ISLAND.end());
    BLOCKED.insert(PATCHC.begin(), PATCHC.end());
    BLOCKED.insert(HARD.begin(), HARD.end());
    BLOCKED.erase(B7);
    GRASS = BLOCKED;
    for (auto& c : HARD) GRASS.erase(c);
}

// --- Run 1 machinery, copied faithfully ---

static int get_distance(const Cell& a, const Cell& b) {
    int dx = std::abs(a.first - b.first);
    int dy = std::abs(a.second - b.second);
    if (dx > dy) return 14 * dy + 10 * (dx - dy);
    return 14 * dx + 10 * (dy - dx);
}

static bool point_blocked(double x, double y) {
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH &&
          0 <= cy && cy < YARD_HEIGHT))
        return true;
    return BLOCKED.count({cx, cy}) > 0;
}

// A* on the grid, eight moves, straight 10, diagonal
// 14, the guess GetDistance only. Mirrors heapq:
// entries are (f, counter, cell) and pop in that
// order, so the path matches the Python build.
struct AStarResult {
    bool found;
    std::vector<Cell> path;
    int cost;
};

static AStarResult astar_paved(const std::set<Cell>& blocked,
                               const Cell& start,
                               const Cell& goal) {
    static const int moves[8][2] = {{1, 1}, {1, 0}, {0, 1},
                                    {-1, 1}, {1, -1},
                                    {-1, 0}, {0, -1},
                                    {-1, -1}};
    struct Entry {
        int f;
        long counter;
        Cell cell;
    };
    struct Cmp {
        bool operator()(const Entry& a, const Entry& b) const {
            if (a.f != b.f) return a.f > b.f;
            return a.counter > b.counter;
        }
    };
    std::priority_queue<Entry, std::vector<Entry>, Cmp>
        open_list;
    long counter = 0;
    open_list.push({get_distance(start, goal), 0, start});
    std::map<Cell, std::optional<Cell>> came_from;
    came_from[start] = std::nullopt;
    std::map<Cell, int> g_score;
    g_score[start] = 0;
    std::set<Cell> closed;
    while (!open_list.empty()) {
        Entry cur = open_list.top();
        open_list.pop();
        Cell current = cur.cell;
        if (closed.count(current)) continue;
        closed.insert(current);
        if (current == goal) {
            std::vector<Cell> path;
            std::optional<Cell> c = current;
            while (c.has_value()) {
                path.push_back(*c);
                c = came_from[*c];
            }
            std::reverse(path.begin(), path.end());
            return {true, path, g_score[goal]};
        }
        for (auto& mv : moves) {
            Cell nxt(current.first + mv[0],
                     current.second + mv[1]);
            if (!(0 <= nxt.first && nxt.first < YARD_WIDTH))
                continue;
            if (!(0 <= nxt.second && nxt.second < YARD_HEIGHT))
                continue;
            if (blocked.count(nxt)) continue;
            int step = get_distance(current, nxt);
            int new_g = g_score[current] + step;
            auto it = g_score.find(nxt);
            if (it == g_score.end() || new_g < it->second) {
                g_score[nxt] = new_g;
                came_from[nxt] = current;
                counter += 1;
                int f = new_g + get_distance(nxt, goal);
                open_list.push({f, counter, nxt});
            }
        }
    }
    return {false, {}, 0};
}

static int price_path(const std::vector<Cell>& path) {
    int total = 0;
    for (size_t i = 1; i < path.size(); i++)
        total += get_distance(path[i - 1], path[i]);
    return total;
}

static bool segment_free(const Pt& a, const Pt& b) {
    double dx = b.first - a.first;
    double dy = b.second - a.second;
    double dist = std::hypot(dx, dy);
    int steps = std::max(1, (int)(dist / 0.1) + 1);
    for (int i = 0; i <= steps; i++) {
        double t = (double)i / steps;
        if (point_blocked(a.first + dx * t,
                          a.second + dy * t))
            return false;
    }
    return true;
}

static std::vector<double> headings_of(
    const std::vector<Pt>& path) {
    std::vector<double> heads;
    for (size_t i = 1; i < path.size(); i++) {
        double dx = path[i].first - path[i - 1].first;
        double dy = path[i].second - path[i - 1].second;
        heads.push_back(std::atan2(dy, dx) * 180.0 / PI);
    }
    if (heads.empty()) return heads;
    std::vector<double> out;
    out.push_back(heads[0]);
    out.insert(out.end(), heads.begin(), heads.end());
    return out;
}

static std::vector<Pt> rect_corners(double cx, double cy,
                                    double heading_deg,
                                    double length,
                                    double width) {
    double a = heading_deg * PI / 180.0;
    double ux = std::cos(a), uy = std::sin(a);
    double px = -uy, py = ux;
    double hl = length / 2.0, hw = width / 2.0;
    std::vector<Pt> corners;
    const int sgn[2] = {1, -1};
    for (int s1 : sgn)
        for (int s2 : sgn) {
            double ox = s1 * hl * ux + s2 * hw * px;
            double oy = s1 * hl * uy + s2 * hw * py;
            corners.push_back({cx + ox * 0.975,
                               cy + oy * 0.975});
        }
    return corners;
}

static double rect_dist(double px, double py, double s_x,
                        double s_y, double e_x, double e_y) {
    double dx = std::max({s_x - px, 0.0, px - e_x});
    double dy = std::max({s_y - py, 0.0, py - e_y});
    return std::hypot(dx, dy);
}

static double edge_distance(double x, double y) {
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH &&
          0 <= cy && cy < YARD_HEIGHT))
        return 99.0;
    bool on_grass = GRASS.count({cx, cy}) > 0;
    for (int span = 1; span <= 3; span++) {
        std::optional<double> best;
        for (int gy = cy - span; gy <= cy + span; gy++)
            for (int gx = cx - span; gx <= cx + span; gx++) {
                if (!(0 <= gx && gx < YARD_WIDTH &&
                      0 <= gy && gy < YARD_HEIGHT))
                    continue;
                if ((GRASS.count({gx, gy}) > 0) == on_grass)
                    continue;
                double d = rect_dist(x, y, gx, gy, gx + 1,
                                     gy + 1);
                if (!best.has_value() || d < *best) best = d;
            }
        if (best.has_value())
            return on_grass ? *best : -*best;
    }
    return on_grass ? 99.0 : -99.0;
}

struct FootprintResult {
    bool ok;
    std::optional<int> first;
    std::optional<std::string> first_fail;
    int grass;
    std::optional<int> worst_step;
    int worst_count;
    int curb;
    std::optional<std::string> first_curb;
};

static FootprintResult footprint_check(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double length = TRACTOR_LEN,
    double width = TRACTOR_WID) {
    FootprintResult r;
    r.ok = false;
    r.grass = 0;
    r.worst_count = 0;
    r.curb = 0;
    for (size_t i = 0; i < points.size(); i++) {
        auto corners = rect_corners(points[i].first,
                                    points[i].second,
                                    headings[i], length,
                                    width);
        if (!r.first.has_value()) r.first = (int)i;
        int step_grass = 0;
        for (auto& c : corners) {
            int cx = (int)std::floor(c.first);
            int cy = (int)std::floor(c.second);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!r.first_fail.has_value())
                    r.first_fail = "(" + std::to_string(i) +
                                   ", " + fmt_pt(c) +
                                   ", 'outside the yard')";
                continue;
            }
            if (HARD.count({cx, cy})) {
                if (!r.first_fail.has_value())
                    r.first_fail = "(" + std::to_string(i) +
                                   ", " + fmt_pt(c) + ", " +
                                   fmt_cell({cx, cy}) + ")";
                continue;
            }
            if (point_blocked(c.first, c.second)) {
                step_grass += 1;
                if (!r.first_fail.has_value())
                    r.first_fail = "(" + std::to_string(i) +
                                   ", " + fmt_pt(c) +
                                   ", 'grass')";
            } else {
                double d = edge_distance(c.first, c.second);
                if (d >= -CURB_W - 1e-9) {
                    r.curb += 1;
                    if (!r.first_curb.has_value()) {
                        char buf[160];
                        std::snprintf(buf, sizeof(buf),
                                      "(%d, %s, %.2f)",
                                      (int)i,
                                      fmt_pt(c).c_str(), -d);
                        r.first_curb = buf;
                    }
                }
            }
        }
        r.grass += step_grass;
        if (step_grass > r.worst_count) {
            r.worst_count = step_grass;
            r.worst_step = (int)i;
        }
    }
    r.ok = !r.first_fail.has_value() && r.curb == 0;
    return r;
}

struct TurnResult {
    bool ok;
    std::optional<std::pair<int, double>> bad;
};

static TurnResult turn_check(
    const std::vector<double>& headings) {
    for (size_t i = 1; i < headings.size(); i++) {
        double jump = headings[i] - headings[i - 1];
        while (jump > 180) jump -= 360;
        while (jump <= -180) jump += 360;
        if (std::fabs(jump) > 45.0 + 1e-9)
            return {false, std::make_pair((int)i, jump)};
    }
    return {true, std::nullopt};
}

static TurnResult fold_check(
    const std::vector<double>& headings, double limit = 90.0,
    int window = 5) {
    std::vector<double> changes;
    for (size_t i = 1; i < headings.size(); i++) {
        double d = headings[i] - headings[i - 1];
        while (d > 180) d -= 360;
        while (d <= -180) d += 360;
        changes.push_back(std::fabs(d));
    }
    for (int w = 0; w + window - 1 < (int)changes.size();
         w++) {
        double total = 0;
        for (int k = 0; k < window; k++) total += changes[w + k];
        if (total >= limit - 1e-9)
            return {false, std::make_pair(w + 1, total)};
    }
    return {true, std::nullopt};
}

static std::vector<double> arc_lengths(
    const std::vector<Pt>& points) {
    std::vector<double> out = {0.0};
    for (size_t i = 1; i < points.size(); i++)
        out.push_back(out.back() +
                      std::hypot(points[i].first -
                                     points[i - 1].first,
                                 points[i].second -
                                     points[i - 1].second));
    return out;
}

// The point that far along the route, and its heading.
// heads is headings_of(points), precomputed - the
// Python copy recomputes it per call, same values.
static std::pair<Pt, double> point_at_arc(
    const std::vector<Pt>& points,
    const std::vector<double>& arcs,
    const std::vector<double>& heads, double s) {
    if (s <= 0) return {points[0], heads[0]};
    for (size_t i = 1; i < points.size(); i++) {
        if (arcs[i] >= s) {
            double seg_len = arcs[i] - arcs[i - 1];
            double t = seg_len == 0
                           ? 0.0
                           : (s - arcs[i - 1]) / seg_len;
            double x = points[i - 1].first +
                       (points[i].first - points[i - 1].first) * t;
            double y = points[i - 1].second +
                       (points[i].second - points[i - 1].second) * t;
            double h = std::atan2(points[i].second -
                                      points[i - 1].second,
                                  points[i].first -
                                      points[i - 1].first) *
                       180.0 / PI;
            return {{x, y}, h};
        }
    }
    return {points.back(), heads.back()};
}

struct TrailerFollowResult {
    std::vector<std::optional<Pt>> pts;
    std::vector<std::optional<double>> heads;
};

static TrailerFollowResult trailer_follow(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double trailer_len = TRAILER_LEN) {
    auto arcs = arc_lengths(points);
    auto heads_all = headings_of(points);
    double lag = OVERLAP + trailer_len / 2.0;
    TrailerFollowResult out;
    for (size_t i = 0; i < points.size(); i++) {
        if (arcs[i] < lag - 1e-9) {
            out.pts.push_back(std::nullopt);
            out.heads.push_back(std::nullopt);
            continue;
        }
        auto tc = point_at_arc(points, arcs, heads_all,
                               arcs[i] - lag);
        Pt t_centre = tc.first;
        double a = headings[i] * PI / 180.0;
        Pt hitch(points[i].first - OVERLAP * std::cos(a),
                 points[i].second - OVERLAP * std::sin(a));
        double dx = hitch.first - t_centre.first;
        double dy = hitch.second - t_centre.second;
        out.pts.push_back(t_centre);
        out.heads.push_back(std::atan2(dy, dx) * 180.0 / PI);
    }
    return out;
}

static double articulation(double tractor_head,
                           double trailer_head) {
    double d = std::fmod(std::fabs(tractor_head - trailer_head),
                         360.0);
    if (d > 180.0) d = 360.0 - d;
    return d;
}

struct ComboResult {
    bool ok;
    std::optional<int> first;
    double worst;
    std::optional<int> worst_step;
    std::optional<int> fo45;
    std::optional<double> fa45;
    std::optional<int> fo50;
    std::optional<double> fa50;
    std::optional<std::string> first_fail;
    int grass;
    int curb;
    std::optional<std::string> first_curb;
};

static ComboResult combo_check(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double trailer_len = TRAILER_LEN) {
    auto tf = trailer_follow(points, headings, trailer_len);
    ComboResult r;
    r.ok = false;
    r.worst = 0.0;
    r.grass = 0;
    r.curb = 0;
    for (size_t i = 0; i < tf.pts.size(); i++) {
        if (!tf.pts[i].has_value()) continue;
        Pt tp = *tf.pts[i];
        double th = *tf.heads[i];
        if (!r.first.has_value()) r.first = (int)i;
        double ang = articulation(headings[i], th);
        if (ang > r.worst) {
            r.worst = ang;
            r.worst_step = (int)i;
        }
        if (ang > ARTIC_OLD + 1e-9 && !r.fo45.has_value()) {
            r.fo45 = (int)i;
            r.fa45 = ang;
        }
        if (ang > ARTIC_LIMIT + 1e-9 && !r.fo50.has_value()) {
            r.fo50 = (int)i;
            r.fa50 = ang;
        }
        auto corners = rect_corners(tp.first, tp.second, th,
                                    trailer_len, TRAILER_WID);
        for (auto& c : corners) {
            int cx = (int)std::floor(c.first);
            int cy = (int)std::floor(c.second);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!r.first_fail.has_value())
                    r.first_fail =
                        "('trailer outside yard', (" +
                        std::to_string(i) + ", " + fmt_pt(c) +
                        "))";
                continue;
            }
            if (HARD.count({cx, cy})) {
                if (!r.first_fail.has_value())
                    r.first_fail =
                        "('trailer hard contact', (" +
                        std::to_string(i) + ", " + fmt_pt(c) +
                        ", " + fmt_cell({cx, cy}) + "))";
                continue;
            }
            if (point_blocked(c.first, c.second)) {
                r.grass += 1;
                if (!r.first_fail.has_value())
                    r.first_fail =
                        "('trailer grass', (" +
                        std::to_string(i) + ", " + fmt_pt(c) +
                        ", " + fmt_cell({cx, cy}) + "))";
            } else {
                double d = edge_distance(c.first, c.second);
                if (d >= -CURB_W - 1e-9) {
                    r.curb += 1;
                    if (!r.first_curb.has_value()) {
                        char buf[160];
                        std::snprintf(buf, sizeof(buf),
                                      "(%d, %s, %.2f)",
                                      (int)i,
                                      fmt_pt(c).c_str(), -d);
                        r.first_curb = buf;
                    }
                }
            }
        }
    }
    r.ok = !r.first_fail.has_value() && !r.fo50.has_value() &&
           r.curb == 0;
    return r;
}

struct CheckResult {
    bool ok;
    std::string msg;
};

static CheckResult check_route(
    const std::set<Cell>& blocked,
    const std::vector<Cell>& path, const Cell& start,
    const Cell& goal, int reported) {
    if (path.empty()) return {false, "no route to check"};
    if (path[0] != start)
        return {false, "starts at " + fmt_cell(path[0]) +
                           ", not " + fmt_cell(start)};
    if (path.back() != goal)
        return {false, "ends at " + fmt_cell(path.back()) +
                           ", not " + fmt_cell(goal)};
    int total = 0;
    for (size_t i = 1; i < path.size(); i++) {
        int px = path[i - 1].first, py = path[i - 1].second;
        int x = path[i].first, y = path[i].second;
        if (!(0 <= x && x < YARD_WIDTH &&
              0 <= y && y < YARD_HEIGHT))
            return {false, "step " + std::to_string(i) + " " +
                               fmt_cell(path[i]) + " is outside"};
        if (blocked.count(path[i]))
            return {false, "step " + std::to_string(i) + " " +
                               fmt_cell(path[i]) + " is blocked"};
        int dx = x - px, dy = y - py;
        if (std::abs(dx) > 1 || std::abs(dy) > 1)
            return {false, "step " + std::to_string(i) +
                               " jumps from " +
                               fmt_cell(path[i - 1]) + " to " +
                               fmt_cell(path[i]) +
                               " - not one cell"};
        total += get_distance(path[i - 1], path[i]);
    }
    if (total != reported)
        return {false, "total " + std::to_string(reported) +
                           ", measured " +
                           std::to_string(total)};
    return {true, "OK"};
}

static CheckResult check_continuous(
    const std::vector<Pt>& path, double reported_len,
    const Pt& start_pt, const Pt& end_pt) {
    if (path.empty()) return {false, "no route to check"};
    if (std::hypot(path[0].first - start_pt.first,
                   path[0].second - start_pt.second) > 0.01)
        return {false, "does not start at the start"};
    if (std::hypot(path.back().first - end_pt.first,
                   path.back().second - end_pt.second) > 0.01)
        return {false, "does not end at the goal"};
    for (size_t i = 1; i < path.size(); i++)
        if (!segment_free(path[i - 1], path[i]))
            return {false, "segment " + std::to_string(i) +
                               " is blocked"};
    double length = 0.0;
    for (size_t i = 1; i < path.size(); i++)
        length += std::hypot(path[i].first - path[i - 1].first,
                             path[i].second - path[i - 1].second);
    if (std::fabs(length - reported_len) > 0.01) {
        char buf[128];
        std::snprintf(buf, sizeof(buf),
                      "length %.2f, measured %.2f",
                      reported_len, length);
        return {false, buf};
    }
    return {true, "OK"};
}

static std::vector<Pt> arc_points(double cx, double cy,
                                  double r, double a0,
                                  double a1, double step = 1.0) {
    double turn = a1 - a0;
    double length = std::fabs(turn) * PI / 180.0 * r;
    long n = std::max(1L, py_round(length / step));
    std::vector<Pt> pts;
    for (long k = 1; k <= n; k++) {
        double a = (a0 + turn * (double)k / (double)n) * PI / 180.0;
        pts.push_back({cx + r * std::cos(a),
                       cy + r * std::sin(a)});
    }
    return pts;
}

static std::vector<Pt> straight_pts(double x0, double y0,
                                    double x1, double y1,
                                    double step = 1.0) {
    double dx = x1 - x0, dy = y1 - y0;
    double length = std::hypot(dx, dy);
    long n = std::max(1L, py_round(length / step));
    std::vector<Pt> pts;
    for (long k = 1; k <= n; k++)
        pts.push_back({x0 + dx * (double)k / (double)n,
                       y0 + dy * (double)k / (double)n});
    return pts;
}

static double preset_length(const std::vector<Pt>& path_pts) {
    double total = 0.0;
    for (size_t i = 1; i < path_pts.size(); i++)
        total += std::hypot(path_pts[i].first -
                                path_pts[i - 1].first,
                            path_pts[i].second -
                                path_pts[i - 1].second);
    return total;
}

// --- The comparison build (run2-comparison-nov13.py) ---

struct JudgeSummary {
    int steps;
    double length;
    int cost;
    double peak;
    std::optional<int> peak_step;
    int grass;
    int curb;
    bool checker;
    bool footprint;
    bool combo;
};

static void print_combo_line(const ComboResult& c) {
    std::printf("  combo: %s - peak articulation %.1f deg "
                "at step %d; trailer grass corners %d, curb "
                "contacts %d",
                c.ok ? "PASS" : "FAIL", c.worst,
                c.worst_step.value_or(-1), c.grass, c.curb);
    if (c.fo45.has_value())
        std::printf("; over 45 first at step %d (%.1f)",
                    *c.fo45, *c.fa45);
    if (c.fo50.has_value())
        std::printf("; over 50 first at step %d (%.1f)",
                    *c.fo50, *c.fa50);
    if (c.first_fail.has_value())
        std::printf("; first fail %s",
                    c.first_fail->c_str());
    std::printf("\n");
}

static void print_footprint_line(const FootprintResult& f) {
    std::printf("  tractor footprint: %s - grass corners "
                "%d, curb contacts %d",
                f.ok ? "PASS" : "FAIL", f.grass, f.curb);
    if (f.first_fail.has_value())
        std::printf(", first fail %s",
                    f.first_fail->c_str());
    if (f.first_curb.has_value())
        std::printf(", first curb %s",
                    f.first_curb->c_str());
    std::printf("\n");
}

static JudgeSummary judge_pts(const std::vector<Pt>& pts) {
    auto heads = headings_of(pts);
    double length = preset_length(pts);
    int cost = (int)py_round(10 * length);
    auto chk = check_continuous(pts, length, pts[0],
                                pts.back());
    auto f = footprint_check(pts, heads);
    auto t = turn_check(heads);
    auto d = fold_check(heads);
    auto c = combo_check(pts, heads);
    std::printf("  checker: %s - %s\n",
                chk.ok ? "PASS" : "FAIL", chk.msg.c_str());
    print_footprint_line(f);
    std::printf("  turn check: %s", t.ok ? "PASS" : "FAIL");
    if (t.bad.has_value())
        std::printf(" - (%d, %.6g)", t.bad->first,
                    t.bad->second);
    std::printf("\n");
    std::printf("  fold check: %s", d.ok ? "PASS" : "FAIL");
    if (d.bad.has_value())
        std::printf(" - (%d, %.6g)", d.bad->first,
                    d.bad->second);
    std::printf("\n");
    print_combo_line(c);
    return {(int)pts.size() - 1, length, cost, c.worst,
            c.worst_step, f.grass + c.grass,
            f.curb + c.curb, chk.ok, f.ok, c.ok};
}

static JudgeSummary judge_cells(const std::vector<Cell>& cells,
                                int cost) {
    std::vector<Pt> pts;
    for (auto& cl : cells)
        pts.push_back({cl.first + 0.5, cl.second + 0.5});
    auto heads = headings_of(pts);
    auto chk = check_route(BLOCKED, cells, cells[0],
                           cells.back(), cost);
    auto f = footprint_check(pts, heads);
    auto c = combo_check(pts, heads);
    std::printf("  checker: %s - %s\n",
                chk.ok ? "PASS" : "FAIL", chk.msg.c_str());
    print_footprint_line(f);
    print_combo_line(c);
    return {(int)cells.size() - 1, 0.0, cost, c.worst,
            c.worst_step, f.grass + c.grass,
            f.curb + c.curb, chk.ok, f.ok, c.ok};
}

// 2a. THE PRESET - his manoeuvre, Run 1's construction,
// re-anchored to START (92.5, 65.7) and STOP (67, 45)
struct PresetResult {
    std::vector<Pt> pts;
    std::map<std::string, std::pair<int, int>> ranges;
};

static PresetResult preset_points_run2() {
    double r = ARC_R;
    double straight = BEND_STRAIGHT;
    double bot_r = BOT_R;
    double north_r = NORTH_R;
    double y0 = START_PT.second;      // 65.7, the gate road
    double exit_x = 115.0;            // FT1: the bend's
                                      // south leg
    double c = std::cos(45.0 * PI / 180.0);
    double xb = exit_x - (r + straight * c);
    double a1x = xb + r * c, a1y = y0 - r + r * c;
    double sx = a1x + straight * c, sy = a1y - straight * c;
    double cx2 = sx - r * c, cy2 = sy - r * c;
    double west_y = STOP_PT.second - north_r;   // 35.0
    double bot_cx = exit_x - bot_r;             // 105.0
    double bot_cy = west_y + bot_r;             // 45.0
    double n_cx = STOP_PT.first + north_r;      // 77.0
    double n_cy = STOP_PT.second;               // 45.0

    std::vector<Pt> pts = {START_PT};
    std::map<std::string, std::pair<int, int>> ranges;
    auto add = [&](const std::vector<Pt>& more) {
        pts.insert(pts.end(), more.begin(), more.end());
    };
    ranges["road"] = {0, 0};
    add(straight_pts(pts.back().first, pts.back().second,
                     xb, y0));
    ranges["road"] = {0, (int)pts.size() - 1};
    int i0 = (int)pts.size() - 1;
    add(arc_points(xb, y0 - r, r, 90, 45));
    add(straight_pts(pts.back().first, pts.back().second,
                     sx, sy));
    add(arc_points(cx2, cy2, r, 45, 0));
    ranges["bend square"] = {i0, (int)pts.size() - 1};
    i0 = (int)pts.size() - 1;
    add(straight_pts(exit_x, cy2, exit_x, bot_cy));
    add(arc_points(bot_cx, bot_cy, bot_r, 0, -90));
    ranges["bottom arc"] = {i0 + 1, (int)pts.size() - 1};
    i0 = (int)pts.size() - 1;
    add(straight_pts(bot_cx, west_y, n_cx, west_y));
    add(arc_points(n_cx, n_cy, north_r, 270, 180));
    ranges["north turn"] = {i0 + 1, (int)pts.size() - 1};
    return {pts, ranges};
}

// exit-driver-loop's step helper, unchanged.
static Cell step_toward(const Cell& cur, const Cell& target) {
    int dx = target.first - cur.first;
    int dy = target.second - cur.second;
    int step_x = dx == 0 ? 0 : (dx > 0 ? 1 : -1);
    int step_y = dy == 0 ? 0 : (dy > 0 ? 1 : -1);
    return {cur.first + step_x, cur.second + step_y};
}

// --- The follower (Days 17-18 model), the exit
// file's code, unchanged ---
static const double SPEED = 1.0;
static const double STEER_LIMIT = 0.3;
static const int MAX_STEPS = 500;
static const double STOP_WITHIN = 0.6;
static const double PUSH = 0.2;

static double clamp_angle(double a) {
    while (a > PI) a -= 2 * PI;
    while (a <= -PI) a += 2 * PI;
    return a;
}

struct FollowMark {
    int step;
    Pt pos;
    double x, y, err;
    int plan_i;
};

static std::pair<int, double> nearest_waypoint(
    const std::vector<Pt>& plan, const Pt& pos, int start_i) {
    int best_i = start_i;
    std::optional<double> best_d;
    for (int i = start_i; i < (int)plan.size(); i++) {
        double d = std::hypot(plan[i].first - pos.first,
                              plan[i].second - pos.second);
        if (!best_d.has_value() || d < *best_d) {
            best_d = d;
            best_i = i;
        }
    }
    return {best_i, *best_d};
}

static std::pair<double, int> dist_to_plan(
    const std::vector<Pt>& plan, const Pt& pos, int start_i,
    int look_ahead) {
    auto nw = nearest_waypoint(plan, pos, start_i);
    int target_i = std::min(nw.first + look_ahead,
                            (int)plan.size() - 1);
    Pt t = plan[target_i];
    return {std::hypot(t.first - pos.first,
                       t.second - pos.second),
            target_i};
}

static double plan_heading(const std::vector<Pt>& plan,
                           int i) {
    int j = std::min(i + 1, (int)plan.size() - 1);
    return std::atan2(plan[j].second - plan[i].second,
                      plan[j].first - plan[i].first);
}

static double turn_toward(double heading, double target) {
    double diff = clamp_angle(target - heading);
    if (diff > STEER_LIMIT) diff = STEER_LIMIT;
    if (diff < -STEER_LIMIT) diff = -STEER_LIMIT;
    return clamp_angle(heading + diff);
}

struct FollowResult {
    std::vector<FollowMark> marks;
    bool reached;
};

static FollowResult follow(const std::vector<Pt>& points,
                           int look_ahead) {
    Pt pos = points[0];
    double heading = PI / 2;
    std::vector<FollowMark> marks;
    bool reached = false;
    for (int step = 0; step < MAX_STEPS; step++) {
        auto dtp = dist_to_plan(points, pos, 0, look_ahead);
        marks.push_back({step, pos, pos.first, pos.second,
                         dtp.first, dtp.second});
        Pt goal = points.back();
        if (std::hypot(goal.first - pos.first,
                       goal.second - pos.second) <= STOP_WITHIN) {
            reached = true;
            break;
        }
        int eff_la = look_ahead;
        auto nw = nearest_waypoint(points, pos, 0);
        int ni = nw.first;
        if (ni + look_ahead < (int)points.size()) {
            double turn = std::fabs(clamp_angle(
                plan_heading(points, ni + look_ahead) -
                plan_heading(points, ni)));
            if (turn > 0.15)
                eff_la = std::max(1, look_ahead / 2);
        }
        auto dtp2 = dist_to_plan(points, pos, 0, eff_la);
        Pt target = points[dtp2.second];
        double want = std::atan2(target.second - pos.second,
                                 target.first - pos.first);
        heading = turn_toward(heading, want);
        pos = {pos.first + SPEED * std::cos(heading),
               pos.second + SPEED * std::sin(heading) + PUSH};
    }
    return {marks, reached};
}

static CheckResult check_tracking(
    const std::vector<FollowMark>& marks) {
    if (marks.empty()) return {false, "no marks to check"};
    double worst = marks[0].err, total = 0;
    for (auto& m : marks) {
        worst = std::max(worst, m.err);
        total += m.err;
    }
    double avg = total / (double)marks.size();
    for (size_t i = 1; i < marks.size(); i++) {
        double jump = std::hypot(marks[i].x - marks[i - 1].x,
                                 marks[i].y - marks[i - 1].y);
        if (jump > 1.5) {
            char buf[128];
            std::snprintf(buf, sizeof(buf),
                          "step %d jumps %.2f m - the "
                          "follower teleported",
                          (int)i, jump);
            return {false, buf};
        }
    }
    double worst2 = marks[0].err, total2 = 0;
    for (auto& m : marks) {
        worst2 = std::max(worst2, m.err);
        total2 += m.err;
    }
    double avg2 = total2 / (double)marks.size();
    if (std::fabs(worst - worst2) > 1e-9 ||
        std::fabs(avg - avg2) > 1e-9)
        return {false, "the re-added totals do not match"};
    char buf[160];
    std::snprintf(buf, sizeof(buf),
                  "worst error %.2f m and average %.2f m "
                  "re-measure the same",
                  worst, avg);
    return {true, buf};
}

static CheckResult check_pavement(
    const std::vector<FollowMark>& marks) {
    std::optional<std::pair<FollowMark, double>> worst;
    for (auto& m : marks) {
        double d = edge_distance(m.x, m.y);
        if (!worst.has_value() || d > worst->second)
            worst = {m, d};
    }
    if (!worst.has_value())
        return {false, "no marks to check"};
    auto m = worst->first;
    double d = worst->second;
    char buf[160];
    if (d > 0) {
        std::snprintf(buf, sizeof(buf),
                      "step %d sits %.2f m into the grass",
                      m.step, d);
        return {false, buf};
    }
    std::snprintf(buf, sizeof(buf),
                  "closest approach to the grass: %.2f m "
                  "(step %d)",
                  -d, m.step);
    return {true, buf};
}

int main() {
    build_map();

    // 2a. THE PRESET
    std::printf("============================================================\n");
    std::printf("RUN 2 - 2a. THE PRESET (his manoeuvre)\n");
    auto preset = preset_points_run2();
    auto preset_pts = preset.pts;
    auto res = judge_pts(preset_pts);
    std::printf("  PRESET: %d steps, %.2f m, cost %d, peak "
                "%.1f deg, grass %d, curb %d\n",
                res.steps, res.length, res.cost, res.peak,
                res.grass, res.curb);
    auto pheads = headings_of(preset_pts);
    auto ptf = trailer_follow(preset_pts, pheads);
    std::vector<std::optional<double>> arts;
    for (size_t i = 0; i < ptf.pts.size(); i++) {
        if (!ptf.pts[i].has_value())
            arts.push_back(std::nullopt);
        else
            arts.push_back(
                articulation(pheads[i], *ptf.heads[i]));
    }
    const char* part_order[4] = {"road", "bend square",
                                 "bottom arc", "north turn"};
    for (const char* part : part_order) {
        auto rg = preset.ranges.at(part);
        std::optional<std::pair<double, int>> best;
        for (int i = rg.first; i <= rg.second; i++) {
            if (i < (int)arts.size() &&
                arts[i].has_value()) {
                // Python: max over (value, index)
                // tuples - on an exact tie the LARGER
                // index wins.
                if (!best.has_value() ||
                    arts[i].value() > best->first ||
                    (arts[i].value() == best->first &&
                     i > best->second))
                    best = {arts[i].value(), i};
            }
        }
        if (best.has_value())
            std::printf("  peak at the %s: %.1f deg "
                        "(step %d)\n",
                        part, best->first, best->second);
    }

    // 2a (cont). THE BACK-UP: STOP -> B7
    std::printf("============================================================\n");
    std::printf("RUN 2 - 2a. THE BACK-UP, STOP -> B7\n");
    std::vector<Pt> bk_pts = {STOP_PT};
    {
        auto more = straight_pts(STOP_PT.first, STOP_PT.second,
                                 B7_PT.first, B7_PT.second);
        bk_pts.insert(bk_pts.end(), more.begin(), more.end());
    }
    double bk_len = preset_length(bk_pts);
    int bk_cost = (int)py_round(10 * bk_len);
    std::printf("  continuous: %d steps, %.2f m, cost %d\n",
                (int)bk_pts.size() - 1, bk_len, bk_cost);
    int split = -1;
    double acc = 0.0;
    for (size_t i = 1; i < bk_pts.size(); i++) {
        acc += std::hypot(bk_pts[i].first - bk_pts[i - 1].first,
                          bk_pts[i].second -
                              bk_pts[i - 1].second);
        if (acc >= bk_len - 17.0) {
            split = (int)i;
            break;
        }
    }
    std::vector<Pt> lu_pts(bk_pts.begin(),
                           bk_pts.begin() + split + 1);
    double face_head =
        std::atan2(STOP_PT.second - B7_PT.second,
                   STOP_PT.first - B7_PT.first) * 180.0 / PI;
    std::vector<Pt> rev_pts(lu_pts.rbegin(), lu_pts.rend());
    std::vector<double> rev_heads(rev_pts.size(), face_head);
    auto bf = footprint_check(rev_pts, rev_heads);
    auto bc = combo_check(rev_pts, rev_heads);
    std::printf("  line-up portion (first %.1f m of the "
                "reverse): footprint %s (grass %d, curb %d",
                preset_length(lu_pts),
                bf.ok ? "PASS" : "FAIL", bf.grass, bf.curb);
    if (bf.first_fail.has_value())
        std::printf(", first fail %s",
                    bf.first_fail->c_str());
    std::printf("); combo %s - peak %.1f deg, trailer "
                "grass %d, curb %d",
                bc.ok ? "PASS" : "FAIL", bc.worst, bc.grass,
                bc.curb);
    if (bc.first_fail.has_value())
        std::printf(", first fail %s",
                    bc.first_fail->c_str());
    std::printf("\n");
    std::vector<Cell> bk_cells = {STOP_CELL};
    while (bk_cells.back() != B7)
        bk_cells.push_back(step_toward(bk_cells.back(), B7));
    int bk_grid_cost = price_path(bk_cells);
    auto ok_bk = check_route(BLOCKED, bk_cells, STOP_CELL, B7,
                             bk_grid_cost);
    std::printf("  grid: %d steps, cost %d; checker: %s - "
                "%s\n",
                (int)bk_cells.size() - 1, bk_grid_cost,
                ok_bk.ok ? "PASS" : "FAIL", ok_bk.msg.c_str());

    // 2b. A* cheapest, START -> STOP
    std::printf("============================================================\n");
    std::printf("RUN 2 - 2b. A* START -> STOP\n");
    auto astar = astar_paved(BLOCKED, START, STOP_CELL);
    if (!astar.found) {
        std::printf("  A*: NO PATH on the corrected map\n");
    } else {
        std::printf("  A* found %d steps, cost %d\n",
                    (int)astar.path.size() - 1, astar.cost);
        judge_cells(astar.path, astar.cost);
    }

    // 2c. THE EXIT LOOP
    std::printf("============================================================\n");
    std::printf("RUN 2 - 2c. THE EXIT LOOP\n");
    const std::vector<Cell> LOOP_WAYPOINTS = {
        {63, 1}, {63, 12}, {66, 23}, {128, 25}, {130, 44},
        {120, 58}, {95, 66}};
    const Cell LOOP_END = LOOP_WAYPOINTS.back();
    const char* LEG_NAMES[6] = {
        "pull out of the bay", "pull out of the bay",
        "north-east up the apron", "up the east side",
        "turn onto the gate road", "west along the gate road"};
    std::vector<Cell> loop_cells = {LOOP_WAYPOINTS[0]};
    std::vector<std::pair<std::string, std::pair<int, int>>>
        loop_parts;
    for (size_t i = 1; i < LOOP_WAYPOINTS.size(); i++) {
        int start_i = (int)loop_cells.size() - 1;
        while (loop_cells.back() != LOOP_WAYPOINTS[i])
            loop_cells.push_back(
                step_toward(loop_cells.back(),
                            LOOP_WAYPOINTS[i]));
        loop_parts.push_back(
            {LEG_NAMES[i - 1],
             {start_i, (int)loop_cells.size() - 1}});
    }
    int loop_cost = price_path(loop_cells);
    std::printf("LOOP (his exit): %d steps, cost %d\n",
                (int)loop_cells.size() - 1, loop_cost);
    for (auto& part : loop_parts)
        std::printf("  %s: steps %d-%d\n",
                    part.first.c_str(), part.second.first,
                    part.second.second);
    judge_cells(loop_cells, loop_cost);

    auto exit_astar = astar_paved(BLOCKED, B7, LOOP_END);
    if (!exit_astar.found) {
        std::printf("  A* B7 -> gate: NO PATH\n");
    } else {
        std::printf("  A* B7 -> gate: %d steps, cost %d\n",
                    (int)exit_astar.path.size() - 1,
                    exit_astar.cost);
        auto ok_ex = check_route(BLOCKED, exit_astar.path, B7,
                                 LOOP_END, exit_astar.cost);
        std::printf("  A* exit checker: %s - %s\n",
                    ok_ex.ok ? "PASS" : "FAIL",
                    ok_ex.msg.c_str());
        std::printf("  the loop takes %d more steps and %d "
                    "more cost than A*\n",
                    ((int)loop_cells.size() - 1) -
                        ((int)exit_astar.path.size() - 1),
                    loop_cost - exit_astar.cost);
    }

    // The follower on the exit loop, look-ahead 2
    std::vector<Pt> plan_pts;
    for (auto& cl : loop_cells)
        plan_pts.push_back({cl.first + 0.5, cl.second + 0.5});
    auto fol = follow(plan_pts, 2);
    auto& marks = fol.marks;
    const FollowMark* worst_mark = &marks[0];
    for (auto& m : marks)
        if (m.err > worst_mark->err) worst_mark = &m;
    auto part_of = [&](int plan_i) -> std::string {
        for (auto& part : loop_parts)
            if (part.second.first <= plan_i &&
                plan_i <= part.second.second)
                return part.first;
        return loop_parts.back().first;
    };
    Pt goal_pt = plan_pts.back();
    double final_err =
        std::hypot(goal_pt.first - marks.back().x,
                   goal_pt.second - marks.back().y);
    std::printf("FOLLOWER on the exit loop, look-ahead 2: "
                "took %d steps\n",
                (int)marks.size());
    std::printf("  biggest error %.2f m at step %d, on the "
                "%s\n",
                worst_mark->err, worst_mark->step,
                part_of(worst_mark->plan_i).c_str());
    std::printf("  reached the gate: %s; final error %.2f "
                "m\n",
                fol.reached ? "YES" : "NO", final_err);
    auto ok_t = check_tracking(marks);
    std::printf("  tracking checker: %s - %s\n",
                ok_t.ok ? "PASS" : "FAIL", ok_t.msg.c_str());
    auto ok_p = check_pavement(marks);
    std::printf("  pavement checker: %s - %s\n",
                ok_p.ok ? "PASS" : "FAIL", ok_p.msg.c_str());
    return 0;
}
