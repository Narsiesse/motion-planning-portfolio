// LOCALIZATION v5 - the TWO-LINE CORRIDOR - C++ port.
//
// Faithful C++17 port of localization-run2-v5.py (the ADOPTED
// localization configuration: "until a physical measurement is
// done in situ, v5 is the best localization estimate").
//
// The estimator logic below follows the Python line by line: same
// dead reckoning, same GPS-style fixes, same landmark channel,
// same bearing-pair resection, same fence-line and two-line
// corridor corrections, same hitch-angle trailer belief, same
// grading (worst of seeds 11, 22, ..., 111).
//
// The truth trajectory (the wide exit line, 174 poses), the
// landmark table, the fence/driveway segments and the post face
// are the Python build's own values, dumped at full double
// precision into v5_data.h by a script that loaded the Python
// module chain - they are inputs to both builds, not re-derived
// here.
//
// RNG: the Python build draws from random.Random(seed), i.e.
// CPython's Mersenne Twister (MT19937, init_by_array seeding)
// plus its gauss() (Box-Muller with a cached spare). PyRandom
// below reproduces that generator exactly, so this port consumes
// the identical noise stream draw-for-draw. Whether the headline
// numbers then match exactly or only statistically is reported
// in the README from the actual run - never assumed here.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <utility>
#include <vector>

#include "v5_data.h"

// ----------------------------------------------------------------
// CPython-compatible random.Random (MT19937 + gauss)
// ----------------------------------------------------------------
struct PyRandom {
    uint32_t mt[624];
    int idx = 624;
    double gauss_next = 0.0;
    bool has_gauss_next = false;

    void init_genrand(uint32_t s) {
        mt[0] = s;
        for (int i = 1; i < 624; i++)
            mt[i] = 1812433253u * (mt[i - 1] ^ (mt[i - 1] >> 30))
                    + (uint32_t)i;
        idx = 624;
    }

    // CPython seeds an int by init_by_array over the value's
    // 32-bit words, least significant first. All seeds used by
    // this build fit in one word.
    void seed(uint32_t s) {
        uint32_t key[1] = {s};
        init_genrand(19650218u);
        int i = 1, j = 0;
        for (int k = 624; k > 0; k--) {
            uint32_t prev = mt[i - 1] ^ (mt[i - 1] >> 30);
            mt[i] = (mt[i] ^ (uint32_t)(prev * 1664525ull))
                    + key[j] + (uint32_t)j;
            i++; j++;
            if (i >= 624) { mt[0] = mt[623]; i = 1; }
            if (j >= 1) j = 0;
        }
        for (int k = 623; k > 0; k--) {
            uint32_t prev = mt[i - 1] ^ (mt[i - 1] >> 30);
            mt[i] = (mt[i] ^ (uint32_t)(prev * 1566083941ull))
                    - (uint32_t)i;
            i++;
            if (i >= 624) { mt[0] = mt[623]; i = 1; }
        }
        mt[0] = 0x80000000u;
        idx = 624;
        has_gauss_next = false;
    }

    uint32_t uint32() {
        if (idx >= 624) {
            static const uint32_t MAG[2] = {0u, 0x9908b0dfu};
            for (int kk = 0; kk < 227; kk++) {
                uint32_t y = (mt[kk] & 0x80000000u)
                             | (mt[kk + 1] & 0x7fffffffu);
                mt[kk] = mt[kk + 397] ^ (y >> 1) ^ MAG[y & 1u];
            }
            for (int kk = 227; kk < 623; kk++) {
                uint32_t y = (mt[kk] & 0x80000000u)
                             | (mt[kk + 1] & 0x7fffffffu);
                mt[kk] = mt[kk - 227] ^ (y >> 1) ^ MAG[y & 1u];
            }
            uint32_t y = (mt[623] & 0x80000000u)
                         | (mt[0] & 0x7fffffffu);
            mt[623] = mt[396] ^ (y >> 1) ^ MAG[y & 1u];
            idx = 0;
        }
        uint32_t y = mt[idx++];
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c5680u;
        y ^= (y << 15) & 0xefc60000u;
        y ^= y >> 18;
        return y;
    }

    double random() {  // CPython genrand_res53
        uint32_t a = uint32() >> 5;
        uint32_t b = uint32() >> 6;
        return (a * 67108864.0 + b) / 9007199254740992.0;
    }

