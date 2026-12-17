# WITHDRAWN (Nov 13, 19:47, user's correction): this build drove the
# entry path backwards. There is no reverse to exit - the only reverse
# at this yard is the entry back-up into B7. 'Reverse-engineer' meant
# the TURNS mirrored (entry right, exit left). See the WITHDRAWAL note
# in resurvey/run2-results-nov13.md. Kept on disk, struck, as record.
#!/usr/bin/env python3
"""
run2-exit-post-reversed-nov13.py - the exit
REVERSE-ENGINEERED FROM THE ENTRY build
(Nov 13, 19:27, his change of base: "Go back
and look at the build we did for the entry
and stop and back up into B7, and
reverse-engineer that to exit."). This
replaces the endgame-patching construction
that was in this file - stopped on his
instruction before it was recorded; it never
produced a clean build. The tuned east-side
loop (run2-tuned-exit-nov13.py) and the post
runs stand untouched in their own files.

THE DERIVATION (segment by segment):
  entry back-up, STOP -> B7 (reverse gear,
    one straight 44.18 m segment)
    <-> exit opening: B7 -> STOP, forward
        along the same line.
  entry north arc R10 (west leg -> STOP,
    arriving heading north)
    <-> exit: STOP -> east leg, the arc
        reversed. NOTE THE JOINT: in the
        entry the truck changed GEAR at STOP
        (forward in, reverse out, still facing
        north). Driven forward in reverse
        order, the exit changes HEADING at
        STOP by ~175 deg - a conflict the
        entry never faced. Built exactly as
        derived, measured, and reported - not
        quietly rerouted.
  entry west leg <-> exit east leg.
  entry bottom arc R10 <-> exit bottom arc
    reversed (east leg -> north leg).
  entry south leg x = 113, past PC on its
    west side <-> exit north leg, PC still
    on the west side (clearance measured -
    the northbound PC leg is a place the
    entry's direction never stressed the
    trailer the same way).
  entry R20 bend + parallel run + R10
    alignment turn at the gate
    <-> exit: bend reversed, parallel run
        westbound to START, then his endgame
        out: the bigger right swerve (searched
        up from 3 m), a straight at the pass
        height, and ONE HARD LEFT - the
        entry's opening alignment turn
        reversed - past the post on the
        driver side to the target
        (66.19, 74.68), 100 ft out.

OBJECTIVE (his): maximise the TRAILER's
post clearance with everything else clean
on the TRUE-LINE judges: fence lines
uncrossed, 0 corners past the 7.0 m road
edge, articulation peak under 50 deg, the
follower reaching the target on pavement.
The STOP joint's own peak is reported
separately (incl. / excl.) - it belongs to
the derivation's conflict, not to the line.

Judges: the post run's (true lines; raster
contacts named, not counted), the seam
scan, and a PC clearance scan (corner to
PC cell centre minus the half diagonal,
labelled an approximation; hard contacts
counted by the corner scan as usual).
Prior-build lessons: one arc over drifts;
trailer judged first; the entry's own
geometry is the template for this line.
"""

import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TN = _load("tuned_preset", "run2-tuned-preset-nov13.py")
F = _load("post_fixed", "run2-exit-post-fixed-nov13.py")
P = F.P
E = P.E
M = P.M
T = P.T

GATE_ALONG = P.GATE_ALONG
GATE_OFF = P.GATE_OFF
POST = P.POST
TARGET = (66.19, 74.68)
POST_ALONG = GATE_ALONG + 1.83
START_ALONG = T.line_along(M.START_PT)

U = (-M.FENCE_DIR[0], -M.FENCE_DIR[1])


def _pt(along, off):
    return (M.FENCE_A[0] + along * M.FENCE_DIR[0]
            + off * M.FENCE_N[0],
            M.FENCE_A[1] + along * M.FENCE_DIR[1]
            + off * M.FENCE_N[1])


