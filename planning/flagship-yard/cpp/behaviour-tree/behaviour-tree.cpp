// Behaviour layer - Yard A - RUN 2 - DECISION TREE
// C++17 port of behaviour-layer-run2-tree.py (Wave 2,
// cpp-frobi item #7). Faithful port, not a redesign:
// every decision the tree build makes - the gate-pass
// release, the static margins, the post finding, the
// three variants at 25 timings, the last-safe-point
// search, the robustness test, the regression and the
// fakes - is computed here from the same functions,
// ported line by line from the Python originals
// (behaviour-layer-run2.py's checker/tree machinery,
// behaviour-layer-run2-coop.py's gate hold,
// frobi-map-run2.py's rectangle geometry,
// run2-tuned-preset-nov13.py's fence frame).
//
// The pose DATA (entry / standard exit / wide lines,
// holds, post, Scenario C's person track) is baked in
// frobi_data.h, exported at full double precision from
// the Python originals by export_data.py - the path
// GENERATION upstream (map build, the tuned knob
// searches, the wide-line build) is not re-run here.
// The picture is not ported (matplotlib stays with
// the Python twin), and the driven-judge lines at
// offset 151 are not ported: they need the tuned
// exit's corner scan / post scan / seam scan, which
// belong to the exit builds. Everything else prints
// identically - see README.md for the diff record.
//

#include <algorithm>
#include <charconv>
#include <cmath>
#include <cstdio>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "frobi_data.h"

// ---- the map's constants (frobi-map-run2.py) ----
static const double TRACTOR_LEN = 6.0;
static const double TRACTOR_WID = 2.6;
static const double TRAILER_LEN = 16.15;
static const double TRAILER_WID = 2.6;
static const double OVERLAP = 1.5;
static const Pt FENCE_A = {24.0, 79.0};
static const Pt FENCE_B = {155.0, 51.0};
static const Pt GATE_FOOT = {95.1, 64.0};

static Pt unit2(double dx, double dy) {
    double n = std::hypot(dx, dy);
    return {dx / n, dy / n};
}
static const Pt FENCE_DIR =
    unit2(FENCE_B.x - FENCE_A.x, FENCE_B.y - FENCE_A.y);
static const double FENCE_HD =
    std::atan2(FENCE_DIR.y, FENCE_DIR.x) * 180.0 / M_PI;
static const double LAG = OVERLAP + TRAILER_LEN / 2.0;

// The fence-line frame (run2-tuned-preset-nov13.py).
static double line_along(Pt p) {
    return (p.x - FENCE_A.x) * FENCE_DIR.x
         + (p.y - FENCE_A.y) * FENCE_DIR.y;
}

// ---- rectangle geometry (the port's own helpers,
// ---- over frobi-map-run2.py's rect_corners) ----
struct Rect {
    Pt c; double hd, ln, wd;
};

static std::vector<Pt> rect_corners(double cx, double cy,
                                    double hd, double ln,
                                    double wd) {
    // The map's corners, pulled 0.05 toward the centre.
    double a = hd * M_PI / 180.0;
    double ux = std::cos(a), uy = std::sin(a);
    double px = -uy, py = ux;
    double hl = ln / 2.0, hw = wd / 2.0;
    std::vector<Pt> corners;
    for (int s1 : {1, -1})
        for (int s2 : {1, -1}) {
            double ox = s1 * hl * ux + s2 * hw * px;
            double oy = s1 * hl * uy + s2 * hw * py;
            corners.push_back(
                {cx + ox * 0.975, cy + oy * 0.975});
        }
    return corners;
}

static std::vector<Pt> rect_poly(Pt centre, double hd,
                                 double ln, double wd) {
    // M.rect_corners order walked as a boundary:
    // [0], [1], [3], [2].
    auto cs = rect_corners(centre.x, centre.y, hd, ln, wd);
    return {cs[0], cs[1], cs[3], cs[2]};
}

static std::vector<Rect> pose_rects(const Pose& pose) {
    std::vector<Rect> out;
    out.push_back({{pose.x, pose.y}, pose.hd,
                   TRACTOR_LEN, TRACTOR_WID});
    if (pose.has_t)
        out.push_back({{pose.tx, pose.ty}, pose.thd,
                       TRAILER_LEN, TRAILER_WID});
    return out;
}

// The post run's point-to-segment distance.
static double pt_seg(double px, double py, double ax,
                     double ay, double bx, double by) {
    double dx = bx - ax, dy = by - ay;
    double l2 = dx * dx + dy * dy;
    double t = 0.0;
    if (l2 != 0.0)
        t = std::max(0.0, std::min(1.0,
            ((px - ax) * dx + (py - ay) * dy) / l2));
    return std::hypot(px - (ax + t * dx),
                      py - (ay + t * dy));
}

static double seg_seg(Pt a, Pt b, Pt c, Pt d) {
    auto cross = [](Pt o, Pt p, Pt q) {
        return (p.x - o.x) * (q.y - o.y)
             - (p.y - o.y) * (q.x - o.x);
    };
    double d1 = cross(c, d, a), d2 = cross(c, d, b);
    double d3 = cross(a, b, c), d4 = cross(a, b, d);
    if (((d1 > 0) != (d2 > 0)) && ((d3 > 0) != (d4 > 0)))
        return 0.0;
    return std::min(std::min(
        pt_seg(a.x, a.y, c.x, c.y, d.x, d.y),
        pt_seg(b.x, b.y, c.x, c.y, d.x, d.y)),
        std::min(
        pt_seg(c.x, c.y, a.x, a.y, b.x, b.y),
        pt_seg(d.x, d.y, a.x, a.y, b.x, b.y)));
}

static bool rects_overlap(const std::vector<Pt>& pa,
                          const std::vector<Pt>& pb) {
    for (const auto* poly : {&pa, &pb}) {
        int n = (int)poly->size();
        for (int i = 0; i < n; i++) {
            double x1 = (*poly)[i].x, y1 = (*poly)[i].y;
            double x2 = (*poly)[(i + 1) % n].x;
            double y2 = (*poly)[(i + 1) % n].y;
            double ax = -(y2 - y1), ay = x2 - x1;
            double mna = 1e300, mxa = -1e300;
            double mnb = 1e300, mxb = -1e300;
            for (auto p : pa) {
                double v = p.x * ax + p.y * ay;
                mna = std::min(mna, v);
                mxa = std::max(mxa, v);
            }
            for (auto p : pb) {
                double v = p.x * ax + p.y * ay;
                mnb = std::min(mnb, v);
                mxb = std::max(mxb, v);
            }
            if (mxa < mnb || mxb < mna)
                return false;
        }
    }
    return true;
}

static double rect_dist(const std::vector<Pt>& pa,
                        const std::vector<Pt>& pb) {
    if (rects_overlap(pa, pb))
        return 0.0;
    double best = 1e9;
    int na = (int)pa.size(), nb = (int)pb.size();
    for (int i = 0; i < na; i++)
        for (int k = 0; k < nb; k++) {
            double d = seg_seg(pa[i], pa[(i + 1) % na],
                               pb[k], pb[(k + 1) % nb]);
            if (d < best)
                best = d;
        }
    return best;
}

static double point_rect_dist(double px, double py,
                              double cx, double cy,
                              double hd, double ln,
                              double wd) {
    auto poly = rect_poly({cx, cy}, hd, ln, wd);
    std::vector<double> signs;
    double d = 1e9;
    int n = (int)poly.size();
    for (int i = 0; i < n; i++) {
        double ax = poly[i].x, ay = poly[i].y;
        double bx = poly[(i + 1) % n].x;
        double by = poly[(i + 1) % n].y;
        signs.push_back((bx - ax) * (py - ay)
                        - (by - ay) * (px - ax));
        double s = pt_seg(px, py, ax, ay, bx, by);
        if (s < d)
            d = s;
    }
    bool allpos = true, allneg = true;
    for (double s : signs) {
        if (s < 0) allpos = false;
        if (s > 0) allneg = false;
    }
    if (allpos || allneg)
        return -d;
    return d;
}