    double gauss(double mu, double sigma) {  // Lib/random.py
        double z;
        if (has_gauss_next) {
            z = gauss_next;
            has_gauss_next = false;
        } else {
            double x2pi = random() * 6.283185307179586;  // TWOPI
            double g2rad = std::sqrt(-2.0 * std::log(1.0 - random()));
            z = std::cos(x2pi) * g2rad;
            gauss_next = std::sin(x2pi) * g2rad;
            has_gauss_next = true;
        }
        return mu + z * sigma;
    }
};

// ----------------------------------------------------------------
// Small geometry, ported from the Python build's own helpers
// ----------------------------------------------------------------
static const double PI = 3.14159265358979323846;

double wrap(double a) {
    while (a > 180.0) a -= 360.0;
    while (a <= -180.0) a += 360.0;
    return a;
}
static double rad(double d) { return d * PI / 180.0; }
static double deg(double r) { return r * 180.0 / PI; }

struct Pt { double x, y; };
struct Seg { double ax, ay, bx, by; };

// M._pt_seg / the map's point-to-segment distance
double pt_seg(double px, double py, double ax, double ay,
              double bx, double by) {
    double dx = bx - ax, dy = by - ay;
    double l2 = dx * dx + dy * dy;
    double t = 0.0;
    if (l2 != 0.0) {
        t = ((px - ax) * dx + (py - ay) * dy) / l2;
        t = std::max(0.0, std::min(1.0, t));
    }
    return std::hypot(px - (ax + t * dx), py - (ay + t * dy));
}

// v5's seg_proj: projection parameter NOT clamped
void seg_proj(double px, double py, const Seg& s, double& d,
              double& t, Pt& cpt) {
    double dx = s.bx - s.ax, dy = s.by - s.ay;
    double L2 = dx * dx + dy * dy;
    t = (L2 == 0.0) ? 0.0
                    : ((px - s.ax) * dx + (py - s.ay) * dy) / L2;
    cpt = {s.ax + t * dx, s.ay + t * dy};
    d = std::hypot(px - cpt.x, py - cpt.y);
}

// v5's closest_seg
std::pair<double, Pt> closest_seg(double px, double py,
                                  const std::vector<Seg>& segs) {
    double best = 1e18;
    Pt bpt{0, 0};
    for (const Seg& s : segs) {
        double d, t;
        Pt cpt;
        seg_proj(px, py, s, d, t, cpt);
        double tc = std::max(0.0, std::min(1.0, t));
        if (tc != t) {
            cpt = {s.ax + tc * (s.bx - s.ax),
                   s.ay + tc * (s.by - s.ay)};
            d = std::hypot(px - cpt.x, py - cpt.y);
        }
        if (d < best) { best = d; bpt = cpt; }
    }
    return {best, bpt};
}

// M.rect_corners: corners pulled 0.05 toward the centre
// (the 0.975 factor), order s1 in (1,-1), s2 in (1,-1)
std::vector<Pt> rect_corners(double cx, double cy, double hd,
                             double len, double wid) {
    double a = rad(hd);
    double ux = std::cos(a), uy = std::sin(a);
    double px = -uy, py = ux;
    double hl = len / 2.0, hw = wid / 2.0;
    std::vector<Pt> out;
    for (double s1 : {1.0, -1.0})
        for (double s2 : {1.0, -1.0}) {
            double ox = s1 * hl * ux + s2 * hw * px;
            double oy = s1 * hl * uy + s2 * hw * py;
            out.push_back({cx + ox * 0.975, cy + oy * 0.975});
        }
    return out;
}

// BL.rect_poly: corners walked as [0], [1], [3], [2]
std::vector<Pt> rect_poly(double cx, double cy, double hd,
                          double len, double wid) {
    std::vector<Pt> c = rect_corners(cx, cy, hd, len, wid);
    return {c[0], c[1], c[3], c[2]};
}

double cross3(Pt o, Pt p, Pt q) {
    return (p.x - o.x) * (q.y - o.y) - (p.y - o.y) * (q.x - o.x);
}