def _rot(w, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (w[0] * c - w[1] * s,
            w[0] * s + w[1] * c)


def _nl(w):
    return (-w[1], w[0])


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def reversed_entry_pts():
    """The exit's derived centreline: B7 ->
    STOP (the back-up line forward), then
    the tuned entry's points reversed,
    STOP -> START. Returns (pts, joint_i)
    where joint_i is the STOP index."""
    seg1 = M.straight_pts(M.B7_PT[0], M.B7_PT[1],
                          M.STOP_PT[0], M.STOP_PT[1])
    entry = TN.build_tuned_preset()
    seg2 = list(reversed(entry))
    pts = list(seg1)
    for p in seg2:
        if math.hypot(p[0] - pts[-1][0],
                      p[1] - pts[-1][1]) > 1e-9:
            pts.append(p)
    return pts, len(seg1) - 1


def _arc_end(A, radius, delta_deg):
    v = _rot(U, delta_deg)
    k = (radius * (_nl(U)[0] - _nl(v)[0]),
         radius * (_nl(U)[1] - _nl(v)[1]))
    return (A[0] + k[0], A[1] + k[1]), v


def solve_delta(A, radius):
    """Solve the hard-left turn angle so the
    exit ray from the arc's end passes
    exactly through TARGET (the entry bend's
    solve, mirrored). (delta, B, v) or
    None."""
    def g(d):
        B, v = _arc_end(A, radius, d)
        return _cross(v, (TARGET[0] - B[0],
                          TARGET[1] - B[1]))
    lo, hi = 0.5, 40.0
    glo, ghi = g(lo), g(hi)
    if glo * ghi > 0:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        gm = g(mid)
        if glo * gm <= 0:
            hi = mid
        else:
            lo, glo = mid, gm
    d = 0.5 * (lo + hi)
    B, v = _arc_end(A, radius, d)
    run = ((TARGET[0] - B[0]) * v[0]
           + (TARGET[1] - B[1]) * v[1])
    if run < 6.0:
        return None
    return d, B, v


def build_exit(amp=3.0, radius=10.0, a_a=50.0,
               o_rel=4.6, front_R=8.0):
    """The derived line (B7 -> STOP -> entry
    reversed -> START), then the endgame:
    swerve bump onto the pass height, a
    straight, the one hard-left arc at along
    a_a, and the exit run to the target.
    (pts, info) or (None, reason)."""
    base, joint_i = reversed_entry_pts()
    o_abs = GATE_OFF + o_rel
    A = _pt(a_a, o_abs)
    sol = solve_delta(A, radius)
    if sol is None:
        return None, "no delta solves the target"
    delta, B, v = sol
    # endgame spine from START (along ~69.8,
    # off 1.31, the corridor's south side):
    # a gentle westward climb, the swerve
    # bump on the climb, then onto the
    # straight line at o_abs, approached
    # along U into A. First version put the
    # bump apex 4 m west of START at the full
    # pass height + amp (off 8.9) - a wall,
    # not a bump: ~175 deg trailer fold and
    # the jog/band blown in every trial.
    climb = _pt(START_ALONG - 7.0, 2.0)
    apexb = _pt(START_ALONG - 12.0, 2.0)
    apex = (apexb[0] + amp * M.FENCE_N[0],
            apexb[1] + amp * M.FENCE_N[1])
    pre = (A[0] - 5.0 * U[0], A[1] - 5.0 * U[1])
    sp = [M.START_PT, climb, apex, pre, A]
    merged, _ = E.merge_spine(sp)
    eg, _ = E.fillet_path(merged, front_R)
    pts = list(base)
    for p in eg[1:]:
        if math.hypot(p[0] - pts[-1][0],
                      p[1] - pts[-1][1]) > 1e-9:
            pts.append(p)
    joint2 = len(pts) - 1   # the A index
    O = (A[0] + radius * _nl(U)[0],
         A[1] + radius * _nl(U)[1])
    phi0 = math.atan2(A[1] - O[1], A[0] - O[0])
    steps = max(1, int(round(
        radius * math.radians(delta) / 1.0)))
    for kk in range(1, steps + 1):
        phi = phi0 + math.radians(delta) * kk / steps
        pts.append((O[0] + radius * math.cos(phi),
                    O[1] + radius * math.sin(phi)))
    pts += M.straight_pts(pts[-1][0], pts[-1][1],
                          TARGET[0], TARGET[1])
    if pts[-1] != TARGET:
        pts.append(TARGET)
    ded = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - ded[-1][0],
                      p[1] - ded[-1][1]) > 1e-9:
            ded.append(p)
    run = ((TARGET[0] - B[0]) * v[0]
           + (TARGET[1] - B[1]) * v[1])
    info = {"delta": delta, "run": run,
            "joint_i": joint_i, "A": A,
            "joint2": joint2}
    return ded, info