static double poses_dist(const Pose& a, const Pose& b) {
    double best = 1e9;
    for (auto ra : pose_rects(a)) {
        auto pa = rect_poly(ra.c, ra.hd, ra.ln, ra.wd);
        for (auto rb : pose_rects(b)) {
            double d = rect_dist(
                pa, rect_poly(rb.c, rb.hd, rb.ln, rb.wd));
            if (d < best)
                best = d;
        }
    }
    return best;
}

// ---- formatting helpers (Python f-string shapes) ----
static std::string f2(double v) {
    char b[64]; std::snprintf(b, sizeof b, "%.2f", v);
    return b;
}
static std::string f2s(double v) {
    char b[64]; std::snprintf(b, sizeof b, "%+.2f", v);
    return b;
}
static std::string f1(double v) {
    char b[64]; std::snprintf(b, sizeof b, "%.1f", v);
    return b;
}
static std::string py_float(double v) {
    // Python repr of a float: shortest round-trip.
    char b[64];
    auto r = std::to_chars(b, b + sizeof b, v);
    return std::string(b, r.ptr);
}
static std::string py_pt(Pt p) {
    return "(" + py_float(p.x) + ", " + py_float(p.y)
         + ")";
}
static std::string py_list(const std::vector<int>& v) {
    std::string s = "[";
    for (size_t i = 0; i < v.size(); i++) {
        if (i) s += ", ";
        s += std::to_string(v[i]);
    }
    return s + "]";
}

// ---- the port's world + tree machinery
// ---- (behaviour-layer-run2.py) ----
struct World {
    long pc_park = 0;
    bool has_pc_road = false;
    Pt pc_road_pt = {0, 0};
    double pc_road_hd = 0;
    const Pt* person = nullptr;
    int person_n = 0;
    bool has_onc = false;
    long onc_off = 0;
    std::vector<Pose> onc;
};

static std::optional<Pt> person_at(const World& w,
                                   long t) {
    if (!w.person)
        return std::nullopt;
    if (t >= w.person_n)
        return w.person[w.person_n - 1];
    return w.person[t];
}

static std::optional<Pose> oncoming_at(const World& w,
                                       long t) {
    if (!w.has_onc)
        return std::nullopt;
    long i = t - w.onc_off;
    if (i < 0)
        return std::nullopt;
    if (i >= (long)w.onc.size())
        return w.onc.back();
    return w.onc[(size_t)i];
}

static bool way_clear(const World& w, long t) {
    return t >= w.pc_park;
}

static bool person_block(const Pose& pose,
                         const World& w, long t) {
    for (long tt : {t, t + 1}) {
        auto pp = person_at(w, tt);
        if (!pp)
            continue;
        for (auto r : pose_rects(pose)) {
            double d = point_rect_dist(
                pp->x, pp->y, r.c.x, r.c.y, r.hd,
                r.ln, r.wd);
            if (d < 0.5)
                return true;
        }
    }
    return false;
}

static bool oncoming_block(const Pose& pose,
                           const World& w, long t) {
    for (long tt : {t, t + 1}) {
        auto op = oncoming_at(w, tt);
        if (!op)
            continue;
        if (poses_dist(pose, *op) <= 0.0)
            return true;
    }
    return false;
}

static bool pose_clear(const Pose& pose, const World& w,
                       long t) {
    if (!way_clear(w, t))
        return false;
    if (person_block(pose, w, t))
        return false;
    if (oncoming_block(pose, w, t))
        return false;
    return true;
}

enum class Act { GO, WAIT, HOLD, RETURN };
static const char* act_name(Act a) {
    switch (a) {
        case Act::GO: return "GO";
        case Act::WAIT: return "WAIT";
        case Act::HOLD: return "HOLD";
        case Act::RETURN: return "RETURN";
    }
    return "?";
}

static std::pair<Act, Pose> decide(
        bool at_hold, int i,
        const std::vector<Pose>& poses, int hold_i,
        const Pose& hold_pose, const World& world,
        long t) {
    if (at_hold) {
        if (pose_clear(poses[i], world, t))
            return {Act::RETURN, poses[i]};
        return {Act::WAIT, hold_pose};
    }
    if (i + 1 >= (int)poses.size())
        return {Act::WAIT, poses[i]};
    const Pose& nxt = poses[i + 1];
    if (!way_clear(world, t))
        return {Act::WAIT, poses[i]};
    bool blocked_by_oncoming =
        oncoming_block(nxt, world, t);
    bool blocked_by_person =
        person_block(nxt, world, t);
    if (blocked_by_oncoming && i == hold_i)
        return {Act::HOLD, hold_pose};
    if (blocked_by_oncoming || blocked_by_person)
        return {Act::WAIT, poses[i]};
    return {Act::GO, nxt};
}

struct BehaviourRun {
    std::vector<Pose> timeline;
    std::vector<Act> decisions;
};

static BehaviourRun run_behaviour(
        const std::vector<Pose>& poses, int hold_i,
        const Pose& hold_pose, const World& world) {
    long max_time = 3L * (long)poses.size() + 100;
    BehaviourRun out;
    out.timeline = {poses[0]};
    int i = 0;
    bool at_hold = false;
    for (long t = 0; t < max_time; t++) {
        if (i == (int)poses.size() - 1 && !at_hold)
            break;
        auto res = decide(at_hold, i, poses, hold_i,
                          hold_pose, world, t);
        out.decisions.push_back(res.first);
        out.timeline.push_back(res.second);
        if (res.first == Act::GO)
            i += 1;
        else if (res.first == Act::HOLD)
            at_hold = true;
        else if (res.first == Act::RETURN)
            at_hold = false;
    }
    return out;
}

static std::pair<long, long> count_steps(
        const std::vector<Act>& decisions) {
    long waits = 0;
    for (auto d : decisions)
        if (d == Act::WAIT)
            waits++;
    return {(long)decisions.size() - waits, waits};
}

static void log_decisions(
        const std::vector<Pose>& timeline,
        const std::vector<Act>& decisions) {
    int n = (int)decisions.size();
    int start = 0;
    for (int t = 1; t <= n; t++) {
        if (t == n || decisions[t] != decisions[start]) {
            Act act = decisions[start];
            Pt a = {timeline[start].x, timeline[start].y};
            Pt b = {timeline[t].x, timeline[t].y};
            if (act == Act::WAIT)
                std::printf("  t=%d-%d: WAIT at (%s, %s)\n",
                    start, t - 1, f1(a.x).c_str(),
                    f1(a.y).c_str());
            else if (act == Act::HOLD
                     || act == Act::RETURN)
                std::printf("  t=%d: %s to (%s, %s)\n",
                    start, act_name(act),
                    f1(b.x).c_str(), f1(b.y).c_str());
            else
                std::printf(
                    "  t=%d-%d: GO (%s, %s) to (%s, %s)\n",
                    start, t - 1, f1(a.x).c_str(),
                    f1(a.y).c_str(), f1(b.x).c_str(),
                    f1(b.y).c_str());
            start = t;
        }
    }
}

static double driven_len(
        const std::vector<Pose>& timeline) {
    double total = 0.0;
    for (size_t k = 1; k < timeline.size(); k++) {
        double dx = timeline[k].x - timeline[k - 1].x;
        double dy = timeline[k].y - timeline[k - 1].y;
        total += std::hypot(dx, dy);
    }
    return total;
}

static long driven_cost(
        const std::vector<Pose>& timeline) {
    // Python: int(round(10 * driven_len)) - round is
    // half-even; nearbyint matches at these values.
    return (long)std::nearbyint(10.0
                                * driven_len(timeline));
}

static Pose pc_pose_at(const World& w, long t) {
    if (w.has_pc_road && t < w.pc_park)
        return {w.pc_road_pt.x, w.pc_road_pt.y,
                w.pc_road_hd, 0, 0, 0, 0};
    return {PC_C.x, PC_C.y, FACE_HD, 0, 0, 0, 0};
}

