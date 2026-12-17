// checker-evaluator.cpp - FROBI combo path CHECKER /
// EVALUATOR, ported to C++17 from the Python builds:
//   frobi-map-run2.py          (the Run 2 map + the
//                               checker machinery)
//   run2-tuned-preset-nov13.py (the tuned preset -
//                               trial 217 - and its
//                               true-geometry judge)
// FAITHFUL PORT, not a redesign: same constants,
// same cell sets, same judges, same numbers. The
// matplotlib pictures are NOT ported (they stay
// with the Python twin).
//
// What the checker does (plain words, as the
// project states it): the checker is a second pair
// of eyes. It does not trust the planner, the
// preset, or the report. It re-adds everything
// itself - full tractor + trailer footprint
// rectangles at every step, the articulation (fold)
// angle, grass and curb/fence contacts, clearance
// margins - and says PASS or FAIL with the reason
// named.
//
// Standing rules (his, carried over unchanged):
// - articulation is judged against the 50-degree
//   line (ARTIC_LIMIT); report the peak AS
//   MEASURED - fold alone never fails a low-speed
//   yard path below the line, and both the old 45
//   and the working 50 stay visible.
// - grass and curb are the HARD lines.
// - fence clearance is judged against the TRUE
//   straight fence line from the v6 template
//   (Nov 13, 16:47 ruling); fence-RASTER cell
//   contacts are counted and named, not violations.
//
// Combo geometry: tractor 6 x 2.6 m, trailer
// 16.15 m (53 ft), overlap 1.5 m, combo 20.65 m.
//

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <optional>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