double seg_seg(Pt a, Pt b, Pt c, Pt d) {
    double d1 = cross3(c, d, a), d2 = cross3(c, d, b);
    double d3 = cross3(a, b, c), d4 = cross3(a, b, d);
    if (((d1 > 0) != (d2 > 0)) && ((d3 > 0) != (d4 > 0)))
        return 0.0;
    return std::min(std::min(pt_seg(a.x, a.y, c.x, c.y, d.x, d.y),
                             pt_seg(b.x, b.y, c.x, c.y, d.x, d.y)),
                    std::min(pt_seg(c.x, c.y, a.x, a.y, b.x, b.y),
                             pt_seg(d.x, d.y, a.x, a.y, b.x, b.y)));
}

bool rects_overlap(const std::vector<Pt>& pa,
                   const std::vector<Pt>& pb) {
    const std::vector<Pt>* polys[2] = {&pa, &pb};
    for (int w = 0; w < 2; w++) {
        const std::vector<Pt>& poly = *polys[w];
        int n = (int)poly.size();
        for (int i = 0; i < n; i++) {
            Pt p1 = poly[i], p2 = poly[(i + 1) % n];
            double ax = -(p2.y - p1.y), ay = p2.x - p1.x;
            double mna = 1e300, mxa = -1e300, mnb = 1e300, mxb = -1e300;
            for (Pt p : pa) {
                double v = p.x * ax + p.y * ay;
                mna = std::min(mna, v); mxa = std::max(mxa, v);
            }
            for (Pt p : pb) {
                double v = p.x * ax + p.y * ay;
                mnb = std::min(mnb, v); mxb = std::max(mxb, v);
            }
            if (mxa < mnb || mxb < mna) return false;
        }
    }
    return true;
}

// BL.rect_dist
double rect_dist(const std::vector<Pt>& pa,
                 const std::vector<Pt>& pb) {
    if (rects_overlap(pa, pb)) return 0.0;
    double best = 1e9;
    int na = (int)pa.size(), nb = (int)pb.size();
    for (int i = 0; i < na; i++)
        for (int k = 0; k < nb; k++) {
            double d = seg_seg(pa[i], pa[(i + 1) % na],
                               pb[k], pb[(k + 1) % nb]);
            if (d < best) best = d;
        }
    return best;
}

// M.headings_of
std::vector<double> headings_of(const std::vector<Pt>& path) {
    std::vector<double> heads;
    for (size_t i = 1; i < path.size(); i++)
        heads.push_back(deg(std::atan2(path[i].y - path[i - 1].y,
                                       path[i].x - path[i - 1].x)));
    if (heads.empty()) return heads;
    std::vector<double> out;
    out.push_back(heads[0]);
    out.insert(out.end(), heads.begin(), heads.end());
    return out;
}

// M.arc_lengths
std::vector<double> arc_lengths(const std::vector<Pt>& points) {
    std::vector<double> out = {0.0};
    for (size_t i = 1; i < points.size(); i++)
        out.push_back(out.back() + std::hypot(points[i].x - points[i - 1].x,
                                              points[i].y - points[i - 1].y));
    return out;
}

// M.point_at_arc
std::pair<Pt, double> point_at_arc(const std::vector<Pt>& points,
                                   const std::vector<double>& arcs,
                                   double s) {
    if (s <= 0) return {points[0], headings_of(points)[0]};
    for (size_t i = 1; i < points.size(); i++) {
        if (arcs[i] >= s) {
            double seg_len = arcs[i] - arcs[i - 1];
            double t = (seg_len == 0) ? 0.0 : (s - arcs[i - 1]) / seg_len;
            double x = points[i - 1].x + (points[i].x - points[i - 1].x) * t;
            double y = points[i - 1].y + (points[i].y - points[i - 1].y) * t;
            double h = deg(std::atan2(points[i].y - points[i - 1].y,
                                      points[i].x - points[i - 1].x));
            return {{x, y}, h};
        }
    }
    return {points.back(), headings_of(points).back()};
}

// ----------------------------------------------------------------
// Rig constants (frobi-map-run2.py)
// ----------------------------------------------------------------
static const double TRACTOR_LEN = 6.0;
static const double TRACTOR_WID = 2.6;
static const double OVERLAP = 1.5;
static const double TRAILER_LEN = 16.15;
static const double TRAILER_WID = 2.6;