def pc_scan(pts, heads):
    """Approximate clearance to the parked
    combo: min over steps of (trailer/tractor
    corner to nearest PC cell centre) minus
    the cell half-diagonal 0.71 m. Labelled
    an approximation; the corner scan's hard
    count is the contact judge."""
    cells = list(M.PC)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    best = {"tractor": (1e9, None),
            "trailer": (1e9, None)}

    def scan(veh, i, cx, cy, hd, ln, wd):
        for c in M.rect_corners(cx, cy, hd, ln, wd):
            d = min(math.hypot(c[0] - (cc[0] + 0.5),
                               c[1] - (cc[1] + 0.5))
                    for cc in cells)
            if d - 0.71 < best[veh][0]:
                best[veh] = (d - 0.71, i)

    for i, (p, h) in enumerate(zip(pts, heads)):
        scan("tractor", i, p[0], p[1], h,
             M.TRACTOR_LEN, M.TRACTOR_WID)
    for i, (p, h) in enumerate(zip(t_pts, t_heads)):
        if p is None:
            continue
        scan("trailer", i, p[0], p[1], h,
             M.TRAILER_LEN, M.TRAILER_WID)
    return best


def tail_scan(pts, heads):
    """The trailer tail vs the south line,
    west of the gate foot, from step 140 on
    (the endgame phase): START sits only
    1.31 m off that line, so any climb swings
    the 16 m trailer's tail across it. The
    inherited west scan's window missed
    these corners; measured directly here.
    Returns (worst offset, (vehicle, step))."""
    t_pts, t_heads = M.trailer_follow(pts, heads)
    worst = (0.0, None)
    for veh, pp_, hh, ln, wd in (
            ("trailer", t_pts, t_heads,
             M.TRAILER_LEN, M.TRAILER_WID),
            ("tractor", pts, heads,
             M.TRACTOR_LEN, M.TRACTOR_WID)):
        for i, (p, h) in enumerate(zip(pp_, hh)):
            if p is None or i < 140:
                continue
            for c in M.rect_corners(p[0], p[1], h,
                                    ln, wd):
                if T.line_along(c) >= GATE_ALONG:
                    continue
                o = T.line_offset(c)
                if o < worst[0]:
                    worst = (o, (veh, i))
    return worst


def judge_exit(pts, o_rel, joint_i):
    pp = _pt(POST_ALONG, GATE_OFF + o_rel)
    j = P.judge(pts, pp)
    heads = M.headings_of(pts)
    seam = P.seam_scan(pts, heads)
    pc = pc_scan(pts, heads)
    j["tail"] = tail_scan(pts, heads)
    # articulation peaks from GEOMETRY (path
    # tangents), not M.headings_of: that
    # helper returns scaled, unwrapped values
    # whose differences corrupt a direct
    # subtraction (a phantom constant 116 deg
    # across the parallel run in the first
    # trials). The judges' own combo peak is
    # printed alongside as a cross-check.
    t_pts, t_heads = M.trailer_follow(pts, heads)

    def _tangents(pp_):
        out = []
        for i in range(len(pp_)):
            a = pp_[max(0, i - 1)]
            b = pp_[min(len(pp_) - 1, i + 1)]
            out.append(math.atan2(b[1] - a[1],
                                  b[0] - a[0]))
        return out

    th = _tangents(pts)
    rh = _tangents([p if p is not None else pts[i]
                    for i, p in enumerate(t_pts)])
    # Three peak numbers, honestly separated:
    # the docked-start transient (steps < 20,
    # the trailer still in/behind the bay -
    # the tuned loop's named artefact class),
    # the STOP joint's turnaround fold and
    # its ~11-step swing decay (the
    # derivation's conflict), and the LINE's
    # own peak everywhere else.
    peak_in, peak_ex = 0.0, 0.0
    arg_in = None
    shadow = 0.0
    for i in range(len(pts)):
        if t_pts[i] is None:
            continue
        a = abs(math.degrees(E.clamp_angle(
            th[i] - rh[i])))
        if a > peak_in:
            peak_in, arg_in = a, i
        if joint_i <= i <= joint_i + 16 and a > shadow:
            shadow = a
        if i >= 20 and (i < joint_i - 2
                        or i > joint_i + 16) \
                and a > peak_ex:
            peak_ex = a
    j["pc"] = pc
    j["peak_ex_joint"] = peak_ex
    j["peak_in_joint"] = peak_in
    j["peak_in_step"] = arg_in
    j["joint_shadow"] = shadow
    # The bar (his, true-line): fence lines
    # uncrossed (jog), 0 corners past the
    # 7.0 m road edge (seam), post missed by
    # both, line peak (excl. the STOP joint)
    # <= 50 deg. The west scan's single
    # constant contact - one tractor corner
    # 0.40 m past the line's extension AT the
    # START point, the gate-mouth straddle
    # fixed by the derivation - is printed in
    # every trial line and named in the
    # record; it does not vary with the knobs
    # and is not counted in the bar.
    clean = (j["scan"]["jog_tractor"][0] <= 0.0
             and j["scan"]["jog_trailer"][0] <= 0.0
             and len(seam) == 0
             and j["post"]["tractor"][0] >= 0.0
             and j["post"]["trailer"][0] >= 0.0
             and peak_ex <= 50.0)
    return j, seam, clean