namespace {

const double PI = std::acos(-1.0);

double radians(double d) { return d * PI / 180.0; }
double degrees(double r) { return r * 180.0 / PI; }

// Python's round(): half-to-even. Used wherever the
// Python rounds a count or a total (arc / straight
// point counts, the preset cost).
long py_round(double x) {
    double f = std::floor(x);
    double frac = x - f;
    long base = (long)f;
    if (frac > 0.5) return base + 1;
    if (frac < 0.5) return base;
    return (base % 2 == 0) ? base : base + 1;  // tie
}

struct Pt {
    double x, y;
};

// --- Run 1 constants, unchanged (Run 2 map) -------
const int YARD_WIDTH = 226;
const int YARD_HEIGHT = 95;   // the corrected north
                              // edge needs the taller
                              // frame
const Pt START_PT{92.5, 65.7};
const Pt GATE_PT{96.0, 67.0};
const int STOP_CELL_X = 67, STOP_CELL_Y = 45;
const Pt STOP_PT{67.0, 45.0};
const int B7_X = 63, B7_Y = 1;
const Pt B7_PT{63.0, 1.0};
const double TRACTOR_LEN = 6.0;
const double TRACTOR_WID = 2.6;
const double OVERLAP = 1.5;   // trailer front onto
                              // the tractor
const double TRAILER_LEN = 16.15;
const double TRAILER_WID = 2.6;
const double COMBO_LEN = 20.65;  // 6 + 16.15 - 1.5
const double ARTIC_LIMIT = 50.0; // the working
                                 // limit, his call
const double ARTIC_OLD = 45.0;   // the old limit,
                                 // kept visible
const double BOT_R = 10.0;       // bottom arc radius
const double NORTH_R = 10.0;     // north turn radius
const double CURB_W = 0.15;      // curb width, m

// --- Corrected-yard geometry ----------------------
const Pt FENCE_A{24.0, 79.0};    // fence / lot edge,
const Pt FENCE_B{155.0, 51.0};   // y = 84 - 0.21x
const Pt GATE_FOOT{95.1, 64.0};  // the fence ends
                                 // here
const Pt FACE_A{30.0, 0.0};      // dock face, west
const Pt FACE_B{104.0, 6.0};     // dock face, north
const std::vector<Pt> LOT_POLY = {
    {24.0, 79.0}, {155.0, 51.0}, {170.0, 48.0},
    {165.0, 32.0}, {134.0, 18.0}, {104.0, 6.0},
    {30.0, 0.0}, {10.0, 2.0}, {8.0, 22.0}};
const Pt ISLAND_C{91.0, 57.8};   // the oval, his v6
const double ISLAND_A = 10.0;    // semi-axis (20)
const double ISLAND_B = 5.0;     // semi-axis (10)
const double PATCH[4] = {133.0, 21.0, 147.0, 31.0};
const Pt PC_CENTRE{95.0, 49.0};

Pt unit_vec(double dx, double dy) {
    double n = std::hypot(dx, dy);
    return {dx / n, dy / n};
}

// Face direction (east along the bays) and normal
const Pt FACE_DIR = unit_vec(FACE_B.x - FACE_A.x,
                             FACE_B.y - FACE_A.y);
const Pt FACE_N{-FACE_DIR.y, FACE_DIR.x};  // north
// Fence direction (west to east) and north normal
const Pt FENCE_DIR = unit_vec(FENCE_B.x - FENCE_A.x,
                              FENCE_B.y - FENCE_A.y);
const Pt FENCE_N{-FENCE_DIR.y, FENCE_DIR.x};

// --- cell sets ------------------------------------
using CellSet = std::unordered_set<int>;
int cell_id(int gx, int gy) { return gx + gy * YARD_WIDTH; }
bool in_set(const CellSet& s, int gx, int gy) {
    if (gx < 0 || gx >= YARD_WIDTH || gy < 0 ||
        gy >= YARD_HEIGHT)
        return false;
    return s.count(cell_id(gx, gy)) != 0;
}

bool in_poly(double x, double y,
             const std::vector<Pt>& poly) {
    // Ray casting: is the point inside the polygon?
    bool inside = false;
    int n = (int)poly.size();
    for (int i = 0; i < n; i++) {
        double x1 = poly[i].x, y1 = poly[i].y;
        double x2 = poly[(i + 1) % n].x;
        double y2 = poly[(i + 1) % n].y;
        if ((y1 > y) != (y2 > y)) {
            double xin = x1 + (y - y1) * (x2 - x1) /
                              (y2 - y1);
            if (x < xin) inside = !inside;
        }
    }
    return inside;
}

double seg_dist(double px, double py, double ax,
                double ay, double bx, double by) {
    // Distance from a point to a segment.
    double dx = bx - ax, dy = by - ay;
    double length2 = dx * dx + dy * dy;
    if (length2 == 0) return std::hypot(px - ax,
                                        py - ay);
    double t = ((px - ax) * dx + (py - ay) * dy) /
               length2;
    t = std::max(0.0, std::min(1.0, t));
    return std::hypot(px - (ax + t * dx),
                      py - (ay + t * dy));
}

CellSet rect_cells(double cx, double cy, double ux,
                   double uy, double hl, double hw) {
    // Cells whose centres fall in a rotated
    // rectangle: centre (cx, cy), axis (ux, uy),
    // half-length hl, half-width hw.
    CellSet cells;
    double r = hl + hw + 1.0;
    // Python range(int(a), int(b)+1): int()
    // truncates toward zero - same as the cast.
    for (int gx = (int)(cx - r);
         gx <= (int)(cx + r); gx++)
        for (int gy = (int)(cy - r);
             gy <= (int)(cy + r); gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - cx) * ux +
                        (py - cy) * uy;
            double dv = (px - cx) * (-uy) +
                        (py - cy) * ux;
            if (std::abs(du) <= hl &&
                std::abs(dv) <= hw)
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

Pt face_point(double face_x) {
    double t = (face_x - FACE_A.x) /
               (FACE_B.x - FACE_A.x);
    return {FACE_A.x + t * (FACE_B.x - FACE_A.x),
            FACE_A.y + t * (FACE_B.y - FACE_A.y)};
}

CellSet lot_cells() {
    CellSet cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++)
            if (in_poly(gx + 0.5, gy + 0.5, LOT_POLY))
                cells.insert(cell_id(gx, gy));
    return cells;
}

CellSet band_cells() {
    // The road band north of the fence line: 7.0 m
    // wide west of the gate foot, the 8.2 m entrance
    // corridor east of it (his 27 ft).
    CellSet cells;
    double ax = FENCE_A.x, ay = FENCE_A.y;
    double bx = FENCE_B.x, by = FENCE_B.y;
    double dx = bx - ax, dy = by - ay;
    double length2 = dx * dx + dy * dy;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double t = ((px - ax) * dx +
                        (py - ay) * dy) / length2;
            if (t < 0.0 || t > 1.0) continue;
            double dist = (px - ax) * FENCE_N.x +
                          (py - ay) * FENCE_N.y;
            double width = (ax + t * dx) <
                                   GATE_FOOT.x
                               ? 7.0
                               : 8.2;
            if (0.0 <= dist && dist <= width)
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

CellSet island_cells() {
    // The grass island: the oval at (91.0, 57.8),
    // 20 x 10 m, long axis parallel to the fence.
    CellSet cells;
    double ux = FENCE_DIR.x, uy = FENCE_DIR.y;
    double vx = -uy, vy = ux;
    double cx = ISLAND_C.x, cy = ISLAND_C.y;
    for (int gx = (int)(cx - 13);
         gx <= (int)(cx + 13); gx++)
        for (int gy = (int)(cy - 13);
             gy <= (int)(cy + 13); gy++) {
            double px = gx + 0.5 - cx;
            double py = gy + 0.5 - cy;
            double du = px * ux + py * uy;
            double dv = px * vx + py * vy;
            double a = du / ISLAND_A;
            double b = dv / ISLAND_B;
            if (a * a + b * b <= 1.0)
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

CellSet patch_cells() {
    CellSet cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            if (PATCH[0] <= px && px <= PATCH[2] &&
                PATCH[1] <= py && py <= PATCH[3])
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

CellSet building_cells() {
    // The warehouse: south of the dock face line,
    // minus the B7 bay notch (face-x 61-65, up to
    // 2.5 m south of the face).
    CellSet cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - FACE_A.x) * FACE_DIR.x +
                        (py - FACE_A.y) * FACE_DIR.y;
            double dv = (px - FACE_A.x) * FACE_N.x +
                        (py - FACE_A.y) * FACE_N.y;
            if (dv >= 0.0) continue;  // north of face
            if (du < -2.0) continue;  // west corner
            double face_x = FACE_A.x + du;
            if (61.0 <= face_x && face_x <= 65.0 &&
                dv >= -2.5)
                continue;             // B7 notch
            cells.insert(cell_id(gx, gy));
        }
    return cells;
}

std::vector<std::pair<double, CellSet>>
docked_trailer_cells() {
    // The five docked trailers east of B7.
    std::vector<std::pair<double, CellSet>> out;
    const double fxs[5] = {75.6, 83.2, 90.6, 97.5,
                           103.5};
    for (double fx : fxs) {
        Pt b = face_point(fx);
        double cx = b.x + FACE_N.x * (TRAILER_LEN /
                                      2.0);
        double cy = b.y + FACE_N.y * (TRAILER_LEN /
                                      2.0);
        out.push_back({fx, rect_cells(cx, cy,
                                      FACE_N.x,
                                      FACE_N.y,
                                      TRAILER_LEN / 2.0,
                                      TRAILER_WID /
                                          2.0)});
    }
    return out;
}

CellSet staging_cells() {
    // The east staging row: centres (155, 38/42/46).
    CellSet cells;
    const double cys[3] = {38.0, 42.0, 46.0};
    for (double cy : cys) {
        CellSet c = rect_cells(155.0, cy, FACE_DIR.x,
                               FACE_DIR.y,
                               TRAILER_LEN / 2.0,
                               TRAILER_WID / 2.0);
        cells.insert(c.begin(), c.end());
    }
    return cells;
}

CellSet dropped_cells() {
    // The dropped-trailer row at the west end.
    CellSet cells;
    const double cs[5][2] = {{13, 15}, {19, 12},
                             {23, 13}, {27, 8},
                             {29, 11}};
    for (auto& c : cs) {
        CellSet s = rect_cells(c[0], c[1], 0.0, 1.0,
                               TRAILER_LEN / 2.0,
                               TRAILER_WID / 2.0);
        cells.insert(s.begin(), s.end());
    }
    return cells;
}

CellSet trailer_cells() {
    CellSet cells;
    for (auto& pr : docked_trailer_cells())
        cells.insert(pr.second.begin(),
                     pr.second.end());
    CellSet st = staging_cells();
    cells.insert(st.begin(), st.end());
    CellSet dr = dropped_cells();
    cells.insert(dr.begin(), dr.end());
    return cells;
}

CellSet pc_parked() {
    // PC parked: the 20.65 m combo at (95, 49).
    return rect_cells(PC_CENTRE.x, PC_CENTRE.y,
                      FACE_DIR.x, FACE_DIR.y,
                      COMBO_LEN / 2.0,
                      TRAILER_WID / 2.0);
}

CellSet fence_cells() {
    // The fence as a wall: the west segment to the
    // gate foot (mouth open within 4 m of the gate
    // foot), and the jog line stepped up 8.2 m.
    CellSet cells;
    const double mouth = 4.0;
    double gx0 = GATE_FOOT.x, gy0 = GATE_FOOT.y;
    double jx0 = gx0 + FENCE_N.x * 8.2;
    double jy0 = gy0 + FENCE_N.y * 8.2;
    double jx1 = FENCE_B.x + FENCE_N.x * 8.2;
    double jy1 = FENCE_B.y + FENCE_N.y * 8.2;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double d_west = seg_dist(px, py,
                                     FENCE_A.x,
                                     FENCE_A.y, gx0,
                                     gy0);
            double d_gate = std::hypot(px - gx0,
                                       py - gy0);
            if (d_west <= 0.55 && d_gate > mouth) {
                cells.insert(cell_id(gx, gy));
                continue;
            }
            double d_jog = seg_dist(px, py, jx0, jy0,
                                    jx1, jy1);
            double d_hook = seg_dist(px, py, jx1, jy1,
                                     FENCE_B.x,
                                     FENCE_B.y);
            if (d_jog <= 0.55 || d_hook <= 0.55)
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

CellSet bay_cells() {
    // The B7 bay notch added to the pavement.
    CellSet cells;
    for (int gx = 0; gx < YARD_WIDTH; gx++)
        for (int gy = 0; gy < YARD_HEIGHT; gy++) {
            double px = gx + 0.5, py = gy + 0.5;
            double du = (px - FACE_A.x) * FACE_DIR.x +
                        (py - FACE_A.y) * FACE_DIR.y;
            double dv = (px - FACE_A.x) * FACE_N.x +
                        (py - FACE_A.y) * FACE_N.y;
            double face_x = FACE_A.x + du;
            if (61.0 <= face_x && face_x <= 65.0 &&
                -2.5 <= dv && dv <= 0.0)
                cells.insert(cell_id(gx, gy));
        }
    return cells;
}

CellSet LOT, BAND, ISLAND, PATCHC, BUILDING,
    TRAILERS, PC, FENCE, BAY;
CellSet PAVEMENT, HARD, BLOCKED, GRASS;

void build_map() {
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
    // blocked: everything not pavement, plus the
    // measured grass, plus every hard obstacle.
    for (int gy = 0; gy < YARD_HEIGHT; gy++)
        for (int gx = 0; gx < YARD_WIDTH; gx++)
            if (!in_set(PAVEMENT, gx, gy))
                BLOCKED.insert(cell_id(gx, gy));
    BLOCKED.insert(ISLAND.begin(), ISLAND.end());
    BLOCKED.insert(PATCHC.begin(), PATCHC.end());
    BLOCKED.insert(HARD.begin(), HARD.end());
    BLOCKED.erase(cell_id(B7_X, B7_Y));  // B7 open
    GRASS = BLOCKED;
    for (int id : HARD) GRASS.erase(id);
}

// --- Run 1 machinery, copied faithfully -----------

bool point_blocked(double x, double y) {
    // The cell the point sits in; True if blocked
    // or outside the yard.
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH && 0 <= cy &&
          cy < YARD_HEIGHT))
        return true;
    return in_set(BLOCKED, cx, cy);
}

bool segment_free(Pt a, Pt b) {
    // Walks the segment in 0.1 steps; every sample
    // must sit on pavement.
    double dx = b.x - a.x, dy = b.y - a.y;
    double dist = std::hypot(dx, dy);
    int steps = std::max(1, (int)(dist / 0.1) + 1);
    for (int i = 0; i <= steps; i++) {
        double t = (double)i / steps;
        if (point_blocked(a.x + dx * t,
                          a.y + dy * t))
            return false;
    }
    return true;
}

std::vector<double> headings_of(
    const std::vector<Pt>& path) {
    // The heading into each point, degrees - east
    // is 0, north is 90. The first point takes the
    // first step's heading.
    std::vector<double> heads;
    for (size_t i = 1; i < path.size(); i++) {
        double dx = path[i].x - path[i - 1].x;
        double dy = path[i].y - path[i - 1].y;
        heads.push_back(degrees(std::atan2(dy, dx)));
    }
    if (heads.empty()) return heads;
    std::vector<double> out{heads[0]};
    out.insert(out.end(), heads.begin(), heads.end());
    return out;
}

std::vector<Pt> rect_corners(double cx, double cy,
                             double heading_deg,
                             double length,
                             double width) {
    // The four corners of a rectangle, pulled 0.05
    // toward the centre.
    double a = radians(heading_deg);
    double ux = std::cos(a), uy = std::sin(a);
    double px = -uy, py = ux;
    double hl = length / 2.0, hw = width / 2.0;
    std::vector<Pt> corners;
    for (int s1 : {1, -1})
        for (int s2 : {1, -1}) {
            double ox = s1 * hl * ux + s2 * hw * px;
            double oy = s1 * hl * uy + s2 * hw * py;
            corners.push_back({cx + ox * 0.975,
                               cy + oy * 0.975});
        }
    return corners;
}

double rect_dist(double px, double py, double s_x,
                 double s_y, double e_x, double e_y) {
    // Distance from a point to an axis rectangle -
    // 0 if inside.
    double dx = std::max({s_x - px, 0.0, px - e_x});
    double dy = std::max({s_y - py, 0.0, py - e_y});
    return std::hypot(dx, dy);
}

double edge_distance(double x, double y) {
    // Signed distance to the nearest grass edge.
    // Positive: on grass. Negative: on pavement,
    // that far from it.
    int cx = (int)std::floor(x);
    int cy = (int)std::floor(y);
    if (!(0 <= cx && cx < YARD_WIDTH && 0 <= cy &&
          cy < YARD_HEIGHT))
        return 99.0;
    bool on_grass = in_set(GRASS, cx, cy);
    for (int span : {1, 2, 3}) {
        std::optional<double> best;
        for (int gy = cy - span; gy <= cy + span;
             gy++)
            for (int gx = cx - span; gx <= cx + span;
                 gx++) {
                if (!(0 <= gx && gx < YARD_WIDTH &&
                      0 <= gy && gy < YARD_HEIGHT))
                    continue;
                if (in_set(GRASS, gx, gy) == on_grass)
                    continue;
                double d = rect_dist(x, y, gx, gy,
                                     gx + 1, gy + 1);
                if (!best || d < *best) best = d;
            }
        if (best) return on_grass ? *best : -*best;
    }
    return on_grass ? 99.0 : -99.0;
}

struct FailInfo {
    int step = -1;
    Pt corner{0, 0};
    std::string what;   // "outside the yard" /
                        // "grass" / hard cell note
    int cell_x = 0, cell_y = 0;
    bool has_cell = false;
};

struct FootResult {
    bool ok = false;
    std::optional<int> first;
    std::optional<FailInfo> first_fail;
    int grass = 0;
    std::optional<int> worst_step;
    int worst_count = 0;
    int curb = 0;
    // first curb: (step, corner, depth rounded 2dp)
    std::optional<std::pair<int, double>> first_curb;
};

FootResult footprint_check(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double length = TRACTOR_LEN,
    double width = TRACTOR_WID) {
    // Checks every rectangle corner. STRICT: every
    // corner must sit on pavement; a corner within
    // one curb width of the edge rides the curb.
    FootResult R;
    for (size_t i = 0; i < points.size(); i++) {
        auto corners = rect_corners(points[i].x,
                                    points[i].y,
                                    headings[i],
                                    length, width);
        if (!R.first) R.first = (int)i;
        int step_grass = 0;
        for (auto& c : corners) {
            int cx = (int)std::floor(c.x);
            int cy = (int)std::floor(c.y);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!R.first_fail)
                    R.first_fail = FailInfo{
                        (int)i, c, "outside the yard",
                        0, 0, false};
                continue;
            }
            if (in_set(HARD, cx, cy)) {
                if (!R.first_fail)
                    R.first_fail = FailInfo{(int)i, c,
                                            "hard", cx,
                                            cy, true};
                continue;
            }
            if (point_blocked(c.x, c.y)) {
                step_grass += 1;
                if (!R.first_fail)
                    R.first_fail = FailInfo{(int)i, c,
                                            "grass",
                                            0, 0,
                                            false};
            } else {
                double d = edge_distance(c.x, c.y);
                if (d >= -CURB_W - 1e-9) {
                    R.curb += 1;
                    if (!R.first_curb)
                        R.first_curb = {
                            (int)i,
                            py_round(-d * 100.0) /
                                100.0};
                }
            }
        }
        R.grass += step_grass;
        if (step_grass > R.worst_count) {
            R.worst_count = step_grass;
            R.worst_step = (int)i;
        }
    }
    R.ok = !R.first_fail && R.curb == 0;
    return R;
}