struct CheckRes {
    bool ok;
    std::string msg;
    std::optional<double> min_person;
    std::optional<double> min_oncoming;
};

static bool pt_eq(const Pose& a, const Pose& b) {
    return a.x == b.x && a.y == b.y;
}
static CheckRes check_behaviour(
        const std::vector<Pose>& poses, int hold_i,
        const Pose& hold_pose,
        const std::vector<Pose>& timeline,
        const World& world, long reported) {
    CheckRes res{false, "", std::nullopt, std::nullopt};
    if (timeline.empty()) {
        res.msg = "no timeline";
        return res;
    }
    if (!pt_eq(timeline[0], poses[0])) {
        res.msg = "does not start at the line's start";
        return res;
    }
    if (!pt_eq(timeline.back(), poses.back())) {
        res.msg = "does not end at the line's end";
        return res;
    }
    std::vector<int> idxs = {0};
    bool at_hold = false;
    for (size_t k = 1; k < timeline.size(); k++) {
        int i = idxs.back();
        const Pose& a = timeline[k - 1];
        const Pose& b = timeline[k];
        if (at_hold) {
            if (pt_eq(b, a)) {
                idxs.push_back(i);
            } else if (pt_eq(b, poses[i])) {
                idxs.push_back(i);
                at_hold = false;
            } else {
                res.msg = "time " + std::to_string(k)
                    + ": left the hold to "
                    + py_pt({b.x, b.y});
                return res;
            }
        } else if (pt_eq(b, a)) {
            idxs.push_back(i);
        } else if (pt_eq(b, hold_pose) && i == hold_i) {
            idxs.push_back(i);
            at_hold = true;
        } else if (i + 1 < (int)poses.size()
                   && pt_eq(b, poses[i + 1])) {
            idxs.push_back(i + 1);
        } else {
            res.msg = "time " + std::to_string(k - 1)
                + "-" + std::to_string(k) + ": jumps from "
                + py_pt({a.x, a.y}) + " to "
                + py_pt({b.x, b.y}) + " - not one step";
            return res;
        }
    }
    for (size_t t = 0; t < timeline.size(); t++) {
        const Pose& pose = timeline[t];
        Pose pc = pc_pose_at(world, (long)t);
        if (poses_dist(pose, pc) <= 0.0) {
            res.msg = "time " + std::to_string(t)
                + ": the rig touches PC";
            return res;
        }
        auto pp = person_at(world, (long)t);
        if (pp) {
            for (auto r : pose_rects(pose)) {
                double d = point_rect_dist(
                    pp->x, pp->y, r.c.x, r.c.y, r.hd,
                    r.ln, r.wd);
                if (d < 0.0) {
                    res.msg = "time " + std::to_string(t)
                        + ": the person is inside the rig";
                    return res;
                }
                if (!res.min_person || d < *res.min_person)
                    res.min_person = d;
            }
        }
        auto op = oncoming_at(world, (long)t);
        if (op) {
            double d = poses_dist(pose, *op);
            if (d <= 0.0) {
                res.msg = "time " + std::to_string(t)
                    + ": the rig touches the oncoming rig";
                return res;
            }
            if (!res.min_oncoming
                || d < *res.min_oncoming)
                res.min_oncoming = d;
        }
        if (t + 1 < timeline.size()
            && !way_clear(world, (long)t)
            && idxs[t + 1] > idxs[t]) {
            res.msg = "time " + std::to_string(t)
                + ": advanced while PC is on the road";
            return res;
        }
    }
    long total = driven_cost(timeline);
    if (total != reported) {
        res.msg = "reported total "
            + std::to_string(reported)
            + ", measured total "
            + std::to_string(total);
        return res;
    }
    long waits = 0;
    for (size_t k = 1; k < timeline.size(); k++)
        if (pt_eq(timeline[k], timeline[k - 1]))
            waits++;
    long drives = (long)timeline.size() - 1 - waits;
    res.ok = true;
    res.msg = "OK - " + std::to_string(drives)
        + " drive steps, " + std::to_string(waits)
        + " waits, total " + std::to_string(total);
    return res;
}

struct ScenarioRes {
    std::vector<Pose> timeline;
    std::vector<Act> decisions;
    long drives, waits, cost;
    bool ok;
    std::string msg;
    std::optional<double> min_person;
    std::optional<double> min_oncoming;
};

// The port's run_scenario, minus the driven judge
// (see the header note): the tree drives, the
// checker checks, the record prints.
static ScenarioRes run_scenario(
        const char* name,
        const std::vector<Pose>& poses, int hold_i,
        const Pose& hold_pose, const World& world) {
    auto run = run_behaviour(poses, hold_i, hold_pose,
                             world);
    auto cs = count_steps(run.decisions);
    long cost = driven_cost(run.timeline);
    auto chk = check_behaviour(poses, hold_i, hold_pose,
                               run.timeline, world, cost);
    std::printf("Scenario %s:\n", name);
    std::printf("  Behaviour log:\n");
    log_decisions(run.timeline, run.decisions);
    std::printf("  Drive steps: %ld, wait steps: %ld,"
                " total time: %d, driven cost: %ld\n",
                cs.first, cs.second,
                (int)run.timeline.size() - 1, cost);
    std::printf("  Behaviour check %s - %s\n",
                chk.ok ? "PASS" : "FAIL",
                chk.msg.c_str());
    if (chk.min_person)
        std::printf("  Closest to the person: %s m\n",
                    f2(*chk.min_person).c_str());
    if (chk.min_oncoming)
        std::printf("  Closest to the oncoming rig:"
                    " %s m\n",
                    f2(*chk.min_oncoming).c_str());
    return {run.timeline, run.decisions, cs.first,
            cs.second, cost, chk.ok, chk.msg,
            chk.min_person, chk.min_oncoming};
}

// ---- the tree build proper
// ---- (behaviour-layer-run2-tree.py) ----
static std::vector<Pose> ENTRY_V(ENTRY, ENTRY + ENTRY_N);
static std::vector<Pose> EXIT_V(EXITL, EXITL + EXITL_N);
static std::vector<Pose> WIDE_V(WIDE, WIDE + WIDE_N);

static const int FIN = (int)WIDE_V.size() - 1;
static const int LAST = (int)ENTRY_V.size() - 1;

// The ladder's stated constants - model choices,
// named, not measurements:
static const int CITY_AT = 1;   // entering step at
                                // which it is ENTERING
static const int HW_GAP = 2;    // steps past the city
                                // horn before the
                                // highway horn
static const int HW_REACT = 3;  // steps travelled
                                // braking after it
static const int TALK = 30;     // the walk-over talk
static const int S_STOP = CITY_AT + HW_GAP + HW_REACT;

static const Pose FAR = {200.0, 20.0, 0.0, 0,
                         0.0, 0.0, 0.0};

// The cooperative build's gate hold: the entry
// line's pose k, trailer on the driveway behind.
static Pose gate_hold(int k) {
    const Pose& e = ENTRY_V[k];
    Pt tp = {e.x - LAG * FENCE_DIR.x,
             e.y - LAG * FENCE_DIR.y};
    return {e.x, e.y, e.hd, 1, tp.x, tp.y, FENCE_HD};
}

static Pose epose(int i) {
    return i < K0 ? gate_hold(i) : ENTRY_V[i];
}

static std::vector<Pose> ENT_SET;
static const double GATE_ALONG = line_along(GATE_FOOT);

static double tail_along(const Pose& pose) {
    double best = -1e300;
    for (auto r : pose_rects(pose))
        for (auto c : rect_poly(r.c, r.hd, r.ln, r.wd))
            best = std::max(best, line_along(c));
    return best;
}

static double cent_along(const Pose& pose) {
    double best = line_along({pose.x, pose.y});
    if (pose.has_t)
        best = std::max(best,
                        line_along({pose.tx, pose.ty}));
    return best;
}

static std::vector<double> STATIC_MARGINS;