// M.trailer_follow: trailer centre rides a lag behind the tractor
struct FollowOut {
    std::vector<char> has;
    std::vector<Pt> pts;
    std::vector<double> heads;
};
FollowOut trailer_follow(const std::vector<Pt>& points,
                         const std::vector<double>& headings) {
    std::vector<double> arcs = arc_lengths(points);
    double lag = OVERLAP + TRAILER_LEN / 2.0;
    FollowOut out;
    for (size_t i = 0; i < points.size(); i++) {
        if (arcs[i] < lag - 1e-9) {
            out.has.push_back(0);
            out.pts.push_back({0, 0});
            out.heads.push_back(0);
            continue;
        }
        std::pair<Pt, double> tc = point_at_arc(points, arcs, arcs[i] - lag);
        double a = rad(headings[i]);
        Pt hitch{points[i].x - OVERLAP * std::cos(a),
                 points[i].y - OVERLAP * std::sin(a)};
        out.has.push_back(1);
        out.pts.push_back(tc.first);
        out.heads.push_back(deg(std::atan2(hitch.y - tc.first.y,
                                           hitch.x - tc.first.x)));
    }
    return out;
}

// v5's trailer_clear: min distance from the trailer rectangle
// to the post FACE segment over all poses that have a trailer
double trailer_clear(const std::vector<Pt>& centres,
                     const std::vector<char>& has,
                     const std::vector<double>& heads) {
    std::vector<Pt> face = {{FACE_SEG[0], FACE_SEG[1]},
                            {FACE_SEG[2], FACE_SEG[3]}};
    double best = 1e9;
    for (size_t i = 0; i < centres.size(); i++) {
        if (!has[i]) continue;
        std::vector<Pt> poly = rect_poly(centres[i].x, centres[i].y,
                                         heads[i], TRAILER_LEN,
                                         TRAILER_WID);
        double d = rect_dist(poly, face);
        if (d < best) best = d;
    }
    return best;
}

// ----------------------------------------------------------------
// Sensor parameters (stated in the Python build)
// ----------------------------------------------------------------
static const double ODO_SCALE = 0.01;
static const double ODO_NOISE = 0.03;
static const double GYRO_BIAS = 0.03;
static const double GYRO_NOISE = 0.15;
static const int GPS_EVERY = 25;
static const double GPS_SIGMA = 1.5;
static const double GPS_GAIN = 0.5;
static const double COG_GAIN = 0.3;
static const double LM_GAIN = 0.6;
static const double PAIR_POS_GAIN = 0.6;
static const double PAIR_HD_GAIN = 0.5;
static const double PAIR_SEP_MIN = 15.0;
static const double HITCH_SIGMA = 0.5;
static const double FENCE_RANGE = 12.0;
static const double FENCE_SIGMA = 0.15;
static const double FENCE_GAIN = 0.5;
static const double CORR_EVERY = 5.0;
static const double CORR_GAIN = 0.5;
static const double CORR_GATE = 20.0;

static const int SEEDS[10] = {11, 22, 33, 44, 55, 66, 77, 88, 99, 111};
static const int N = N_POSES;

// Truth arrays, built once from the dumped header values
std::vector<Pt> TRUE_XY;
std::vector<double> STEP_D, STEP_DH;

std::vector<Seg> fence_segs() {
    std::vector<Seg> out;
    for (auto& s : FENCE_SEGS) out.push_back({s[0], s[1], s[2], s[3]});
    return out;
}
Seg south_edge() { return {SOUTH_EDGE[0], SOUTH_EDGE[1], SOUTH_EDGE[2], SOUTH_EDGE[3]}; }
Seg north_edge() { return {NORTH_EDGE[0], NORTH_EDGE[1], NORTH_EDGE[2], NORTH_EDGE[3]}; }

struct Landmark { double x, y, range, sigma; };
std::vector<Landmark> merged_marks(bool big) {
    std::vector<Landmark> out;
    for (int i = 0; i < LM_N; i++)
        out.push_back({LM_X[i], LM_Y[i], LM_R[i], LM_S[i]});
    if (big)
        for (int i = 0; i < STG_N; i++)
            out.push_back({STG_X[i], STG_Y[i], STG_R[i], STG_S[i]});
    return out;
}

// ----------------------------------------------------------------
// Bearing-pair resection (Gauss-Newton, as in the Python build)
// ----------------------------------------------------------------
struct Meas { double lx, ly, rho, beta; };