double wrap_deg(double d) {
    while (d > 180) d -= 360;
    while (d <= -180) d += 360;
    return d;
}

std::pair<bool, std::optional<std::pair<int, double>>>
turn_check(const std::vector<double>& headings) {
    // No heading changes by more than 45 degrees
    // in one step.
    for (size_t i = 1; i < headings.size(); i++) {
        double jump = wrap_deg(headings[i] -
                               headings[i - 1]);
        if (std::abs(jump) > 45.0 + 1e-9)
            return {false, std::make_pair((int)i,
                                          jump)};
    }
    return {true, std::nullopt};
}

std::pair<bool, std::optional<std::pair<int, double>>>
fold_check(const std::vector<double>& headings,
           double limit = 90.0, int window = 5) {
    // Heading change summed over every window of
    // 5 steps; 90 degrees inside 5 steps is a fold.
    std::vector<double> changes;
    for (size_t i = 1; i < headings.size(); i++)
        changes.push_back(
            std::abs(wrap_deg(headings[i] -
                              headings[i - 1])));
    int n = (int)changes.size();
    for (int w = 0; w < std::max(0, n - window + 1);
         w++) {
        double total = 0;
        for (int k = 0; k < window; k++)
            total += changes[w + k];
        if (total >= limit - 1e-9)
            return {false,
                    std::make_pair(w + 1, total)};
    }
    return {true, std::nullopt};
}

