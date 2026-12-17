#!/usr/bin/env python3
"""
run2-exit-post-fixed-nov13.py - the post run's
fix-the-rest pass (Nov 13, 19:01). His orders:
"how do we deal with the opening? It shrunk
for some reason. Make more adjustments to
fix all errors or issues."

STEP 1 - THE SHRINK, ACCOUNTED FOR FIRST
(template check, as with the fence): the 7.0 m
is the TEMPLATE'S OWN NUMBER, not a layer
artefact. Measured on the v6 render itself
(map-proposed-nov13-v6.png): the tan band's
perpendicular thickness west of the gate is
93.1 px (median over ~35 columns) against the
entrance corridor's 109.0 px east of the gate;
93.1/109.0 x 8.2 m = 7.01 m. The template doc
says the same in words: the road along the
fence is "a band about 7 m wide... running
the length of the fence" (the v2 correction,
carried through v6), and the v3 correction
widened ONLY the east-of-gate stretch to his
27 ft (8.2 m), where the fence jogs around
it. The photo measure behind the 7 is the
entrance drive at 7-8 m (110-125 px at
0.064 m/px). The tuned layer's lines did not
converge: frobi-map-run2.py's band is the
template's step - 8.2 m east of the gate
foot, 7.0 m west of it - and the fence line
itself already checked within 0.23-0.34 m of
the template. So the opening steps down
8.2 -> 7.0 m exactly AT the gate foot, by the
template's own drawing. No map correction;
7.0 m is tuned against as truth.

THE SQUEEZE (why the grazes sat there): in
fence-line coords the post's disc edge is at
offset 4.59 m (post centre 4.29 + 0.30 disc).
A parallel trailer (2.6 m wide) needs its
centreline >= 5.89 m at the post and <= 5.70 m
inside the 7.0 m band - a static window of
-0.19 m: parallel, it cannot be done. The
passage exists only dynamically, in the
trailer's yaw and the descent's timing: the
settled build used some of that play (post
+0.04) and grazed the north edge (+0.16).
This pass turns the phase knobs - descent
start/shape, pass offset, swerve size and
phase, arc radius - hunting a build that
uses the yaw play on BOTH constraints at
once. Every trial is recorded in the
addendum. Hard limits held: the post does
not move, the fence lines do not move, no
judge is relaxed, his path (loop + right
swerve + wide left, target out the driveway)
keeps its shape.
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


P = _load("post_run", "run2-exit-post-nov13.py")
E = P.E
M = P.M
T = P.T

GATE_ALONG = P.GATE_ALONG
GATE_OFF = P.GATE_OFF


def _pt(along, off):
    return (M.FENCE_A[0] + along * M.FENCE_DIR[0]
            + off * M.FENCE_N[0],
            M.FENCE_A[1] + along * M.FENCE_DIR[1]
            + off * M.FENCE_N[1])


def spine_of(pass_off=5.7, tgt_off=4.4,
             settles=((16.0, 4.2),), amp=3.0,
             early_along=84.0, pass_shift=0.0,
             swerve_frac=0.5):
    """The post run's spine with the phase
    knobs opened: settles is a list of
    (metres west of the gate foot, offset)
    descent points; pass_shift moves the pass
    point's along position off the post's;
    swerve_frac places the swerve point along
    the (120, 56) -> pass-point leg."""
    pp, tp = P.lane_pts(pass_off, tgt_off)
    if pass_shift:
        pp = _pt(GATE_ALONG + 1.83 + pass_shift,
                 GATE_OFF + pass_off)
    sp = P.base_spine()
    if amp > 0.0:
        p0 = (120.5, 56.5)
        mx = p0[0] + swerve_frac * (pp[0] - p0[0])
        my = p0[1] + swerve_frac * (pp[1] - p0[1])
        sp.append((mx + amp * M.FENCE_N[0],
                   my + amp * M.FENCE_N[1]))
    if early_along is not None:
        sp.append(_pt(early_along,
                      GATE_OFF + pass_off))
    sp.append(pp)
    for w, o in settles:
        sp.append(_pt(GATE_ALONG - w,
                      GATE_OFF + o))
    sp.append(tp)
    return sp, pp, tp


def build(amp=3.0, radius=8.0, **kw):
    sp, pp, tp = spine_of(amp=amp, **kw)
    merged, _ = E.merge_spine(sp)
    pts, _ = E.fillet_path(merged, radius)
    return pts, pp, tp


def full_judge(pts, pp):
    j = P.judge(pts, pp)
    heads = M.headings_of(pts)
    seam = P.seam_scan(pts, heads)
    return j, seam


def verdict(pts, j, seam):
    """(strict_clean, seam_worst_over_m,
    seam_count). Strict = the post run's own
    is_clean (scan zeros, no true-line
    crossing, peak <= 50 deg, raw judges
    failing only on the named docked artefact,
    post missed by both, no west-line
    crossing) PLUS no corner past the 7.0 m
    road edge on the true line."""
    worst = max((o - 7.0 for _, _, _, o in seam),
                default=0.0)
    return (P.is_clean(j, pts)
            and len(seam) == 0, worst, len(seam))


TRIALS = []


def trial(tag, desc, amp, radius, kw):
    pts, pp, tp = build(amp, radius, **kw)
    j, seam = full_judge(pts, pp)
    clean, worst, nseam = verdict(pts, j, seam)
    s = j["scan"]
    pt_, _ = j["post"]["tractor"]
    pr, _ = j["post"]["trailer"]
    s2 = j["scan"]
    truebar = (j["checker"] and j["turn"]
               and j["fold"]
               and s2["patch_cells"] == 0
               and s2["patch_pen"] <= 0.0
               and s2["jog_tractor"][0] <= 0.0
               and s2["jog_trailer"][0] <= 0.0
               and s2["hard"] == 0
               and s2["outside"] == 0
               and j["combo"][2] <= 50.0
               and pt_ >= 0.0 and pr >= 0.0
               and j["west"]["crossed"] == 0
               and len(seam) == 0)
    res = (f"{j['steps']} steps, cost"
           f" {j['cost']}; peak"
           f" {j['combo'][2]:.1f} deg; post"
           f" tractor {pt_:+.2f}, trailer"
           f" {pr:+.2f}; seam {nseam} past"
           f" (worst {worst:+.2f}); grass"
           f" {s['grass']}, curb {s['curb']},"
           f" hard {s['hard']}, outside"
           f" {s['outside']}; true-bar:"
           f" {truebar}; strict:"
           f" {clean}")
    TRIALS.append((tag, desc, res))
    print(f"  [{tag}] {desc}\n        {res}")
    return {"tag": tag, "pts": pts, "pp": pp,
            "tp": tp, "j": j, "seam": seam,
            "clean": clean, "worst": worst,
            "truebar": truebar,
            "raster": s["grass"] + s["curb"],
            "post_t": pt_, "post_r": pr,
            "peak": j["combo"][2],
            "cost": j["cost"],
            "steps": j["steps"]}


def rank(r):
    """Best = strict clean first (scan zeros
    AND the true line); then the true-line
    bar (no corner past the 7.0 m edge, post
    missed by both, nothing else out) with
    the fewest raster-seam contacts inside
    the line; then the smallest seam
    overrun; then the post margins."""
    return (not r["clean"], not r["truebar"],
            0 if min(r["post_t"],
                     r["post_r"]) >= 0.0 else 1,
            r["worst"],
            -min(r["post_t"], r["post_r"]),
            r["raster"], r["cost"])


def main():
    print("=" * 64)
    print("STEP 1 - THE SHRINK: template truth"
          " (see header). v6 render: west band"
          " 93.1 px vs corridor 109.0 px ->"
          " 7.01 m. No map correction; the"
          " layer's step is the template's.")
    post_off = T.line_offset(P.POST)
    print(f"  squeeze: post disc edge at"
          f" offset {post_off + P.POST_R:.2f} m;"
          f" parallel trailer centreline"
          f" >= {post_off + P.POST_R + M.TRAILER_WID / 2:.2f}"
          f" at the post, <= {7.0 - M.TRAILER_WID / 2:.2f}"
          f" in the 7.0 m band - static window"
          f" {7.0 - M.TRAILER_WID / 2 - (post_off + P.POST_R + M.TRAILER_WID / 2):+.2f} m")

    results = []

    def go(tag, desc, cfg):
        kw = {k: v for k, v in cfg.items()
              if k not in ("amp", "radius")}
        try:
            r = trial(tag, desc, cfg["amp"],
                      cfg["radius"], kw)
        except Exception as ex:
            TRIALS.append((tag, desc,
                           f"BUILD FAILED: {ex}"))
            print(f"  [{tag}] {desc}\n"
                  f"        BUILD FAILED: {ex}")
            return None
        r["cfg"] = dict(cfg)
        results.append(r)
        return r

    BASE = {"amp": 3.0, "radius": 8.0,
            "pass_off": 5.7, "tgt_off": 4.4,
            "settles": ((16.0, 4.2),),
            "early_along": 84.0,
            "pass_shift": 0.0, "swerve_frac": 0.5}

    print("=" * 64)
    print("F0 - the settled build, reproduced")
    go("F0", "K4-S3-R8 as recorded (pass 5.7,"
       " settle (16, 4.2), target 4.4, amp 3,"
       " R 8)", BASE)

    print("=" * 64)
    print("F1 - the descent's phase (one knob"
          " family: pass height x settle point)")
    for po in (5.7, 5.85, 6.0):
        for st in (((8.0, 4.6),), ((10.0, 4.6),),
                   ((12.0, 4.6),), ((12.0, 5.0),),
                   ((16.0, 4.6),), ((20.0, 4.8),)):
            cfg = dict(BASE, pass_off=po,
                       settles=st)
            go(f"F1-{po:.2f}-s{st[0][0]:.0f}/"
               f"{st[0][1]:.1f}",
               f"pass {po:.2f}, settle"
               f" ({st[0][0]:.0f} m west,"
               f" {st[0][1]:.1f})", cfg)

    print("=" * 64)
    print("F2 - S-descents (two settle points:"
          " a high shoulder, then the drop)")
    for po in (5.7, 5.85):
        for st in (((6.0, 5.3), (16.0, 4.4)),
                   ((8.0, 5.2), (18.0, 4.5)),
                   ((6.0, 5.4), (14.0, 4.5)),
                   ((10.0, 5.1), (20.0, 4.6))):
            cfg = dict(BASE, pass_off=po,
                       settles=st)
            go(f"F2-{po:.2f}-S",
               f"pass {po:.2f}, settles"
               f" {st}", cfg)

    print("=" * 64)
    print("F3 - one knob at a time off the"
          " best so far")
    best = min(results, key=rank)
    bcfg = dict(best["cfg"])
    print(f"  refining {best['tag']}:"
          f" {bcfg}")
    variants = []
    for a in (2.0, 4.0):
        if a != bcfg["amp"]:
            variants.append((f"amp {a:.0f}",
                             dict(bcfg, amp=a)))
    for rr in (6.0, 10.0, 12.0):
        if rr != bcfg["radius"]:
            variants.append((f"R {rr:.0f}",
                             dict(bcfg, radius=rr)))
    for tg in (4.2, 4.8):
        if tg != bcfg["tgt_off"]:
            variants.append((f"target {tg:.1f}",
                             dict(bcfg, tgt_off=tg)))
    for ea in (80.0, 88.0, None):
        if ea != bcfg["early_along"]:
            variants.append((f"early {ea}",
                             dict(bcfg,
                                  early_along=ea)))
    for sf in (0.4, 0.6):
        if sf != bcfg["swerve_frac"]:
            variants.append((f"swerve phase {sf}",
                             dict(bcfg,
                                  swerve_frac=sf)))
    for ps in (-2.0, 2.0):
        variants.append((f"pass shift {ps:+.0f}",
                         dict(bcfg, pass_shift=ps)))
    st0 = bcfg["settles"]
    for dw in (-4.0, 4.0):
        st1 = tuple((w + dw, o) for w, o in st0)
        variants.append((f"settles {dw:+.0f} m",
                         dict(bcfg, settles=st1)))
    for do in (-0.4, 0.4):
        st1 = st0[:-1] + ((st0[-1][0],
                           st0[-1][1] + do),)
        variants.append((f"last settle"
                         f" {do:+.1f}",
                         dict(bcfg, settles=st1)))
    for i, (desc, cfg) in enumerate(variants):
        go(f"F3-{i + 1}", desc, cfg)

    print("=" * 64)
    print("F4 - the frontier: pass-point phase"
          " x pass height, and dip shapes (the"
          " centreline must drop by the foot;"
          " the trailer still needs the post)")
    for st in (((16.0, 4.6),), ((16.0, 4.2),)):
        for po in (5.7, 5.8):
            for ps in (1.0, 1.5, 2.0):
                cfg = dict(BASE, pass_off=po,
                           settles=st,
                           pass_shift=ps)
                go(f"F4-{po:.2f}-ps{ps:.1f}"
                   f"-s{st[0][1]:.1f}",
                   f"pass {po:.2f}, settle"
                   f" (16, {st[0][1]:.1f}), pass"
                   f" shift {ps:+.1f}", cfg)
    for st in (((1.5, 5.0), (16.0, 4.2)),
               ((2.5, 5.1), (14.0, 4.3)),
               ((1.0, 4.9), (16.0, 4.2))):
        for po in (5.7, 5.85):
            for ps in (0.0, 1.0):
                cfg = dict(BASE, pass_off=po,
                           settles=st,
                           pass_shift=ps)
                go(f"F4-dip{st[0][0]:.1f}/"
                   f"{st[0][1]:.1f}-{po:.2f}"
                   f"-ps{ps:.0f}",
                   f"dip settles {st}, pass"
                   f" {po:.2f}, shift"
                   f" {ps:+.0f}", cfg)

    print("=" * 64)
    print("F5 - one knob at a time off the"
          " best so far (second refinement)")
    best = min(results, key=rank)
    bcfg = dict(best["cfg"])
    print(f"  refining {best['tag']}:"
          f" {bcfg}")
    variants = []
    for rr in (6.0, 10.0):
        if rr != bcfg["radius"]:
            variants.append((f"R {rr:.0f}",
                             dict(bcfg, radius=rr)))
    for ps in (0.5, 1.5, 2.5):
        if ps != bcfg["pass_shift"]:
            variants.append((f"pass shift"
                             f" {ps:+.1f}",
                             dict(bcfg,
                                  pass_shift=ps)))
    for po in (5.62, 5.78, 5.9):
        if po != bcfg["pass_off"]:
            variants.append((f"pass {po:.2f}",
                             dict(bcfg,
                                  pass_off=po)))
    st0 = bcfg["settles"]
    for do in (-0.3, 0.3):
        st1 = st0[:-1] + ((st0[-1][0],
                           st0[-1][1] + do),)
        variants.append((f"last settle"
                         f" {do:+.1f}",
                         dict(bcfg, settles=st1)))
    for dw in (-3.0, 3.0):
        st1 = tuple((w + dw, o) for w, o in st0)
        variants.append((f"settles {dw:+.0f} m",
                         dict(bcfg, settles=st1)))
    for tg in (4.2, 4.8):
        if tg != bcfg["tgt_off"]:
            variants.append((f"target {tg:.1f}",
                             dict(bcfg, tgt_off=tg)))
    for i, (desc, cfg) in enumerate(variants):
        go(f"F5-{i + 1}", desc, cfg)

    print("=" * 64)
    print("F6 - the last centimetres: micro-"
          "grid around the two frontier"
          " families (seam 0 with the trailer"
          " at -0.01..-0.10; one seam corner"
          " at +0.06 with the trailer at"
          " +0.01)")
    for po, st, ps in (
            (5.80, ((16.0, 4.2),), 1.25),
            (5.80, ((16.0, 4.2),), 1.75),
            (5.82, ((16.0, 4.2),), 1.5),
            (5.85, ((16.0, 4.2),), 1.5),
            (5.80, ((16.0, 4.3),), 1.5),
            (5.80, ((15.0, 4.2),), 1.5),
            (5.80, ((17.0, 4.2),), 1.5),
            (5.80, ((16.0, 4.2),), 1.5),
            (5.70, ((16.0, 4.6),), 0.75),
            (5.70, ((16.0, 4.6),), 1.25),
            (5.70, ((16.0, 4.5),), 1.0),
            (5.75, ((16.0, 4.6),), 1.0),
            (5.70, ((14.0, 4.6),), 1.0)):
        cfg = dict(BASE, pass_off=po,
                   settles=st, pass_shift=ps)
        if po == 5.80 and ps == 1.5 \
                and st == ((16.0, 4.2),):
            cfg["tgt_off"] = 4.5
        go(f"F6-{po:.2f}-ps{ps:.2f}"
           f"-s{st[0][0]:.0f}/{st[0][1]:.1f}",
           f"pass {po:.2f}, settle {st},"
           f" shift {ps:+.2f}", cfg)
    for rr in (6.0, 10.0):
        cfg = dict(BASE, pass_off=5.80,
                   settles=((16.0, 4.2),),
                   pass_shift=1.5, radius=rr)
        go(f"F6-R{rr:.0f}",
           f"frontier family at R {rr:.0f}",
           cfg)

    print("=" * 64)
    print("F7 - polish the true-bar builds"
          " (fewest raster-seam contacts,"
          " fattest post margin)")
    WIN = dict(BASE, pass_off=5.78,
               settles=((13.0, 4.6),),
               pass_shift=2.0)
    for i, (desc, cfg) in enumerate((
            ("shift +1.9", dict(WIN,
                                pass_shift=1.9)),
            ("shift +2.1", dict(WIN,
                                pass_shift=2.1)),
            ("pass 5.80", dict(WIN,
                               pass_off=5.80)),
            ("settle (13, 4.5)",
             dict(WIN, settles=((13.0, 4.5),))),
            ("settle (12, 4.6)",
             dict(WIN, settles=((12.0, 4.6),))),
            ("settle (14, 4.6)",
             dict(WIN, settles=((14.0, 4.6),))),
            ("target 4.5", dict(WIN,
                                tgt_off=4.5)),
            ("settle (16, 4.6) = F5-7 base,"
             " shift +2.1",
             dict(WIN, settles=((16.0, 4.6),),
                  pass_shift=2.1)))):
        go(f"F7-{i + 1}", desc, cfg)

    print("=" * 64)
    print("FINAL - the best of the pass")
    cands = [r for r in results if r["truebar"]]
    if cands:
        best = min(cands,
                   key=lambda r: (
                       -min(r["post_t"],
                            r["post_r"]),
                       r["raster"], r["cost"]))
        print(f"  true-bar builds:"
              f" {[r['tag'] for r in cands]}"
              f" - selected on the fattest"
              f" post margin first (the post"
              f" is a real object; the"
              f" raster-seam contacts are all"
              f" inside the true line), then"
              f" fewest raster contacts")
    else:
        best = min(results, key=rank)
    j, pts = best["j"], best["pts"]
    print(f"  winner: {best['tag']} cfg"
          f" {best['cfg']}")
    print("  " + P.fmt(j))
    print(f"  strict clean (incl. seam):"
          f" {best['clean']}; true-line bar:"
          f" {best['truebar']}; raster-seam"
          f" contacts inside the line:"
          f" {best['raster']}; post margins"
          f" tractor {best['post_t']:+.2f},"
          f" trailer {best['post_r']:+.2f}")
    heads = M.headings_of(pts)
    for veh, i, c, off in P.seam_scan(pts,
                                      heads):
        print(f"  seam corner STILL past:"
              f" {veh} step {i} corner"
              f" ({c[0]:.2f}, {c[1]:.2f})"
              f" {off - 7.0:+.2f} m past the"
              f" 7.0 m edge (offset {off:.2f}),"
              f" {GATE_ALONG - T.line_along(c):.1f}"
              f" m west of the gate foot")
    f, fs = P.follower_line(pts)
    print("  " + fs)
    print("  vs K4-S3-R8: 178 steps, cost"
          " 1741, peak 44.9 deg; post tractor"
          " +0.15, trailer +0.04; seam 3 past"
          " (worst +0.16)")
    png = os.path.join(
        HERE, "run2-exit-post-fixed-nov13.png")
    P.render_post(
        pts, f["marks"], png,
        f"{j['steps']} steps, cost {j['cost']},"
        f" combo peak {j['combo'][2]:.1f} deg -"
        f" post trailer clearance"
        f" {j['post']['trailer'][0]:+.2f} m,"
        f" seam corners past 7.0 m:"
        f" {len(best['seam'])}",
        target_pt=best["tp"])
    print(f"  picture: {png}")
    print("=" * 64)
    print("TRIAL TABLE (for the addendum)")
    for t in TRIALS:
        print("  | " + " | ".join(str(x)
                                  for x in t))
    # the pass succeeds on the TRUE-LINE bar
    # (the task's bar; his 16:47 rule: judged
    # to the true lines, raster-seam contacts
    # counted and named, not violations).
    # The strict raster count rides along in
    # the printout above.
    return 0 if best["truebar"] else 1


if __name__ == "__main__":
    sys.exit(main())