void resect_residuals(const double s[3], const std::vector<Meas>& meas,
                      std::vector<double>& out) {
    double x = s[0], y = s[1], th = s[2];
    out.clear();
    for (const Meas& m : meas) {
        double dx = m.lx - x, dy = m.ly - y;
        double r = std::hypot(dx, dy);
        double b = deg(std::atan2(dy, dx)) - deg(th);
        out.push_back(r - m.rho);
        out.push_back(rad(wrap(b - m.beta)) * std::max(r, 1.0));
    }
}

bool solve3(double A[3][3], double b[3], double x[3]) {
    double M[3][4];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) M[i][j] = A[i][j];
        M[i][3] = b[i];
    }
    for (int col = 0; col < 3; col++) {
        int piv = col;
        for (int r = col + 1; r < 3; r++)
            if (std::fabs(M[r][col]) > std::fabs(M[piv][col])) piv = r;
        if (std::fabs(M[piv][col]) < 1e-300) return false;
        if (piv != col)
            for (int j = 0; j < 4; j++) std::swap(M[piv][j], M[col][j]);
        for (int r = col + 1; r < 3; r++) {
            double f = M[r][col] / M[col][col];
            for (int j = col; j < 4; j++) M[r][j] -= f * M[col][j];
        }
    }
    for (int i = 2; i >= 0; i--) {
        double s = M[i][3];
        for (int j = i + 1; j < 3; j++) s -= M[i][j] * x[j];
        x[i] = s / M[i][i];
    }
    return true;
}

std::vector<double> resect(double ex, double ey, double eh,
                           const std::vector<Meas>& meas) {
    double s[3] = {ex, ey, rad(eh)};
    std::vector<double> r0, r1;
    for (int it = 0; it < 4; it++) {
        resect_residuals(s, meas, r0);
        int m = (int)r0.size();
        double J[8][3];
        for (int k = 0; k < 3; k++) {
            double sv[3] = {s[0], s[1], s[2]};
            double h = (k < 2) ? 1e-5 : 1e-6;
            sv[k] += h;
            resect_residuals(sv, meas, r1);
            for (int r = 0; r < m; r++) J[r][k] = (r1[r] - r0[r]) / h;
        }
        double A[3][3] = {}, b[3] = {};
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                double sum = 0;
                for (int r = 0; r < m; r++) sum += J[r][i] * J[r][j];
                A[i][j] = sum + (i == j ? 1e-9 : 0.0);
            }
            double sum = 0;
            for (int r = 0; r < m; r++) sum += J[r][i] * r0[r];
            b[i] = -sum;
        }
        double delta[3];
        if (!solve3(A, b, delta)) break;
        double mx = 0;
        for (int i = 0; i < 3; i++) {
            s[i] += delta[i];
            mx = std::max(mx, std::fabs(delta[i]));
        }
        if (mx < 1e-6) break;
    }
    return {s[0], s[1], deg(s[2])};
}

// ----------------------------------------------------------------
// run_mode - the estimator, ported statement by statement
// ----------------------------------------------------------------
struct Config {
    bool pairs = false, big = false, weighted = false;
    bool fence = false, corridor = false, zero_noise = false;
};

struct RunOut {
    std::vector<Pt> est;
    std::vector<double> est_hd, perr, herr;
    int pair_fixes = 0, corr_fixes = 0;
};