std::vector<double> arc_lengths(
    const std::vector<Pt>& points) {
    std::vector<double> out{0.0};
    for (size_t i = 1; i < points.size(); i++)
        out.push_back(out.back() +
                      std::hypot(points[i].x -
                                     points[i - 1].x,
                                 points[i].y -
                                     points[i - 1].y));
    return out;
}

std::pair<Pt, double> point_at_arc(
    const std::vector<Pt>& points,
    const std::vector<double>& arcs, double s) {
    // The point that far along the route, and its
    // heading.
    if (s <= 0)
        return {points[0], headings_of(points)[0]};
    for (size_t i = 1; i < points.size(); i++) {
        if (arcs[i] >= s) {
            double seg_len = arcs[i] - arcs[i - 1];
            double t = seg_len == 0
                           ? 0.0
                           : (s - arcs[i - 1]) /
                                 seg_len;
            double x = points[i - 1].x +
                       (points[i].x -
                        points[i - 1].x) * t;
            double y = points[i - 1].y +
                       (points[i].y -
                        points[i - 1].y) * t;
            double h = degrees(std::atan2(
                points[i].y - points[i - 1].y,
                points[i].x - points[i - 1].x));
            return {{x, y}, h};
        }
    }
    auto heads = headings_of(points);
    return {points.back(), heads.back()};
}