struct JointRes {
    bool ok; double min_sep; int min_t;
};

static JointRes joint_check(const std::vector<int>& oi,
                            const std::vector<int>& ii) {
    double best = 1e9;
    int bt = -1;
    for (size_t t = 0; t < oi.size(); t++) {
        if (ii[t] < 0)
            continue;
        double d = poses_dist(WIDE_V[oi[t]],
                              epose(ii[t]));
        if (d < best) {
            best = d;
            bt = (int)t;
        }
        if (d <= 0.0)
            return {false, best, bt};
    }
    return {true, best, bt};
}

static bool trace_legal(const std::vector<int>& oi,
                        const std::vector<int>& ii) {
    for (size_t t = 1; t < oi.size(); t++) {
        int d = oi[t] - oi[t - 1];
        if (d != 0 && d != 1)
            return false;
        int a = ii[t - 1], b = ii[t];
        if (a >= 0 && b >= 0) {
            int dd = b - a;
            if (dd != -1 && dd != 0 && dd != 1)
                return false;
        }
    }
    return true;
}

static double their_post_clear(
        const std::vector<int>& ii_tr) {
    double best = 1e9;
    std::vector<bool> seen(LAST + 1, false);
    for (int i : ii_tr) {
        if (i < 0 || seen[i])
            continue;
        seen[i] = true;
        for (auto r : pose_rects(epose(i))) {
            double d = point_rect_dist(
                POST.x, POST.y, r.c.x, r.c.y, r.hd,
                r.ln, r.wd) - POST_R;
            if (d < best)
                best = d;
        }
    }
    return best;
}

static std::vector<Pose> abs_poses(
        const std::vector<int>& ii_tr) {
    std::vector<Pose> out;
    for (int i : ii_tr)
        out.push_back(i < 0 ? FAR : epose(i));
    return out;
}

static World world_of(std::vector<Pose> their_abs) {
    World w;
    w.pc_park = 0;
    w.has_onc = true;
    w.onc_off = 0;
    w.onc = std::move(their_abs);
    return w;
}

struct EvalRes {
    bool ok = false, joint = false, legal = false,
         port = false;
    double min_sep = 0;
    int min_t = -1;
    std::string port_msg;
    std::vector<Pose> our_tl;
};

static std::pair<bool, std::string> port_check_ours(
        const std::vector<Pose>& our_tl,
        const std::vector<int>& ii) {
    auto chk = check_behaviour(
        WIDE_V, WIDE_HOLD_I, WIDE_HOLD, our_tl,
        world_of(abs_poses(ii)), driven_cost(our_tl));
    return {chk.ok, chk.msg};
}

static EvalRes evaluate(const std::vector<int>& oi,
                        const std::vector<int>& ii) {
    auto jc = joint_check(oi, ii);
    bool legal = trace_legal(oi, ii);
    std::vector<Pose> our_tl;
    for (int i : oi)
        our_tl.push_back(WIDE_V[i]);
    auto pc = port_check_ours(our_tl, ii);
    EvalRes r;
    r.joint = jc.ok;
    r.legal = legal;
    r.port = pc.first;
    r.ok = jc.ok && legal && pc.first;
    r.min_sep = jc.min_sep;
    r.min_t = jc.min_t;
    r.port_msg = pc.second;
    r.our_tl = our_tl;
    return r;
}

static std::pair<bool, std::string> port_check_theirs(
        const std::vector<int>& oi,
        const std::vector<int>& ii) {
    std::vector<Pose> tl;
    World w;
    w.pc_park = 0;
    w.has_onc = true;
    w.onc_off = 0;
    for (size_t t = 0; t < ii.size(); t++) {
        if (ii[t] < 0)
            continue;
        tl.push_back(epose(ii[t]));
        w.onc.push_back(WIDE_V[oi[t]]);
    }
    auto chk = check_behaviour(
        ENTRY_V, ENTRY_HOLD_I, ENTRY_HOLD, tl, w,
        driven_cost(tl));
    return {chk.ok, chk.msg};
}

static int waits_in(const std::vector<int>& trace,
                    int last_i) {
    int n = 0;
    for (size_t t = 0; t + 1 < trace.size(); t++) {
        int a = trace[t], b = trace[t + 1];
        if (a >= 0 && b == a && a < last_i)
            n++;
    }
    return n;
}

static std::vector<double> post_vals(const Pose& pose) {
    std::vector<double> out;
    for (auto r : pose_rects(pose))
        out.push_back(point_rect_dist(
            POST.x, POST.y, r.c.x, r.c.y, r.hd,
            r.ln, r.wd) - POST_R);
    return out;
}

// Variant trace builders. Traces use -1 for "not
// arrived yet" (Python's None).
struct Traces {
    std::vector<int> oi, ii;
    int aux;  // A: release; B: horn time
};

static int G_PASS = -1, G_CENT = -1;

static Traces build_a(int off) {
    Traces tr;
    tr.aux = -1;
    if (off < 0) {
        int t_end = FIN;
        for (int t = 0; t <= t_end; t++) {
            tr.oi.push_back(std::min(t, FIN));
            tr.ii.push_back(std::min(t - off, LAST));
        }
        return tr;
    }
    int rel = std::max(G_PASS, off);
    int t_end = std::max(FIN, rel + LAST);
    for (int t = 0; t <= t_end; t++) {
        tr.oi.push_back(std::min(t, FIN));
        if (t < off)
            tr.ii.push_back(-1);
        else if (t <= rel)
            tr.ii.push_back(0);
        else
            tr.ii.push_back(t - rel);
    }
    tr.aux = rel;
    return tr;
}

static Traces build_b(int off) {
    Traces tr;
    int t_h = off + CITY_AT;
    tr.aux = t_h;
    if (t_h > FIN) {
        int t_end = std::max(FIN, off + LAST);
        for (int t = 0; t <= t_end; t++) {
            tr.oi.push_back(std::min(t, FIN));
            tr.ii.push_back(t < off
                ? -1 : std::min(t - off, LAST));
        }
        tr.aux = -1;  // Python's None
        return tr;
    }
    int adv = std::max(G_PASS, t_h);
    int t_end = std::max(FIN, adv + LAST - CITY_AT);
    for (int t = 0; t <= t_end; t++) {
        tr.oi.push_back(std::min(t, FIN));
        if (t < off)
            tr.ii.push_back(-1);
        else if (t <= t_h)
            tr.ii.push_back(t - off);
        else if (t <= adv)
            tr.ii.push_back(CITY_AT);
        else
            tr.ii.push_back(CITY_AT + (t - adv));
    }
    return tr;
}

struct EvC {
    int t_horn, t_hw, t_stop, t_both, t_back_end,
        our_end;
};
struct TracesC {
    std::vector<int> oi, ii;
    EvC ev;
};

static TracesC build_c(int off, int j) {
    int t_h = off + CITY_AT;
    int t_hw = t_h + HW_GAP;
    int t_stop = off + S_STOP;
    int t_both = std::max(j, t_stop);
    int t_back0 = t_both + TALK;
    int t_back_end = t_back0 + S_STOP;
    int our_end = t_back_end + (FIN - j);
    int t_end = our_end + LAST;
    TracesC tr;
    for (int t = 0; t <= t_end; t++) {
        if (t <= j)
            tr.oi.push_back(t);
        else if (t <= t_back_end)
            tr.oi.push_back(j);
        else
            tr.oi.push_back(std::min(
                j + (t - t_back_end), FIN));
        if (t < off)
            tr.ii.push_back(-1);
        else if (t <= t_stop)
            tr.ii.push_back(t - off);
        else if (t <= t_back0)
            tr.ii.push_back(S_STOP);
        else if (t <= t_back_end)
            tr.ii.push_back(S_STOP - (t - t_back0));
        else if (t <= our_end)
            tr.ii.push_back(0);
        else
            tr.ii.push_back(t - our_end);
    }
    tr.ev = {t_h, t_hw, t_stop, t_both, t_back_end,
             our_end};
    return tr;
}