TRIALS = []
RESULTS = {}


def trial(tag, desc, **kw):
    pts, info = build_exit(**kw)
    if pts is None:
        TRIALS.append((tag, desc, info))
        print(f"  [{tag}] {desc} -> {info}")
        return None
    j, seam, clean = judge_exit(
        pts, kw.get("o_rel", 4.6), info["joint_i"])
    s = j["scan"]
    pt_, pi = j["post"]["tractor"]
    pr, pj = j["post"]["trailer"]
    line = (f"{j['steps']} steps, cost {j['cost']};"
            f" joint fold {j['combo'][2]:.1f} deg"
            f" at step {j['combo'][3]} (judges),"
            f" line peak excl joint/docked"
            f" {j['peak_ex_joint']:.1f};"
            f" delta {info['delta']:.1f} deg,"
            f" run {info['run']:.1f} m;"
            f" post tractor {pt_:+.2f} (step {pi}),"
            f" trailer {pr:+.2f} (step {pj});"
            f" jog worst {s['jog_tractor'][0]:+.2f}/"
            f"{s['jog_trailer'][0]:+.2f};"
            f" west crossed {j['west']['crossed']};"
            f" tail south of the line"
            f" {j['tail'][0]:+.2f} at {j['tail'][1]};"
            f" seam past {len(seam)};"
            f" PC approx tractor"
            f" {j['pc']['tractor'][0]:+.2f}, trailer"
            f" {j['pc']['trailer'][0]:+.2f};"
            f" raster grass {s['grass']}, curb"
            f" {s['curb']}, hard {s['hard']};"
            f" clean {clean}")
    TRIALS.append((tag, desc, line))
    print(f"  [{tag}] {desc} -> {line}")
    RESULTS[tag] = {"kw": kw, "pts": pts, "j": j,
                    "seam": seam, "clean": clean,
                    "info": info}
    return RESULTS[tag]


def best_clean():
    cands = [r for r in RESULTS.values()
             if r["clean"]]
    if not cands:
        return None
    return max(cands, key=lambda r: (
        r["j"]["post"]["trailer"][0],
        r["j"]["post"]["tractor"][0],
        -r["j"]["cost"]))


def best_line():
    """The best endgame on the derived line:
    everything the KNOBS control is clean
    (jog uncrossed, seam 0, post missed);
    the line peak and the joint fold are
    properties of the derivation itself,
    reported, not ranked. Cheapest wins."""
    cands = [r for r in RESULTS.values()
             if r["j"]["scan"]["jog_tractor"][0] <= 0.0
             and r["j"]["scan"]["jog_trailer"][0] <= 0.0
             and len(r["seam"]) == 0
             and r["j"]["post"]["trailer"][0] >= 0.0]
    if not cands:
        return None
    return min(cands, key=lambda r: r["j"]["cost"])