struct TrailerSeries {
    std::vector<std::optional<Pt>> pts;
    std::vector<std::optional<double>> heads;
};

TrailerSeries trailer_follow(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double trailer_len = TRAILER_LEN) {
    // The trailer centre rides the route a lag
    // behind the tractor: lag = OVERLAP + trailer
    // half-length = 9.575 m. The trailer heading
    // points from its centre toward the hitch.
    auto arcs = arc_lengths(points);
    double lag = OVERLAP + trailer_len / 2.0;
    TrailerSeries out;
    for (size_t i = 0; i < points.size(); i++) {
        if (arcs[i] < lag - 1e-9) {
            out.pts.push_back(std::nullopt);
            out.heads.push_back(std::nullopt);
            continue;
        }
        auto tc = point_at_arc(points, arcs,
                               arcs[i] - lag);
        Pt t_centre = tc.first;
        double a = radians(headings[i]);
        Pt hitch{points[i].x - OVERLAP * std::cos(a),
                 points[i].y - OVERLAP * std::sin(a)};
        double dx = hitch.x - t_centre.x;
        double dy = hitch.y - t_centre.y;
        out.pts.push_back(t_centre);
        out.heads.push_back(
            degrees(std::atan2(dy, dx)));
    }
    return out;
}

double articulation(double tractor_head,
                    double trailer_head) {
    // The angle between the tractor and trailer
    // headings, folded to 0-180.
    double d = std::fmod(std::abs(tractor_head -
                                  trailer_head),
                         360.0);
    if (d > 180.0) d = 360.0 - d;
    return d;
}

struct ComboResult {
    bool ok = false;
    std::optional<int> first;
    double worst = 0.0;
    std::optional<int> worst_step;
    std::optional<int> fo45;
    std::optional<double> fa45;
    std::optional<int> fo50;
    std::optional<double> fa50;
    std::optional<FailInfo> first_fail;
    std::string fail_kind;
    int grass = 0;
    int curb = 0;
    std::optional<std::pair<int, double>> first_curb;
};