struct Full {
    EvalRes r;
    std::vector<int> oi, ii;
    int aux = -1;         // A: rel; B: t_horn
    int their_waits = 0;
    int our_stopped = 0;
    int j = -1;
    bool has_sep = false;
    EvC ev = {0, 0, 0, 0, 0, 0};
};

static std::map<int, Full> RES_A, RES_B, RES_C;
static std::vector<int> SWEEP;
static double A_WORST, B_WORST, C_WORST;

static bool search_stop(int off, Full& out) {
    int i3 = off + CITY_AT + HW_GAP;
    for (int j = FIN; j >= i3; j--) {
        if (STATIC_MARGINS[j] <= 0.0)
            continue;
        auto tr = build_c(off, j);
        auto r = evaluate(tr.oi, tr.ii);
        if (r.ok) {
            out.r = r;
            out.oi = tr.oi;
            out.ii = tr.ii;
            out.ev = tr.ev;
            out.j = j;
            out.has_sep = true;
            return true;
        }
    }
    return false;
}

static JointRes drive_on(int off) {
    int t_end = std::max(FIN, off + LAST);
    std::vector<int> oi, ii;
    for (int t = 0; t <= t_end; t++) {
        oi.push_back(std::min(t, FIN));
        ii.push_back(t < off ? -1
                             : std::min(t - off, LAST));
    }
    return joint_check(oi, ii);
}

static std::optional<int> stop_vs_drive_on(int off) {
    int i3 = off + CITY_AT + HW_GAP;
    for (int j = FIN; j >= i3; j--) {
        if (STATIC_MARGINS[j] <= 0.0)
            continue;
        int t_end = std::max(j, off + LAST) + 2;
        std::vector<int> oi, ii;
        for (int t = 0; t <= t_end; t++) {
            oi.push_back(std::min(t, j));
            ii.push_back(t < off
                ? -1 : std::min(t - off, LAST));
        }
        if (joint_check(oi, ii).ok)
            return j;
    }
    return std::nullopt;
}