def main():
    print("=" * 64)
    print("DIAGNOSTIC D0 - the reversed entry"
          " alone (B7 -> STOP -> START), post"
          " scan only")
    base, joint_i = reversed_entry_pts()
    heads0 = M.headings_of(base)
    ps0 = P.post_scan(base, heads0)
    print(f"  joint at step {joint_i} (STOP);"
          f" post on the reversed entry alone:"
          f" tractor {ps0['tractor'][0]:+.2f}"
          f" (step {ps0['tractor'][1]}), trailer"
          f" {ps0['trailer'][0]:+.2f} (step"
          f" {ps0['trailer'][1]})")

    print("=" * 64)
    print("STAGE A - bigger right swerve (amp up"
          " from 3); hard left R 10 at along 50,"
          " o_rel 4.6")
    for a in (3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0):
        trial(f"A-amp{a:.1f}", f"amp {a:.1f}",
              amp=a, radius=10.0, a_a=50.0,
              o_rel=4.6)
    ba = best_line()
    amp_star = ba["kw"]["amp"] if ba else 3.0
    print(f"  stage A best-line amp: {amp_star}")

    print("=" * 64)
    print("STAGE B - the hard-left arc: radius x"
          " start place, at the stage-A amp")
    for R in (6.0, 10.0, 15.0, 20.0):
        for aa in (52.0, 46.0):
            trial(f"B-R{R:.0f}@{aa:.0f}",
                  f"R {R:.0f}, arc at along {aa:.0f}",
                  amp=amp_star, radius=R, a_a=aa,
                  o_rel=4.6)
    bb = best_line()
    if bb:
        R_star = bb["kw"]["radius"]
        aa_star = bb["kw"]["a_a"]
    else:
        R_star, aa_star = 10.0, 50.0
    print(f"  stage B best-line: R {R_star},"
          f" arc at along {aa_star}")

    print("=" * 64)
    print("STAGE C - straight-height polish")
    for o_rel in (5.2, 5.7):
        trial(f"C-o{o_rel:.1f}",
              f"o_rel {o_rel:.1f}",
              amp=amp_star, radius=R_star,
              a_a=aa_star, o_rel=o_rel)

    print("=" * 64)
    print("FINAL - the best build of the"
          " reversed exit")
    best = best_line()
    if best is None:
        print("  NO build is clean even on the"
              " knob-controlled items - the trial"
              " table stands as measured.")
        for t in TRIALS:
            print("  | " + " | ".join(str(x)
                                      for x in t))
        return 1
    kw, pts, j = best["kw"], best["pts"], best["j"]
    f = E.follower_report(pts)
    print(f"  config: {kw}")
    print(f"  {j['steps']} steps,"
          f" {j['length']:.2f} m, cost {j['cost']}"
          f" (F7-6 post run: 180 / 1741; tuned"
          f" loop: 149 / 1452)")
    print(f"  peaks: STOP joint fold"
          f" {j['combo'][2]:.1f} deg at step"
          f" {j['combo'][3]} (the derivation's"
          f" turnaround); line peak excl the"
          f" joint window and the docked start"
          f" {j['peak_ex_joint']:.1f} deg"
          f" (F7-6: 44.9; tuned loop: 48.2)")
    print(f"  seam corners past the 7.0 m line:"
          f" {[(v, i, round(o, 2)) for v, i, c, o in best['seam']]}")
    print(f"  post: tractor"
          f" {j['post']['tractor'][0]:+.2f} m,"
          f" trailer {j['post']['trailer'][0]:+.2f}"
          f" m (F7-6: +0.14 / +0.04)")
    print(f"  tail vs the south line west of"
          f" the gate: worst {j['tail'][0]:+.2f} m"
          f" at {j['tail'][1]} - the climb out"
          f" of START (1.31 m off the line)"
          f" swings the trailer tail across it;"
          f" the gentlest diagonal still reads"
          f" -1.53 m (measured, addendum)")
    print(f"  PC approx: tractor"
          f" {j['pc']['tractor'][0]:+.2f} m,"
          f" trailer {j['pc']['trailer'][0]:+.2f} m")
    print(f"  follower: reached {f['reached']},"
          f" biggest {f['biggest']:.2f} m, final"
          f" {f['final']:.2f} m; pavement"
          f" {f['pave_ok']} ({f['pave_msg']})")
    png = os.path.join(
        HERE, "run2-exit-post-reversed-nov13.png")
    P.render_post(
        pts, f["marks"], png,
        f"{j['steps']} steps, cost {j['cost']},"
        f" line peak"
        f" {j['peak_ex_joint']:.1f} deg - exit"
        f" reversed from the entry: B7 -> STOP"
        f" -> entry corridor -> hard left R"
        f" {kw['radius']:.0f}, post trailer"
        f" {j['post']['trailer'][0]:+.2f} m",
        target_pt=TARGET)
    print(f"  picture: {png}")
    print("=" * 64)
    print("TRIAL TABLE (for the addendum)")
    for t in TRIALS:
        print("  | " + " | ".join(str(x) for x in t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