RunOut run_mode(char mode, int seed, const Config& cfg) {
    PyRandom rng;
    rng.seed((uint32_t)seed);
    std::vector<Landmark> marks = merged_marks(cfg.big);
    double ex = TRUE_XY[0].x, ey = TRUE_XY[0].y;
    double eh = TRUE_HD[0];
    RunOut out;
    out.est.push_back({ex, ey});
    out.est_hd.push_back(eh);
    out.perr.push_back(0.0);
    out.herr.push_back(0.0);
    bool has_last_fix = false;
    Pt last_fix{0, 0};
    double turn_since_fix = 0.0;
    double trav = 0.0;
    bool has_corr_prev = false;
    double cp_trav = 0, cp_mS = 0, cp_mN = 0;

    std::vector<Seg> FENCE = fence_segs();
    std::vector<Seg> ALL = FENCE;
    ALL.push_back(south_edge());
    ALL.push_back(north_edge());
    Seg SE = south_edge(), NE = north_edge();

    for (int i = 0; i < N - 1; i++) {
        double d_meas, dh_meas;
        if (cfg.zero_noise) {
            d_meas = STEP_D[i];
            dh_meas = STEP_DH[i];
        } else {
            d_meas = STEP_D[i] * (1 + ODO_SCALE) + rng.gauss(0, ODO_NOISE);
            dh_meas = STEP_DH[i] + GYRO_BIAS + rng.gauss(0, GYRO_NOISE);
        }
        eh = eh + dh_meas;
        turn_since_fix += std::fabs(dh_meas);
        ex = ex + d_meas * std::cos(rad(eh));
        ey = ey + d_meas * std::sin(rad(eh));
        double tx = TRUE_XY[i + 1].x, ty = TRUE_XY[i + 1].y;
        double thd = TRUE_HD[i + 1];

        if ((mode == 'B' || mode == 'C') && !cfg.zero_noise
                && (i + 1) % GPS_EVERY == 0) {
            double fx = tx + rng.gauss(0, GPS_SIGMA);
            double fy = ty + rng.gauss(0, GPS_SIGMA);
            ex = ex + GPS_GAIN * (fx - ex);
            ey = ey + GPS_GAIN * (fy - ey);
            if (has_last_fix) {
                double dx = fx - last_fix.x, dy = fy - last_fix.y;
                if (std::hypot(dx, dy) > 5.0 && turn_since_fix < 5.0) {
                    double cog = deg(std::atan2(dy, dx));
                    eh = eh + COG_GAIN * wrap(cog - eh);
                }
            }
            last_fix = {fx, fy};
            has_last_fix = true;
            turn_since_fix = 0.0;
        }

        if (mode == 'C' && !cfg.zero_noise) {
            struct InR { double lx, ly, sig, d_true; };
            std::vector<InR> in_range;
            for (const Landmark& lm : marks) {
                double d_true = std::hypot(lm.x - tx, lm.y - ty);
                if (d_true <= lm.range)
                    in_range.push_back({lm.x, lm.y, lm.sigma, d_true});
            }
            for (const InR& r : in_range) {
                double rx = (r.lx - tx) + rng.gauss(0, r.sig);
                double ry = (r.ly - ty) + rng.gauss(0, r.sig);
                double ix = r.lx - rx, iy = r.ly - ry;
                double gain = LM_GAIN;
                if (cfg.weighted) {
                    double d_est = std::hypot(r.lx - ex, r.ly - ey);
                    gain = LM_GAIN * (1 - 0.5 * std::min(d_est / 15.0, 1.0));
                }
                ex = ex + gain * (ix - ex);
                ey = ey + gain * (iy - ey);
            }
            if (cfg.pairs && in_range.size() >= 2) {
                std::stable_sort(in_range.begin(), in_range.end(),
                                 [](const InR& a, const InR& b) {
                                     return a.d_true < b.d_true;
                                 });
                std::vector<Meas> meas;
                for (int k = 0; k < 2; k++) {
                    const InR& r = in_range[k];
                    double rho = std::hypot(r.lx - tx, r.ly - ty)
                                 + rng.gauss(0, r.sig);
                    double beta = wrap(deg(std::atan2(r.ly - ty, r.lx - tx))
                                       - thd)
                                  + rng.gauss(0, 1.5);
                    meas.push_back({r.lx, r.ly, rho, beta});
                }
                double sep = std::fabs(wrap(meas[0].beta - meas[1].beta));
                if (sep >= PAIR_SEP_MIN) {
                    std::vector<double> sol = resect(ex, ey, eh, meas);
                    double sx = sol[0], sy = sol[1], sh = sol[2];
                    if (std::hypot(sx - ex, sy - ey) < 8.0) {
                        ex = ex + PAIR_POS_GAIN * (sx - ex);
                        ey = ey + PAIR_POS_GAIN * (sy - ey);
                        eh = eh + PAIR_HD_GAIN * wrap(sh - eh);
                        out.pair_fixes += 1;
                    }
                }
            }
            if (cfg.fence) {
                const std::vector<Seg>& lines = cfg.corridor ? ALL : FENCE;
                std::pair<double, Pt> dc = closest_seg(tx, ty, lines);
                double d_true = dc.first;
                if (d_true <= FENCE_RANGE) {
                    double meas_d = d_true + rng.gauss(0, FENCE_SIGMA);
                    std::pair<double, Pt> ec = closest_seg(ex, ey, lines);
                    double d_est = ec.first;
                    Pt cpt = ec.second;
                    double nx = ex - cpt.x, ny = ey - cpt.y;
                    double nn = std::hypot(nx, ny);
                    if (nn > 1e-6) {
                        double corr = FENCE_GAIN * (meas_d - d_est);
                        ex = ex + corr * nx / nn;
                        ey = ey + corr * ny / nn;
                    }
                }
            }
            if (cfg.corridor) {
                trav += d_meas;
                double dS, tS, dN, tN;
                Pt tmp;
                seg_proj(tx, ty, SE, dS, tS, tmp);
                seg_proj(tx, ty, NE, dN, tN, tmp);
                if (dS <= FENCE_RANGE && dN <= FENCE_RANGE
                        && 0.0 <= tS && tS <= 1.0
                        && 0.0 <= tN && tN <= 1.0) {
                    double mS = dS + rng.gauss(0, FENCE_SIGMA);
                    double mN = dN + rng.gauss(0, FENCE_SIGMA);
                    if (!has_corr_prev) {
                        cp_trav = trav; cp_mS = mS; cp_mN = mN;
                        has_corr_prev = true;
                    } else if (trav - cp_trav >= CORR_EVERY) {
                        double dt = trav - cp_trav;
                        double rS = (mS - cp_mS) / dt;
                        double rN = (mN - cp_mN) / dt;
                        double aS = PHI_DEG + deg(std::asin(std::max(
                                        -1.0, std::min(1.0, rS))));
                        double aN = PHI_DEG + deg(std::asin(std::max(
                                        -1.0, std::min(1.0, -rN))));
                        double off = 0.5 * (wrap(aS - eh) + wrap(aN - eh));
                        if (std::fabs(off) < CORR_GATE) {
                            eh = eh + CORR_GAIN * off;
                            out.corr_fixes += 1;
                        }
                        cp_trav = trav; cp_mS = mS; cp_mN = mN;
                    }
                }
            }
        }
        out.est.push_back({ex, ey});
        out.est_hd.push_back(eh);
        out.perr.push_back(std::hypot(ex - tx, ey - ty));
        out.herr.push_back(std::fabs(wrap(eh - thd)));
    }
    return out;
}