ComboResult combo_check(
    const std::vector<Pt>& points,
    const std::vector<double>& headings,
    double trailer_len = TRAILER_LEN) {
    // Follows the trailer along the route: the
    // articulation at every step, every trailer
    // corner on pavement. Grass is the HARD fail.
    // The angle is reported against the working
    // limit (50) and the old one (45).
    ComboResult R;
    auto ts = trailer_follow(points, headings,
                             trailer_len);
    for (size_t i = 0; i < points.size(); i++) {
        if (!ts.pts[i]) continue;
        Pt tp = *ts.pts[i];
        double th = *ts.heads[i];
        if (!R.first) R.first = (int)i;
        double ang = articulation(headings[i], th);
        if (ang > R.worst) {
            R.worst = ang;
            R.worst_step = (int)i;
        }
        if (ang > ARTIC_OLD + 1e-9 && !R.fo45) {
            R.fo45 = (int)i;
            R.fa45 = ang;
        }
        if (ang > ARTIC_LIMIT + 1e-9 && !R.fo50) {
            R.fo50 = (int)i;
            R.fa50 = ang;
        }
        auto corners = rect_corners(tp.x, tp.y, th,
                                    trailer_len,
                                    TRAILER_WID);
        for (auto& c : corners) {
            int cx = (int)std::floor(c.x);
            int cy = (int)std::floor(c.y);
            if (!(0 <= cx && cx < YARD_WIDTH &&
                  0 <= cy && cy < YARD_HEIGHT)) {
                if (!R.first_fail) {
                    R.fail_kind =
                        "trailer outside yard";
                    R.first_fail = FailInfo{(int)i, c,
                                            "", 0, 0,
                                            false};
                }
                continue;
            }
            if (in_set(HARD, cx, cy)) {
                if (!R.first_fail) {
                    R.fail_kind =
                        "trailer hard contact";
                    R.first_fail = FailInfo{(int)i, c,
                                            "", cx, cy,
                                            true};
                }
                continue;
            }
            if (point_blocked(c.x, c.y)) {
                R.grass += 1;
                if (!R.first_fail) {
                    R.fail_kind = "trailer grass";
                    R.first_fail = FailInfo{(int)i, c,
                                            "", cx, cy,
                                            true};
                }
            } else {
                double d = edge_distance(c.x, c.y);
                if (d >= -CURB_W - 1e-9) {
                    R.curb += 1;
                    if (!R.first_curb)
                        R.first_curb = {
                            (int)i,
                            py_round(-d * 100.0) /
                                100.0};
                }
            }
        }
    }
    R.ok = !R.first_fail && !R.fo50 && R.curb == 0;
    return R;
}

std::pair<bool, std::string> check_continuous(
    const std::vector<Pt>& path, double reported_len,
    Pt start_pt, Pt end_pt) {
    // The checker for a continuous route: starts
    // and ends at the given points, every segment
    // clear of blocked cells (sampled every 0.1 m),
    // and the length adds up.
    if (path.empty())
        return {false, "no route to check"};
    if (std::hypot(path[0].x - start_pt.x,
                   path[0].y - start_pt.y) > 0.01)
        return {false, "does not start at the start"};
    if (std::hypot(path.back().x - end_pt.x,
                   path.back().y - end_pt.y) > 0.01)
        return {false, "does not end at the goal"};
    for (size_t i = 1; i < path.size(); i++)
        if (!segment_free(path[i - 1], path[i])) {
            char buf[64];
            std::snprintf(buf, sizeof buf,
                          "segment %zu is blocked",
                          i);
            return {false, buf};
        }
    double length = 0.0;
    for (size_t i = 1; i < path.size(); i++)
        length += std::hypot(path[i].x -
                                 path[i - 1].x,
                             path[i].y -
                                 path[i - 1].y);
    if (std::abs(length - reported_len) > 0.01) {
        char buf[128];
        std::snprintf(buf, sizeof buf,
                      "length %.2f, measured %.2f",
                      reported_len, length);
        return {false, buf};
    }
    return {true, "OK"};
}

std::vector<Pt> arc_points(double cx, double cy,
                           double r, double a0,
                           double a1,
                           double step = 1.0) {
    // Walks an arc from a0 to a1, one point per
    // ~1 m step.
    double turn = a1 - a0;
    double length = std::abs(turn) * PI / 180.0 * r;
    long n = std::max(1L, py_round(length / step));
    std::vector<Pt> pts;
    for (long k = 1; k <= n; k++) {
        double a = radians(a0 + turn * (double)k /
                                (double)n);
        pts.push_back({cx + r * std::cos(a),
                       cy + r * std::sin(a)});
    }
    return pts;
}

std::vector<Pt> straight_pts(double x0, double y0,
                             double x1, double y1,
                             double step = 1.0) {
    // Walks a straight run in ~1-m steps.
    double dx = x1 - x0, dy = y1 - y0;
    double length = std::hypot(dx, dy);
    long n = std::max(1L, py_round(length / step));
    std::vector<Pt> pts;
    for (long k = 1; k <= n; k++)
        pts.push_back({x0 + dx * (double)k /
                            (double)n,
                       y0 + dy * (double)k /
                            (double)n});
    return pts;
}

double preset_length(const std::vector<Pt>& path) {
    double total = 0.0;
    for (size_t i = 1; i < path.size(); i++)
        total += std::hypot(path[i].x - path[i - 1].x,
                            path[i].y - path[i - 1].y);
    return total;
}

// --- the tuned preset (trial 217 knobs) -----------
const double PRE = 0.0;   // flat-east run first (m)
const double RA = 10.0;   // alignment-arc radius
const double RB = 20.0;   // bigger-turn radius
const double XS = 113.0;  // south leg x

const double FH = degrees(std::atan2(FENCE_DIR.y,
                                     FENCE_DIR.x));
const Pt JOG0{GATE_FOOT.x + 8.2 * FENCE_N.x,
              GATE_FOOT.y + 8.2 * FENCE_N.y};
const Pt JOG1{FENCE_B.x + 8.2 * FENCE_N.x,
              FENCE_B.y + 8.2 * FENCE_N.y};
const double SEG_LEN = std::hypot(JOG1.x - JOG0.x,
                                  JOG1.y - JOG0.y);

double line_offset(Pt p) {
    return (p.x - FENCE_A.x) * FENCE_N.x +
           (p.y - FENCE_A.y) * FENCE_N.y;
}
double line_along(Pt p) {
    return (p.x - FENCE_A.x) * FENCE_DIR.x +
           (p.y - FENCE_A.y) * FENCE_DIR.y;
}

void append(std::vector<Pt>& dst,
            const std::vector<Pt>& src) {
    dst.insert(dst.end(), src.begin(), src.end());
}