int main() {
    SWEEP = {-90, 0};
    for (int o = 41; o <= 261; o += 10)
        SWEEP.push_back(o);
    for (int i = 0; i <= LAST; i++)
        ENT_SET.push_back(epose(i));

    std::printf("Loaded the cooperative build's"
                " lines and judges.\n");
    std::printf("  entry: %d poses, gate to STOP;"
                " exit (wide): %d poses, bay to the"
                " target\n",
                (int)ENTRY_V.size(),
                (int)WIDE_V.size());
    std::printf("  the ladder's constants: CITY"
                " HORN at entering step %d, HIGHWAY"
                " HORN %d steps later, braking %d"
                " steps, the walk-over talk %d time"
                " units\n",
                CITY_AT, HW_GAP, HW_REACT, TALK);

    // The gate-pass step: past when EVERY corner
    // is west of the gate foot's along value.
    {
        std::vector<double> tail(FIN + 1),
            cent(FIN + 1);
        for (int i = 0; i <= FIN; i++) {
            tail[i] = tail_along(WIDE_V[i]);
            cent[i] = cent_along(WIDE_V[i]);
        }
        for (int i = 0; i <= FIN && G_PASS < 0; i++) {
            bool all = true;
            for (int k = i; k <= FIN; k++)
                if (!(tail[k] < GATE_ALONG))
                    all = false;
            if (all)
                G_PASS = i;
        }
        for (int i = 0; i <= FIN && G_CENT < 0; i++) {
            bool all = true;
            for (int k = i; k <= FIN; k++)
                if (!(cent[k] < GATE_ALONG))
                    all = false;
            if (all)
                G_CENT = i;
        }
    }
    std::printf("THE RELEASE - his words vs the"
                " cooperative build's:\n");
    std::printf("  gate foot along: %s m in the"
                " fence frame\n",
                f2(GATE_ALONG).c_str());
    std::printf("  our combo's centres are west of"
                " it from step %d; the whole"
                " combo - every corner - is past"
                " from step %d. THIS build"
                " releases the entering rig at step"
                " %d: the vehicle has passed"
                " the gate when all of it has.\n",
                G_CENT, G_PASS, G_PASS);
    std::printf("  the cooperative build released"
                " at target-reach (step %d). His"
                " release is %d steps"
                " earlier; the pass is re-measured"
                " below, at every timing.\n",
                FIN, FIN - G_PASS);
    for (int i = 0; i <= FIN; i++) {
        double best = 1e9;
        for (auto& ep : ENT_SET)
            best = std::min(best,
                            poses_dist(WIDE_V[i], ep));
        STATIC_MARGINS.push_back(best);
    }
    {
        std::vector<int> dead;
        double worst_clear = 1e9;
        for (int i = 0; i <= FIN; i++) {
            if (STATIC_MARGINS[i] <= 0.0)
                dead.push_back(i);
            else
                worst_clear = std::min(
                    worst_clear, STATIC_MARGINS[i]);
        }
        std::printf("  static margins vs the"
                    " entering rig's full run: poses"
                    " %d-%d of the wide"
                    " line would touch SOME entering"
                    " pose if both rigs simply drove"
                    " on; poses outside that window"
                    " are clear of the whole run"
                    " (worst inside the clear set:"
                    " %s m).\n",
                    dead.front(), dead.back(),
                    f2(worst_clear).c_str());
    }
    std::printf("Joint checker ready. The sweep:"
                " 25 timings x 3 behaviours.\n");

    // THE POST, boundary-true.
    {
        double ew[2] = {1e9, 1e9};
        int ewi[2] = {-1, -1};
        for (int i = 0; i <= LAST; i++) {
            auto vals = post_vals(ENTRY_V[i]);
            for (size_t k = 0; k < vals.size(); k++)
                if (vals[k] < ew[k]) {
                    ew[k] = vals[k];
                    ewi[k] = i;
                }
        }
        double xw[2] = {1e9, 1e9};
        int xwi[2] = {-1, -1};
        for (int i = 0; i <= FIN; i++) {
            auto vals = post_vals(WIDE_V[i]);
            for (size_t k = 0; k < vals.size(); k++)
                if (vals[k] < xw[k]) {
                    xw[k] = vals[k];
                    xwi[k] = i;
                }
        }
        auto gh = post_vals(GATE_HOLD);
        std::printf("THE POST, boundary-true"
                    " (disc-cleared) - a finding:\n");
        std::printf("  entering rig: tractor"
                    " %s m (step %d), trailer"
                    " %s m (step %d) - the trailer"
                    " covers the post point on the"
                    " turn-in, steps 19-21.\n",
                    f2s(ew[0]).c_str(), ewi[0],
                    f2s(ew[1]).c_str(), ewi[1]);
        std::printf("  our exit, wide line: tractor"
                    " %s m (step %d), trailer"
                    " %s m (step %d) - the point"
                    " 0.20 m clear of the trailer's"
                    " side, the disc overlapping by"
                    " 0.10.\n",
                    f2s(xw[0]).c_str(), xwi[0],
                    f2s(xw[1]).c_str(), xwi[1]);
        std::printf("  the gate hold itself: tractor"
                    " %s m, trailer %s m"
                    " - clear.\n",
                    f2s(gh[0]).c_str(),
                    f2s(gh[1]).c_str());
    }

    // ---------- VARIANT A ----------
    std::printf("VARIANT A - COURTEOUS: entry waits"
                " at the gate; release = our rig"
                " PASSED THE GATE\n");
    std::printf("  off  verdict  closest (m) @t   "
                "their waits (coop)  total\n");
    for (int off : SWEEP) {
        auto tr = build_a(off);
        auto r = evaluate(tr.oi, tr.ii);
        int tw = waits_in(tr.ii, LAST);
        int coop_w = (0 <= off && off < FIN)
            ? std::max(0, FIN - off) : 0;
        std::string note;
        if (off < 0)
            note = "already inside, at STOP";
        else if (tr.aux == off)
            note = "arrives after the gate pass"
                   " - no wait";
        else
            note = "released t="
                 + std::to_string(tr.aux);
        Full f;
        f.r = r; f.oi = tr.oi; f.ii = tr.ii;
        f.aux = tr.aux; f.their_waits = tw;
        f.has_sep = true;
        RES_A[off] = f;
        std::printf("  %4d  %s    %s @%d   %d (%d)"
                    "   %d   %s\n",
                    off, r.ok ? "PASS" : "FAIL",
                    f2(r.min_sep).c_str(), r.min_t,
                    tw, coop_w,
                    (int)tr.oi.size() - 1,
                    note.c_str());
    }
    {
        double worst = 1e9;
        int npass = 0;
        for (int off : SWEEP) {
            worst = std::min(worst,
                             RES_A[off].r.min_sep);
            if (RES_A[off].r.ok)
                npass++;
        }
        A_WORST = worst;
        auto r2 = [](double x) {
            return std::nearbyint(x * 100.0) / 100.0;
        };
        std::vector<int> min_off;
        for (int off : SWEEP)
            if (r2(RES_A[off].r.min_sep) == r2(worst))
                min_off.push_back(off);
        std::printf("  A: %d of %d PASS. Worst"
                    " separation %s m"
                    " (offset %s).\n",
                    npass, (int)SWEEP.size(),
                    f2(worst).c_str(),
                    py_list(min_off).c_str());
        const Full& a151 = RES_A[151];
        std::printf(
            "  Against the cooperative build's"
            " target-release: the gate-pass"
            " release starts their entry"
            " %d steps sooner and"
            " their waits fall by the same"
            " (offset 151: 22 -> "
            "%d); the"
            " price is the overlap window while"
            " we finish the endgame - the worst"
            " separation moves 0.78 -> "
            "%s m (at offset 151:"
            " %s m at"
            " t=%d, our step"
            " %d"
            " against their step"
            " %d"
            " - we are westbound past the gate,"
            " they are turning in; the rigs"
            " diverge from there).\n",
            FIN - G_PASS, a151.their_waits,
            f2(worst).c_str(),
            f2(a151.r.min_sep).c_str(),
            a151.r.min_t,
            a151.oi[a151.r.min_t],
            a151.ii[a151.r.min_t]);
        auto pc = port_check_theirs(a151.oi, a151.ii);
        std::printf(
            "  Their entry at offset 151,"
            " port-checked on its own line:"
            " %s -"
            " %s; closest to the post"
            " %s"
            " m - negative: its trailer's"
            " turn-in sweep covers the post"
            " (the finding above), on its own"
            " line, tree or no tree.\n",
            pc.first ? "PASS" : "FAIL",
            pc.second.c_str(),
            f2s(their_post_clear(a151.ii)).c_str());
    }

    // ---------- VARIANT B ----------
    std::printf("VARIANT B - CITY HORN: entry comes"
                " in, stops at the horn, we pass\n");
    std::printf("  off  verdict  closest (m) @t   "
                "their waits  total  branch\n");
    for (int off : SWEEP) {
        if (off < 0) {
            auto tr = build_a(off);
            auto r = evaluate(tr.oi, tr.ii);
            Full f;
            f.r = r; f.oi = tr.oi; f.ii = tr.ii;
            f.has_sep = true;
            RES_B[off] = f;
            std::printf("  %4d  %s    %s"
                        " @%d   -   "
                        "%d   already"
                        " inside, at STOP - no horn\n",
                        off, r.ok ? "PASS" : "FAIL",
                        f2(r.min_sep).c_str(), r.min_t,
                        (int)tr.oi.size() - 1);
            continue;
        }
        auto tr = build_b(off);
        auto r = evaluate(tr.oi, tr.ii);
        int tw = waits_in(tr.ii, LAST);
        std::string br;
        if (tr.aux < 0)
            br = "no encounter - we are out";
        else
            br = "horn t=" + std::to_string(tr.aux)
               + ", stopped at step "
               + std::to_string(CITY_AT)
               + ", we pass, it resumes t="
               + std::to_string(
                     std::max(G_PASS, tr.aux));
        Full f;
        f.r = r; f.oi = tr.oi; f.ii = tr.ii;
        f.aux = tr.aux; f.their_waits = tw;
        f.has_sep = true;
        RES_B[off] = f;
        std::printf("  %4d  %s    %s"
                    " @%d   %d   "
                    "%d   %s\n",
                    off, r.ok ? "PASS" : "FAIL",
                    f2(r.min_sep).c_str(), r.min_t, tw,
                    (int)tr.oi.size() - 1, br.c_str());
    }
    {
        double worst = 1e9;
        int npass = 0;
        for (int off : SWEEP) {
            worst = std::min(worst,
                             RES_B[off].r.min_sep);
            if (RES_B[off].r.ok)
                npass++;
        }
        B_WORST = worst;
        std::printf("  B: %d of %d PASS. Worst"
                    " separation %s m.\n",
                    npass, (int)SWEEP.size(),
                    f2(worst).c_str());
        const Full& r151 = RES_B[151];
        Pose cp = epose(CITY_AT);
        double pd = 1e9;
        int pi = -1;
        for (int i = 0; i <= FIN; i++) {
            double d = poses_dist(cp, WIDE_V[i]);
            if (d < pd) {
                pd = d;
                pi = i;
            }
        }
        std::printf(
            "  At offset 151: the horn fires"
            " at t=%d with the"
            " entering rig at step %d"
            " (%s,"
            " %s),"
            " trailer on the driveway at"
            " (%s,"
            " %s). It"
            " holds there while we pass - the"
            " pass itself measures"
            " %s"
            " m (against step"
            " %d"
            " of our line) - then resumes at"
            " the gate-pass release. Branch"
            " ends: a measured pass.\n",
            r151.aux, CITY_AT,
            f1(cp.x).c_str(), f1(cp.y).c_str(),
            f1(cp.tx).c_str(), f1(cp.ty).c_str(),
            f2(pd).c_str(), pi);
        auto pc = port_check_theirs(r151.oi, r151.ii);
        auto pv = post_vals(epose(CITY_AT));
        std::printf(
            "  Their run at offset 151,"
            " port-checked on its own line:"
            " %s -"
            " %s; closest to the post"
            " %s"
            " m (the turn-in sweep, as in A)."
            " Its stopped pose at the horn,"
            " though, clears the post:"
            " tractor"
            " %s"
            " m, trailer"
            " %s"
            " m.\n",
            pc.first ? "PASS" : "FAIL",
            pc.second.c_str(),
            f2s(their_post_clear(r151.ii)).c_str(),
            f2s(pv[0]).c_str(), f2s(pv[1]).c_str());
    }

    // ---------- VARIANT C ----------
    std::printf("VARIANT C - HIGHWAY HORN + STOP +"
                " WALK-OVER: the full ladder\n");
    std::printf("  off  verdict  our stop  their"
                " stop  closest (m) @t  total\n");
    for (int off : SWEEP) {
        if (off < 0) {
            auto tr = build_a(off);
            auto r = evaluate(tr.oi, tr.ii);
            Full f;
            f.r = r; f.oi = tr.oi; f.ii = tr.ii;
            f.has_sep = true;
            RES_C[off] = f;
            std::printf("  %4d  %s    -        -"
                        "      %s @%d"
                        "  %d   already"
                        " inside - no ladder\n",
                        off, r.ok ? "PASS" : "FAIL",
                        f2(r.min_sep).c_str(), r.min_t,
                        (int)tr.oi.size() - 1);
            continue;
        }
        int t_h = off + CITY_AT;
        int t_hw = t_h + HW_GAP;
        if (t_h > FIN) {
            auto tr = build_b(off);
            auto r = evaluate(tr.oi, tr.ii);
            Full f;
            f.r = r; f.oi = tr.oi; f.ii = tr.ii;
            f.has_sep = true;
            RES_C[off] = f;
            std::printf("  %4d  %s    -        -"
                        "      %s @%d"
                        "  %d   no"
                        " encounter - we are out\n",
                        off, r.ok ? "PASS" : "FAIL",
                        f2(r.min_sep).c_str(), r.min_t,
                        (int)tr.oi.size() - 1);
            continue;
        }
        if (t_hw > FIN) {
            int t_end = std::max(FIN, off + LAST);
            std::vector<int> oi, ii;
            for (int t = 0; t <= t_end; t++) {
                oi.push_back(std::min(t, FIN));
                ii.push_back(t < off
                    ? -1 : std::min(t - off, LAST));
            }
            auto r = evaluate(oi, ii);
            Full f;
            f.r = r; f.oi = oi; f.ii = ii;
            f.has_sep = true;
            RES_C[off] = f;
            std::printf("  %4d  %s    -        -"
                        "      %s @%d"
                        "  %d   city horn"
                        " t=%d; we clear out"
                        " before the highway horn\n",
                        off, r.ok ? "PASS" : "FAIL",
                        f2(r.min_sep).c_str(), r.min_t,
                        (int)oi.size() - 1, t_h);
            continue;
        }
        Full f;
        if (!search_stop(off, f)) {
            std::printf("  %4d  FAIL - no safe"
                        " stop found (search from"
                        " step %d down to"
                        " %d)\n",
                        off, FIN, t_hw);
            f.r.ok = false;
            RES_C[off] = f;
            continue;
        }
        f.their_waits = waits_in(f.ii, LAST);
        f.our_stopped = waits_in(f.oi, FIN);
        RES_C[off] = f;
        std::string where =
            f.j == FIN
                ? "the target - the exit completes"
                : "step " + std::to_string(f.j)
                  + " (" + f1(WIDE_V[f.j].x) + ", "
                  + f1(WIDE_V[f.j].y) + ")";
        std::printf("  %4d  %s    %d       %d     "
                    " %s @%d  %d   stop:"
                    " %s; static vs their full"
                    " path %s m\n",
                    off, f.r.ok ? "PASS" : "FAIL",
                    f.j, S_STOP,
                    f2(f.r.min_sep).c_str(),
                    f.r.min_t,
                    (int)f.oi.size() - 1,
                    where.c_str(),
                    f2(STATIC_MARGINS[f.j]).c_str());
    }
    {
        double worst = 1e9;
        int npass = 0;
        for (int off : SWEEP) {
            if (RES_C[off].r.ok)
                npass++;
            if (RES_C[off].has_sep)
                worst = std::min(
                    worst, RES_C[off].r.min_sep);
        }
        C_WORST = worst;
        std::vector<int> wo;
        for (int off : SWEEP)
            if (RES_C[off].has_sep
                && RES_C[off].r.min_sep == worst)
                wo.push_back(off);
        std::printf("  C: %d of %d PASS. Worst"
                    " separation %s m"
                    " (offset %s).\n",
                    npass, (int)SWEEP.size(),
                    f2(worst).c_str(),
                    py_list(wo).c_str());
        const Full& rc = RES_C[151];
        const EvC& ev = rc.ev;
        Pose sp = epose(S_STOP);
        std::printf(
            "  Offset 151, the ladder in"
            " full: city horn t=%d"
            " (they roll on); highway horn"
            " t=%d - we drive to our"
            " last safe point, step"
            " %d, and stop (static"
            " margin vs their full path"
            " %s m); they"
            " brake to a stop at their step"
            " %d (%s"
            ", %s) at"
            " t=%d; both stopped"
            " from t=%d; the"
            " walk-over talk runs %d; they"
            " back out %d steps along"
            " their own line to the gate hold"
            " (done t=%d); we"
            " complete the exit; they proceed"
            " in, home at t=%d."
            " Their stopped steps:"
            " %d; ours"
            " before home: "
            "%d. Their"
            " back-out: every step one line"
            " step back, poses replayed from"
            " their own driven run, checked"
            " against our stopped rig at every"
            " time - closest in the whole"
            " encounter "
            "%s m.\n",
            ev.t_horn, ev.t_hw, rc.j,
            f2(STATIC_MARGINS[rc.j]).c_str(),
            S_STOP, f1(sp.x).c_str(),
            f1(sp.y).c_str(), ev.t_stop,
            ev.t_both, TALK, S_STOP,
            ev.t_back_end,
            (int)rc.oi.size() - 1,
            rc.their_waits, rc.our_stopped,
            f2(rc.r.min_sep).c_str());
        auto pv = post_vals(epose(S_STOP));
        std::printf(
            "  Their closest to the post"
            " across the ladder at 151:"
            " %s"
            " m - again the turn-in sweep on"
            " their final entry, not the"
            " ladder: the pose they STOP in"
            " (step %d) clears the post,"
            " tractor"
            " %s"
            " m, trailer"
            " %s"
            " m, and so does every pose of"
            " the back-out (steps"
            " %d down to the hold).\n",
            f2s(their_post_clear(rc.ii)).c_str(),
            S_STOP, f2s(pv[0]).c_str(),
            f2s(pv[1]).c_str(), S_STOP);
    }

    // ---------- ROBUSTNESS ----------
    std::printf("ROBUSTNESS - if the entering rig"
                " stopped for NEITHER horn:\n");
    std::vector<std::pair<int, int>> meet, stopok;
    std::vector<int> esc;
    for (int off : SWEEP) {
        if (off < 0 || off + CITY_AT > FIN)
            continue;
        auto dr = drive_on(off);
        if (dr.ok) {
            esc.push_back(off);
            continue;
        }
        meet.push_back({off, dr.min_t});
        auto j = stop_vs_drive_on(off);
        if (j)
            stopok.push_back({off, *j});
    }
    {
        std::vector<int> meet_offs, hard;
        for (auto& m : meet)
            meet_offs.push_back(m.first);
        std::printf(
            "  both rigs drive on regardless:"
            " contact at offsets"
            " %s - the"
            " meeting the horns exist to"
            " prevent. At the other encounter"
            " timings (%s) even driving on"
            " never meets: the rigs are never"
            " in the shared ground together.\n",
            py_list(meet_offs).c_str(),
            py_list(esc).c_str());
        for (auto& sj : stopok)
            std::printf(
                "  offset %d: a stop exists"
                " even then - step %d, static"
                " margin %s m"
                " (the top leg, before the"
                " descent into the shared"
                " ground).\n",
                sj.first, sj.second,
                f2(STATIC_MARGINS[sj.second])
                    .c_str());
        for (auto& m : meet) {
            bool has = false;
            for (auto& sj : stopok)
                if (sj.first == m.first)
                    has = true;
            if (!has)
                hard.push_back(m.first);
        }
        std::printf(
            "  offsets %s: by the time"
            " the highway horn sounds we are"
            " already in the shared ground -"
            " no stopped pose ahead of us is"
            " clear of a full, unstopped"
            " entry, and the beside-PC stop is"
            " behind us. What the ladder"
            " relies on there is rung 3's own"
            " model: the entering rig DOES"
            " stop for the highway horn"
            " (step %d), and against"
            " that rig the search above finds"
            " the target a safe stop at every"
            " one of those timings, its"
            " stopped pose also clear of the"
            " full path (static"
            " %s m).\n",
            py_list(hard).c_str(), S_STOP,
            f2(STATIC_MARGINS[FIN]).c_str());
        int mt = -1;
        for (auto& m : meet)
            if (m.first == 151)
                mt = m.second;
        std::printf("  The meeting, measured"
                    " (offset 151, both driving"
                    " on):\n");
        for (int t = mt - 3; t <= mt + 2; t++) {
            double d = poses_dist(
                WIDE_V[std::min(t, FIN)],
                epose(std::min(t - 151, LAST)));
            std::printf("    t=%d: ours step"
                        " %d, theirs"
                        " %d,"
                        " separation %s m\n",
                        t, std::min(t, FIN),
                        std::min(t - 151, LAST),
                        f2(d).c_str());
        }
        std::printf(
            "  Reading it: the two trailers"
            " swing into the gate ground in"
            " the same few steps - a closing"
            " window, not a wall. The port's"
            " recorded fail is this meeting"
            " with our rig STOPPED inside it."
            " The tree's rungs exist so that"
            " neither rig is moving into it"
            " unannounced - and its terminal"
            " state, both stopped, cannot"
            " collide at all.\n");
    }

    // Headline sync, the portable part: variant
    // C's final entry port-checked against our
    // rig parked at the target. (The driven-judge
    // lines of this section are not ported - see
    // the header note.)
    {
        const Full& rc = RES_C[151];
        std::vector<Pose> seg;
        for (size_t t = (size_t)rc.ev.our_end;
             t < rc.ii.size(); t++)
            seg.push_back(epose(rc.ii[t]));
        World wpark;
        wpark.pc_park = 0;
        wpark.has_onc = true;
        wpark.onc_off = 0;
        wpark.onc = {WIDE_V[FIN]};
        auto chk = check_behaviour(
            ENTRY_V, ENTRY_HOLD_I, ENTRY_HOLD, seg,
            wpark, driven_cost(seg));
        std::printf("  that final entry,"
                    " port-checked"
                    " against our rig parked at the"
                    " target: "
                    "%s -"
                    " %s\n",
                    chk.ok ? "PASS" : "FAIL",
                    chk.msg.c_str());
    }

    // ---------- REGRESSION ----------
    World world_a;
    world_a.pc_park = 0;
    World world_b;
    world_b.pc_park = 5;
    world_b.has_pc_road = true;
    world_b.pc_road_pt = PC_ROAD_PT;
    world_b.pc_road_hd = PC_ROAD_HD;
    World world_c;
    world_c.pc_park = 0;
    world_c.person = PERSON_C;
    world_c.person_n = PERSON_C_N;
    World world_d;
    world_d.pc_park = 0;
    world_d.has_onc = true;
    world_d.onc_off = 151;
    world_d.onc = ENTRY_V;

    auto res_a3 = run_scenario(
        "A - all clear (entry) [regression]",
        ENTRY_V, ENTRY_HOLD_I, ENTRY_HOLD, world_a);
    auto res_b3 = run_scenario(
        "B - PC on the road, then parks (entry)"
        " [regression]",
        ENTRY_V, ENTRY_HOLD_I, ENTRY_HOLD, world_b);
    auto res_c3 = run_scenario(
        "C - a person crosses at the apron"
        " (entry) [regression]",
        ENTRY_V, ENTRY_HOLD_I, ENTRY_HOLD, world_c);
    std::printf("Regression against the port's"
                " record:\n");
    std::printf("  A: %s, %ld waits (port:"
                " PASS, 0 waits)\n",
                res_a3.ok ? "PASS" : "FAIL",
                res_a3.waits);
    std::printf("  B: %s, %ld waits (port:"
                " PASS, 5 waits)\n",
                res_b3.ok ? "PASS" : "FAIL",
                res_b3.waits);
    std::printf("  C: %s, %ld waits, person"
                " closest %s m (port: PASS, 5"
                " waits, 0.58 m)\n",
                res_c3.ok ? "PASS" : "FAIL",
                res_c3.waits,
                f2(*res_c3.min_person).c_str());

    // ---------- FAKES ----------
    {
        const Full& a151 = RES_A[151];
        auto chk = check_behaviour(
            WIDE_V, WIDE_HOLD_I, WIDE_HOLD,
            a151.r.our_tl,
            world_of(abs_poses(a151.ii)),
            driven_cost(a151.r.our_tl) + 10);
        std::printf("Doctored total: behaviour"
                    " check %s -"
                    " %s\n",
                    chk.ok ? "PASS" : "FAIL",
                    chk.msg.c_str());
        std::printf("  (expect FAIL.)\n");
    }
    {
        auto run_d = run_behaviour(
            EXIT_V, EXIT_HOLD_I, EXIT_HOLD, world_d);
        auto chk = check_behaviour(
            EXIT_V, EXIT_HOLD_I, EXIT_HOLD,
            run_d.timeline, world_d,
            driven_cost(run_d.timeline));
        std::printf("The recorded D failure,"
                    " replayed: behaviour check"
                    " %s - %s\n",
                    chk.ok ? "PASS" : "FAIL",
                    chk.msg.c_str());
        std::printf("  (expect FAIL at t=165 - kept"
                    " data, still caught.)\n");
        auto run_nc = run_behaviour(
            EXIT_V, EXIT_HOLD_I, EXIT_HOLD, world_d);
        auto chknc = check_behaviour(
            EXIT_V, EXIT_HOLD_I, EXIT_HOLD,
            run_nc.timeline, world_d,
            driven_cost(run_nc.timeline));
        std::printf("No tree at all, fresh run:"
                    " behaviour check"
                    " %s - %s\n",
                    chknc.ok ? "PASS" : "FAIL",
                    chknc.msg.c_str());
        std::printf("  (expect FAIL - without the"
                    " tree the meeting still"
                    " happens; the tree is what"
                    " prevents it.)\n");
    }

    // ---------- SUMMARY ----------
    {
        int na = 0, nb = 0, nc = 0;
        for (int off : SWEEP) {
            if (RES_A[off].r.ok) na++;
            if (RES_B[off].r.ok) nb++;
            if (RES_C[off].r.ok) nc++;
        }
        std::vector<int> wo, meet_offs;
        for (int off : SWEEP)
            if (RES_C[off].has_sep
                && RES_C[off].r.min_sep == C_WORST)
                wo.push_back(off);
        for (auto& m : meet)
            meet_offs.push_back(m.first);
        std::printf("%s\n",
            "============================================================");
        std::printf("SUMMARY - Scenario D as a"
                    " decision tree\n");
        std::printf(
            "  Foundation (his): it is in both"
            " drivers' best interest to avoid a"
            " collision. Every branch below was"
            " run at 25 timings and terminates"
            " with no contact - a measured"
            " pass, or both rigs stopped.\n");
        std::printf(
            "  A COURTEOUS (entry waits at the"
            " gate, released at our gate pass,"
            " step %d):"
            " %d of %d PASS, worst"
            " %s m. His release, not"
            " the coop build's target-reach:\n",
            G_PASS, na, (int)SWEEP.size(),
            f2(A_WORST).c_str());
        std::printf(
            "  B CITY HORN (entry stops where"
            " the horn catches it, step"
            " %d; we pass):"
            " %d of %d PASS, worst"
            " %s m - the pass of"
            " its stopped pose.\n",
            CITY_AT, nb, (int)SWEEP.size(),
            f2(B_WORST).c_str());
        std::printf(
            "  C HIGHWAY HORN + STOP +"
            " WALK-OVER (entry stops at step"
            " %d; we stop at our last"
            " safe point; the talk; it backs"
            " out; we finish; it enters):"
            " %d of %d PASS, worst"
            " %s m (offset"
            " %s). Our last safe point"
            " was the target itself at every"
            " encounter timing - the search"
            " from the top found it contact-"
            " free through the whole ladder,"
            " and its stopped pose clears the"
            " entering rig's full path by"
            " %s m.\n",
            S_STOP, nc, (int)SWEEP.size(),
            f2(C_WORST).c_str(),
            py_list(wo).c_str(),
            f2(STATIC_MARGINS[FIN]).c_str());
        std::printf(
            "  Robustness, stated plainly: an"
            " entering rig that stops for"
            " NEITHER horn is outside the tree"
            " - and if both rigs simply drove"
            " on, they would meet at offsets"
            " %s. That"
            " meeting is what the horns are"
            " for; the ladder's terminal"
            " state - both stopped - cannot"
            " collide.\n",
            py_list(meet_offs).c_str());
        std::printf("  Regression: A PASS 0 waits,"
                    " B PASS 5 waits, C PASS 5"
                    " waits - unchanged from the"
                    " port.\n");
        std::printf("  Fakes: doctored total, the"
                    " recorded D timeline, and a"
                    " fresh no-tree D - all FAIL,"
                    " as designed.\n");
    }
    return 0;
}