struct GradeRow {
    double mx, mean, final, heading;
    int pf, cf;
    RunOut run;
};
GradeRow grade(char mode, const Config& cfg) {
    GradeRow worst{};
    bool first = true;
    for (int seed : SEEDS) {
        RunOut r = run_mode(mode, seed, cfg);
        double mx = *std::max_element(r.perr.begin(), r.perr.end());
        double sum = 0;
        for (double v : r.perr) sum += v;
        double mean = sum / (double)r.perr.size();
        double hd = *std::max_element(r.herr.begin(), r.herr.end());
        if (first || mx > worst.mx) {
            worst = {mx, mean, r.perr.back(), hd,
                     r.pair_fixes, r.corr_fixes, std::move(r)};
            first = false;
        }
    }
    return worst;
}

int main() {
    for (int i = 0; i < N; i++)
        TRUE_XY.push_back({TRUE_X[i], TRUE_Y[i]});
    for (int i = 0; i < N - 1; i++) {
        STEP_D.push_back(std::hypot(TRUE_XY[i + 1].x - TRUE_XY[i].x,
                                    TRUE_XY[i + 1].y - TRUE_XY[i].y));
        STEP_DH.push_back(wrap(TRUE_HD[i + 1] - TRUE_HD[i]));
    }

    std::printf("True run: the wide exit line, %d poses; "
                "10 seeds, worst headlines\n", N);

    Config zn;
    zn.zero_noise = true;
    RunOut z = run_mode('A', 0, zn);
    double zp = *std::max_element(z.perr.begin(), z.perr.end());
    double zh = *std::max_element(z.herr.begin(), z.herr.end());
    std::printf("\nIntegrator check (noise zeroed): max position "
                "error %.3f m, max heading error %.3f deg - %s\n",
                zp, zh, zp < 0.05 ? "PASS" : "FAIL");

    Config v4;
    v4.pairs = v4.big = v4.weighted = v4.fence = true;
    Config v5 = v4;
    v5.corridor = true;

    std::printf("\nTHE LADDER - v4's final against v5 "
                "(worst of 10 seeds):\n");
    GradeRow s4 = grade('C', v4);
    std::printf("  S4  v4 final config: max %.2f m, mean %.2f m, "
                "final %.2f m, heading %.1f deg, pair fixes %d - %s\n",
                s4.mx, s4.mean, s4.final, s4.heading, s4.pf,
                s4.mx < 1.0 ? "WITHIN the 1.0 m bar" : "over the bar");
    GradeRow s5 = grade('C', v5);
    std::printf("  S5  + two-line corridor: max %.2f m, mean %.2f m, "
                "final %.2f m, heading %.1f deg, pair fixes %d, "
                "corridor fixes %d - %s\n",
                s5.mx, s5.mean, s5.final, s5.heading, s5.pf, s5.cf,
                s5.mx < 1.0 ? "WITHIN the 1.0 m bar" : "over the bar");

    std::printf("\nFULL TABLE - final v5 configuration:\n");
    const char modes[3] = {'A', 'B', 'C'};
    for (char m : modes) {
        GradeRow w = grade(m, m == 'C' ? v5 : Config());
        std::printf("Mode %c: max %.2f m, mean %.2f m, final %.2f m, "
                    "max heading error %.1f deg - %s\n",
                    m, w.mx, w.mean, w.final, w.heading,
                    w.mx < 1.0 ? "WITHIN the 1.0 m bar"
                               : "OVER the 1.0 m bar");
    }

    // The payoff at the gate post
    std::vector<Pt> wcent;
    std::vector<char> whas;
    std::vector<double> wheads;
    for (int i = 0; i < N; i++) {
        whas.push_back((char)WIDE_HAS_T[i]);
        wcent.push_back({WIDE_TX[i], WIDE_TY[i]});
        wheads.push_back(WIDE_TH[i]);
    }
    double true_clear = trailer_clear(wcent, whas, wheads);
    std::printf("\nTrue trailer clearance at the post: %+.2f m\n",
                true_clear);

    FollowOut fo = trailer_follow(s5.run.est, s5.run.est_hd);
    double bel_model = trailer_clear(fo.pts, fo.has, fo.heads);
    std::printf("Mode C believed (follow-model trailer): %+.2f m "
                "- off by %+.2f m\n", bel_model, bel_model - true_clear);

    PyRandom hrng;
    hrng.seed(111);
    std::vector<double> hitch_th;
    for (int i = 0; i < N; i++) {
        double art_true = wrap(TRUE_TH[i] - TRUE_HD[i]);
        double art_meas = art_true + hrng.gauss(0, HITCH_SIGMA);
        hitch_th.push_back(wrap(s5.run.est_hd[i] + art_meas));
    }
    double bel_hitch = trailer_clear(fo.pts, fo.has, hitch_th);
    std::printf("Mode C believed (hitch trailer, knob 4): %+.2f m "
                "- off by %+.2f m\n", bel_hitch, bel_hitch - true_clear);

    // ---- Port verification block (the port's own addition) ----
    std::printf("\nPORT VERIFICATION - per-seed S5 (mode C, final "
                "v5 config), full precision:\n");
    for (int seed : SEEDS) {
        RunOut r = run_mode('C', seed, v5);
        double mx = *std::max_element(r.perr.begin(), r.perr.end());
        double sum = 0;
        for (double v : r.perr) sum += v;
        double hd = *std::max_element(r.herr.begin(), r.herr.end());
        std::printf("  seed %3d: max %.6f, mean %.6f, final %.6f, "
                    "heading %.6f, pair fixes %d, corridor fixes %d\n",
                    seed, mx, sum / (double)r.perr.size(), r.perr.back(),
                    hd, r.pair_fixes, r.corr_fixes);
    }
    std::printf("\nPORT VERIFICATION - RNG stream check "
                "(CPython random.Random):\n");
    {
        PyRandom r1; r1.seed(11);
        std::printf("  Random(11).random() x4:");
        for (int i = 0; i < 4; i++) std::printf(" %.17g", r1.random());
        std::printf("\n");
        PyRandom r2; r2.seed(11);
        std::printf("  Random(11).gauss(0,1) x4:");
        for (int i = 0; i < 4; i++) std::printf(" %.17g", r2.gauss(0, 1));
        std::printf("\n");
    }
    std::printf("\nPORT VERIFICATION - true clearance recomputed "
                "%.6f m (Python build: %.6f m)\n",
                true_clear, TRUE_CLEAR_PY);
    return 0;
}