std::vector<Pt> build_tuned_preset() {
    // His construction: slight turn to fence-
    // parallel, a short parallel run, the bigger
    // turn south, then Run 2's tail unchanged.
    double west_y = STOP_PT.y - NORTH_R;
    double bot_cy = west_y + BOT_R;
    std::vector<Pt> pts{START_PT};
    if (PRE > 0)
        append(pts, straight_pts(pts.back().x,
                                 pts.back().y,
                                 START_PT.x + PRE,
                                 START_PT.y));
    // 1. the slight turn: heading 0 -> fence heading
    Pt p = pts.back();
    append(pts, arc_points(p.x, p.y - RA, RA, 90.0,
                           90.0 + FH));
    Pt a1_end = pts.back();
    // 2. the parallel run, ending where the big
    //    turn must start to exit on x = XS
    double cx2 = XS - RB;
    double qx = cx2 + RB * std::cos(radians(90.0 +
                                            FH));
    double t = (qx - a1_end.x) / FENCE_DIR.x;
    Pt q{a1_end.x + t * FENCE_DIR.x,
         a1_end.y + t * FENCE_DIR.y};
    if (t > 0.05)
        append(pts, straight_pts(pts.back().x,
                                 pts.back().y, q.x,
                                 q.y));
    // 3. the bigger turn: fence heading -> due south
    double cy2 = q.y - RB * std::sin(radians(90.0 +
                                             FH));
    append(pts, arc_points(cx2, cy2, RB, 90.0 + FH,
                           0.0));
    // 4. his tail, unchanged: south -> west -> north
    append(pts, straight_pts(XS, pts.back().y, XS,
                             bot_cy));
    append(pts, arc_points(XS - BOT_R, bot_cy, BOT_R,
                           0.0, -90.0));
    append(pts, straight_pts(XS - BOT_R, west_y,
                             STOP_PT.x + NORTH_R,
                             west_y));
    append(pts, arc_points(STOP_PT.x + NORTH_R,
                           STOP_PT.y, NORTH_R, 270.0,
                           180.0));
    std::vector<Pt> out{pts[0]};
    for (size_t i = 1; i < pts.size(); i++)
        if (std::hypot(pts[i].x - out.back().x,
                       pts[i].y - out.back().y) > 1e-9)
            out.push_back(pts[i]);
    return out;
}

// --- true-geometry fence measures -----------------

std::optional<double> jog_sd(Pt p) {
    // Signed distance to the drawn jog fence line
    // (through JOG0). + = past the fence. None west
    // of the jog's start.
    double rx = p.x - JOG0.x, ry = p.y - JOG0.y;
    double a = rx * FENCE_DIR.x + ry * FENCE_DIR.y;
    if (a < 0.0) return std::nullopt;
    if (a <= SEG_LEN)
        return rx * FENCE_N.x + ry * FENCE_N.y;
    double ax = JOG1.x, ay = JOG1.y;
    double bx = FENCE_B.x, by = FENCE_B.y;
    double dx = bx - ax, dy = by - ay;
    double l2 = dx * dx + dy * dy;
    double tt = std::max(
        0.0, std::min(1.0,
                      ((p.x - ax) * dx +
                       (p.y - ay) * dy) / l2));
    double qx = ax + tt * dx, qy = ay + tt * dy;
    double d = std::hypot(p.x - qx, p.y - qy);
    auto cross = [&](double px, double py) {
        return dx * (py - ay) - dy * (px - ax);
    };
    return cross(p.x, p.y) * cross(150.0, 50.0) < 0
               ? d
               : -d;
}

struct JudgeResult {
    int steps = 0;
    double length = 0;
    long cost = 0;
    double peak = 0;
    std::optional<int> peak_step;
    bool checker = false;
    std::string checker_msg;
    bool turn = false;
    bool fold = false;
    double jog_worst = 0;
    double clearance = 0;
    int grass = 0, hard = 0, raster = 0, curb = 0;
    double west_min = 0;
    bool pass = false;
    std::vector<double> heads;
};

JudgeResult true_judge(const std::vector<Pt>& pts) {
    // NO ISSUES, judged against true geometry: the
    // straight fence line, real grass, hard
    // obstacles. Fence-raster contacts counted
    // apart.
    JudgeResult J;
    J.heads = headings_of(pts);
    J.length = preset_length(pts);
    J.cost = py_round(10 * J.length);
    auto chk = check_continuous(pts, J.length, pts[0],
                                pts.back());
    J.checker = chk.first;
    J.checker_msg = chk.second;
    J.turn = turn_check(J.heads).first;
    J.fold = fold_check(J.heads).first;
    auto ts = trailer_follow(pts, J.heads);
    J.peak = 0.0;
    for (size_t i = 0; i < pts.size(); i++) {
        if (!ts.heads[i]) continue;
        double a = articulation(J.heads[i],
                                *ts.heads[i]);
        if (a > J.peak) {
            J.peak = a;
            J.peak_step = (int)i;
        }
    }
    J.jog_worst = -1e9;
    auto scan = [&](double cx, double cy, double hd,
                    double ln, double wd) {
        for (auto& c :
             rect_corners(cx, cy, hd, ln, wd)) {
            auto sd = jog_sd(c);
            if (sd && *sd > J.jog_worst)
                J.jog_worst = *sd;
            int cellx = (int)std::floor(c.x);
            int celly = (int)std::floor(c.y);
            if (in_set(FENCE, cellx, celly))
                J.raster += 1;
            else if (point_blocked(c.x, c.y)) {
                if (in_set(HARD, cellx, celly))
                    J.hard += 1;
                else
                    J.grass += 1;
            } else if (edge_distance(c.x, c.y) >=
                       -CURB_W - 1e-9)
                J.curb += 1;
        }
    };
    for (size_t i = 0; i < pts.size(); i++)
        scan(pts[i].x, pts[i].y, J.heads[i],
             TRACTOR_LEN, TRACTOR_WID);
    for (size_t i = 0; i < pts.size(); i++) {
        if (!ts.pts[i]) continue;
        scan(ts.pts[i]->x, ts.pts[i]->y, *ts.heads[i],
             TRAILER_LEN, TRAILER_WID);
    }
    // west fence: min distance to the line for
    // corners projecting on the segment, outside
    // the 4 m gate mouth
    double west_min = 1e9;
    double along_gate = line_along(GATE_FOOT);
    auto wscan = [&](Pt c) {
        double a = line_along(c);
        if (!(0.0 <= a && a <= along_gate)) return;
        if (std::hypot(c.x - GATE_FOOT.x,
                       c.y - GATE_FOOT.y) <= 4.0)
            return;
        west_min = std::min(west_min,
                            std::abs(line_offset(c)));
    };
    for (size_t i = 0; i < pts.size(); i++)
        for (auto& c : rect_corners(pts[i].x,
                                    pts[i].y,
                                    J.heads[i],
                                    TRACTOR_LEN,
                                    TRACTOR_WID))
            wscan(c);
    for (size_t i = 0; i < pts.size(); i++) {
        if (!ts.pts[i]) continue;
        for (auto& c : rect_corners(ts.pts[i]->x,
                                    ts.pts[i]->y,
                                    *ts.heads[i],
                                    TRAILER_LEN,
                                    TRAILER_WID))
            wscan(c);
    }
    J.west_min = west_min;
    J.clearance = -J.jog_worst;
    J.steps = (int)pts.size() - 1;
    J.pass = (J.checker && J.turn && J.fold &&
              J.peak <= 50.0 && J.jog_worst <= 0.0 &&
              J.grass == 0 && J.hard == 0 &&
              J.curb == 0 && west_min > 0.10);
    return J;
}

std::pair<double, std::optional<int>> bend_peak(
    const std::vector<Pt>& pts,
    const std::vector<double>& heads) {
    // Articulation peak from the start until the
    // bottom arc begins (entry + bend + south leg).
    double west_y = STOP_PT.y - NORTH_R;
    double bot_cy = west_y + BOT_R;
    int end = (int)pts.size() - 1;
    for (size_t i = 0; i < pts.size(); i++)
        if (std::abs(pts[i].y - bot_cy) < 1e-6 &&
            std::abs(pts[i].x - XS) < 1e-6) {
            end = (int)i;
            break;
        }
    auto ts = trailer_follow(pts, heads);
    double pk = 0.0;
    std::optional<int> pk_i;
    for (int i = 0; i <= end; i++) {
        if (!ts.heads[i]) continue;
        double a = articulation(heads[i],
                                *ts.heads[i]);
        if (a > pk) {
            pk = a;
            pk_i = i;
        }
    }
    return {pk, pk_i};
}

std::string opt_int(const std::optional<int>& v) {
    return v ? std::to_string(*v)
             : std::string("None");
}

}  // namespace

int main() {
    build_map();
    auto pts = build_tuned_preset();
    auto j = true_judge(pts);
    auto bp = bend_peak(pts, j.heads);
    // Run 2's raw judges, for the record
    auto f = footprint_check(pts, j.heads);
    auto c = combo_check(pts, j.heads);
    std::printf("RUN 2 TUNED PRESET (trial 217 "
                "knobs) - C++ CHECKER\n");
    std::printf("  steps %d  length %.2f m  cost "
                "%ld\n",
                j.steps, j.length, j.cost);
    std::printf("  route checker %s   turn %s   "
                "fold %s\n",
                j.checker ? "True" : "False",
                j.turn ? "True" : "False",
                j.fold ? "True" : "False");
    std::printf("  articulation: whole route peak "
                "%.1f deg at step %s (the unchanged "
                "R10 tail arcs); entry+bend peak "
                "%.1f deg at step %s (the square's "
                "was 34.9)\n",
                j.peak, opt_int(j.peak_step).c_str(),
                bp.first,
                opt_int(bp.second).c_str());
    std::printf("  TRUE-GEOMETRY JUDGE: grass %d  "
                "hard %d  curb %d  fence-raster "
                "contacts %d (not violations - "
                "16:47 ruling)\n",
                j.grass, j.hard, j.curb, j.raster);
    std::printf("  min clearance to the jog fence "
                "line: %.2f m; west fence line min "
                "%.2f m\n",
                j.clearance, j.west_min);
    std::printf("  NO ISSUES: %s\n",
                j.pass ? "True" : "False");
    std::printf("  raw Run 2 judges (record): "
                "footprint ok=%s first_fail_step=%s "
                "(fence-raster at the gate = Finding "
                "2); combo ok=%s worst %.1f deg, "
                "grass %d, curb %d\n",
                f.ok ? "True" : "False",
                f.first_fail
                    ? std::to_string(
                          f.first_fail->step)
                          .c_str()
                    : "None",
                c.ok ? "True" : "False", c.worst,
                f.grass + c.grass, f.curb + c.curb);
    std::printf("  precision (for the match check):"
                " length %.6f, route peak %.6f, "
                "bend peak %.6f, clearance %.6f, "
                "west min %.6f, combo worst %.6f\n",
                j.length, j.peak, bp.first,
                j.clearance, j.west_min, c.worst);
    return j.pass ? 0 : 1;
}
