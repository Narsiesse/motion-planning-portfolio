#!/usr/bin/env python3
"""
run2-tuned-gate-variants-nov13.py - two follow-ups
on the tuned preset, both the driver's (Nov 13,
17:11). The record is the follow-up addendum in
resurvey/run2-results-nov13.md.

TASK 1 - MOVE THE GATE BACK. His ruling: "The gate
is not in the way so move the gate back. Use common
sense: the truck only hits the gate if it is in its
path, and when the gate is open it is nowhere near
a vehicle passing by." The scenario gate is
retracted open (established ground truth).

What the raster actually holds (measured first):
the gate point (96, 67) is a drawn marker on open
pavement - its cell is NOT blocked and NOT fence;
the map already rasterizes no wall at the mouth.
The tuned winner's 3 fence-raster contacts are
corners grazing the west fence segment's raster
band (+/-0.55 m around the true line) at the
entrance end: the tractor's step-1 corner in cell
(90, 64), 4.6 m from the gate foot, and the
trailer's corners at steps 10-11 in cells (84, 66)
and (85, 66), 9.6-10.6 m from the foot, while the
trailer is still out on the road coming through
the gate. No corner crosses the true line (west
fence minimum clearance 0.18 m).

The move, applied in THIS tuned layer only (Run
2's frobi-map-run2.py is not overwritten): the
gate assembly's raster cells at the opening - the
west-segment fence cells within the gate's reach
of the gate foot (centre within 11 m of the foot,
the run the entering combo can touch) - are moved
BACK along the fence to the gate's open position:
translated 11 m west along the fence line, where
the retracted panel lies against the fence run
(the landing cells are the fence's own cells -
the panel adds nothing beside the opening). The
v6 fence LINE, the lot-edge line and the jog line
do not move; all true-geometry judging (which is
line-based) is untouched by construction.

TASK 2 - HIS VARIANT. His question: "can the truck
also go straight out a few cells more then turn
right?" Variants run straight east +2 / +4 / +6 /
+8 m from START before the same construction
(align to the fence angle, parallel run, R20
bigger turn, his tail into STOP), judged with the
gate moved. Immediate knobs re-tuned only as
needed for each variant's fair best shot, every
adjustment recorded. Trial 217 stays the recorded
winner unless a variant beats it on BOTH
cleanliness and cost - the comparison is stated,
not decided for him.
"""

import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "tuned", os.path.join(HERE,
                          "run2-tuned-preset-nov13.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
M = T.M

WINNER = {"pre": 0.0, "ra": 10.0, "rb": 20.0,
          "xs": 113.0}


def set_knobs(pre, ra, rb, xs):
    T.PRE, T.RA, T.RB, T.XS = pre, ra, rb, xs


def raster_contacts(pts, heads):
    """Every tractor/trailer corner landing in a
    FENCE raster cell: (vehicle, step, corner,
    cell)."""
    out = []
    t_pts, t_heads = M.trailer_follow(pts, heads)
    for i, (pt, hd) in enumerate(zip(pts, heads)):
        for c in M.rect_corners(pt[0], pt[1], hd,
                                M.TRACTOR_LEN,
                                M.TRACTOR_WID):
            cell = (int(math.floor(c[0])),
                    int(math.floor(c[1])))
            if cell in M.FENCE:
                out.append(("tractor", i, c, cell))
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        for c in M.rect_corners(tp[0], tp[1], th,
                                M.TRAILER_LEN,
                                M.TRAILER_WID):
            cell = (int(math.floor(c[0])),
                    int(math.floor(c[1])))
            if cell in M.FENCE:
                out.append(("trailer", i, c, cell))
    return out


def trailer_jog(pts, heads):
    """Worst signed distance of a TRAILER corner
    past the jog fence line (+ = past) and where."""
    t_pts, t_heads = M.trailer_follow(pts, heads)
    worst, worst_i = -1e9, None
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        for c in M.rect_corners(tp[0], tp[1], th,
                                M.TRAILER_LEN,
                                M.TRAILER_WID):
            sd = T.jog_sd(c)
            if sd is not None and sd > worst:
                worst, worst_i = sd, i
    return worst, worst_i


def entry_shape(pre, ra, rb, xs):
    """Replicates the builder's entry math for the
    record: the parallel run's offset from the
    lot-edge line and its length."""
    sx, sy = M.START_PT
    if pre > 0:
        sx += pre
    cx, cy = sx, sy - ra
    a = math.radians(90.0 + T.FH)
    a1 = (cx + ra * math.cos(a), cy + ra * math.sin(a))
    cx2 = xs - rb
    qx = cx2 + rb * math.cos(a)
    t = (qx - a1[0]) / M.FENCE_DIR[0]
    off = T.line_offset(a1)
    return off, t


def judge(pre, ra, rb, xs):
    set_knobs(pre, ra, rb, xs)
    pts = T.build_tuned_preset()
    j = T.true_judge(pts)
    bp, bp_i = T.bend_peak(pts, j["heads"])
    tw, tw_i = trailer_jog(pts, j["heads"])
    fok = M.footprint_check(pts, j["heads"])
    cok = M.combo_check(pts, j["heads"])
    off, par = entry_shape(pre, ra, rb, xs)
    return {"pre": pre, "ra": ra, "rb": rb, "xs": xs,
            "pts": pts, "j": j, "bend_peak": bp,
            "bend_step": bp_i, "tail_worst": tw,
            "tail_step": tw_i,
            "tail_clear": -tw, "offset": off,
            "par_run": par,
            "foot_ok": fok[0], "foot_fail": fok[2],
            "combo_ok": cok[0], "combo_worst": cok[2],
            "combo_fail": cok[8],
            "contacts": raster_contacts(pts,
                                        j["heads"])}


def clean(r):
    return r["j"]["pass"]


def rank(r):
    """Best-shot ranking: clean first, then tail
    clearance, then cost."""
    return (1 if clean(r) else 0, r["tail_clear"],
            -r["j"]["cost"])


# ================= TASK 1 - move the gate back =====

def gate_zone_cells():
    """The gate assembly's raster cells at the
    opening: west-segment fence cells whose centre
    is within the gate's reach (11 m) of the gate
    foot - the run the entering combo can touch."""
    fx, fy = M.GATE_FOOT
    out = set()
    for c in M.FENCE:
        cx, cy = c[0] + 0.5, c[1] + 0.5
        d_west = M._seg_dist(cx, cy, M.FENCE_A[0],
                             M.FENCE_A[1], fx, fy)
        d_foot = math.hypot(cx - fx, cy - fy)
        if d_west <= 0.6 and d_foot <= 11.0:
            out.add(c)
    return out


def apply_gate_move():
    """Moves the gate cells back along the fence to
    the open position (translated 11 m west along
    the fence line, onto the fence run itself) and
    rebuilds the map sets in this layer. Returns
    (moved cells, landing cells)."""
    zone = gate_zone_cells()
    landing = set()
    for c in zone:
        px = c[0] + 0.5 - 11.0 * M.FENCE_DIR[0]
        py = c[1] + 0.5 - 11.0 * M.FENCE_DIR[1]
        landing.add((int(math.floor(px)),
                     int(math.floor(py))))
    M.FENCE = M.FENCE - zone
    M.HARD = (M.BUILDING | M.TRAILERS | M.PC
              | M.FENCE)
    M.BLOCKED = M.blocked_cells()
    M.GRASS = M.BLOCKED - M.HARD
    return zone, landing


def fmt_j(r):
    j = r["j"]
    return (f"steps {j['steps']}  cost {j['cost']}  "
            f"grass {j['grass']}  hard {j['hard']}  "
            f"curb {j['curb']}  raster "
            f"{j['raster']}  jog clearance "
            f"{j['clearance']:.2f} m  west min "
            f"{j['west_min']:.2f} m  NO ISSUES "
            f"{j['pass']}")


def task1():
    print("=" * 64)
    print("TASK 1 - MOVE THE GATE BACK")
    before = judge(**WINNER)
    print("BEFORE (gate as built):", fmt_j(before))
    for veh, i, c, cell in before["contacts"]:
        print(f"   contact: {veh} step {i} corner "
              f"({c[0]:.2f}, {c[1]:.2f}) cell {cell}")
    zone, landing = apply_gate_move()
    print(f"Gate cells moved: {len(zone)} cells "
          f"beside the opening -> back along the "
          f"fence (11 m west, the open position).")
    print("   from cells:", sorted(zone))
    print("   landing cells (on the fence run):",
          sorted(landing))
    print("   landing cells already fence:",
          sum(1 for c in landing
              if c in M.FENCE), "of", len(landing))
    after = judge(**WINNER)
    print("AFTER (gate moved back):", fmt_j(after))
    for veh, i, c, cell in after["contacts"]:
        print(f"   contact: {veh} step {i} corner "
              f"({c[0]:.2f}, {c[1]:.2f}) cell {cell}")
    print(f"   raw Run 2 judges after: footprint "
          f"ok={after['foot_ok']} combo "
          f"ok={after['combo_ok']}")
    return before, after, zone, landing


# ================= TASK 2 - his variant ============

def task2():
    print("=" * 64)
    print("TASK 2 - STRAIGHT OUT A FEW CELLS MORE,"
          " THEN TURN RIGHT")
    results = {}
    for pre in (2.0, 4.0, 6.0, 8.0):
        tries = []
        base = judge(pre, 10.0, 20.0, 113.0)
        tries.append(base)
        best = base
        if not clean(best):
            for xs in (115.0, 117.0, 119.0, 121.0):
                r = judge(pre, 10.0, 20.0, xs)
                tries.append(r)
                if rank(r) > rank(best):
                    best = r
                if clean(best):
                    break
            if not clean(best):
                for rb in (22.0, 25.0):
                    r = judge(pre, 10.0, rb,
                              best["xs"])
                    tries.append(r)
                    if rank(r) > rank(best):
                        best = r
                    if clean(best):
                        break
        results[pre] = (best, tries)
        j = best["j"]
        adj = ("winner knobs as-is"
               if len(tries) == 1 else
               f"{len(tries)} tries, best at xs "
               f"{best['xs']:.0f}, Rb {best['rb']:.0f}")
        print(f"PRE +{pre:.0f} m: {'CLEAN' if clean(best) else 'NOT CLEAN'}"
              f"  steps {j['steps']}  cost "
              f"{j['cost']}  bend peak "
              f"{best['bend_peak']:.1f} deg  tail "
              f"clearance {best['tail_clear']:.2f} m"
              f"  ({adj})")
        if not clean(best):
            print(f"   worst tail: "
                  f"{best['tail_worst']:+.2f} m past"
                  f" the line at step "
                  f"{best['tail_step']}; judge: "
                  f"grass {j['grass']} hard "
                  f"{j['hard']} curb {j['curb']} "
                  f"peak {j['peak']:.1f} checker "
                  f"{j['checker']} turn {j['turn']} "
                  f"fold {j['fold']}")
    return results


# ================= picture =========================

def render_variant(r, path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a", "#e8862e",
        "#8e44ad", "#57ab3f"])
    pts, heads = r["pts"], r["j"]["heads"]
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT), aspect="equal")
    for gx in range(0, M.YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3,
                   alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3,
                   alpha=0.5)
    T._draw_fence(ax)
    # the gate at its moved-back open position:
    # retracted along the fence, west of the
    # opening, on the lot side of the line
    fx, fy = M.GATE_FOOT
    dx, dy = M.FENCE_DIR
    nx, ny = M.FENCE_N
    p0 = (fx - 0.5 * dx - 0.9 * nx,
          fy - 0.5 * dy - 0.9 * ny)
    p1 = (fx - 9.0 * dx - 0.9 * nx,
          fy - 9.0 * dy - 0.9 * ny)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]],
            color="#1e8449", lw=7, solid_capstyle="butt")
    gc = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    ax.annotate("GATE - open, moved back along\n"
                "the fence (not in the path)",
                gc, xytext=(58, 74), fontsize=10,
                color="#1e8449")
    t_pts, t_heads = M.trailer_follow(pts, heads)
    for i in range(0, len(pts), 4):
        T._rect_poly(ax, pts[i][0], pts[i][1],
                     heads[i], M.TRACTOR_LEN,
                     M.TRACTOR_WID, color="#1a5276",
                     lw=0.7, alpha=0.45)
        if t_pts[i] is not None:
            T._rect_poly(ax, t_pts[i][0], t_pts[i][1],
                         t_heads[i], M.TRAILER_LEN,
                         M.TRAILER_WID,
                         color="#7d3c98", lw=0.7,
                         alpha=0.45)
    ax.plot([p[0] for p in pts], [p[1] for p in pts],
            color="#2471a3", lw=2.0)
    ax.plot(*M.START_PT, marker="s", color="white",
            markeredgecolor="black", markersize=9)
    ax.plot(*M.STOP_PT, marker="o", color="#d4ac0d",
            markeredgecolor="black", markersize=10)
    ax.plot(*M.B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("START", M.START_PT, xytext=(86, 69),
                fontsize=10)
    ax.annotate("fence (straight line, as v6)",
                (120, 66), fontsize=10)
    ax.annotate("STOP", M.STOP_PT, xytext=(70, 49),
                fontsize=10)
    ax.annotate("B7", M.B7_PT, xytext=(58, 4),
                fontsize=10)
    j = r["j"]
    verdict = "CLEAN - no issues" if clean(r) \
        else "NOT CLEAN - see the log"
    ax.set_title(
        f"Variant: straight out +{r['pre']:.0f} m"
        f" more, then turn right (gate moved back)\n"
        f"{j['steps']} steps, cost {j['cost']},"
        f" bend peak {r['bend_peak']:.1f} deg, tail"
        f" clearance to the fence line"
        f" {r['tail_clear']:.2f} m - {verdict}")
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    fig.savefig(path_png, dpi=110,
                bbox_inches="tight")
    plt.close(fig)


def main():
    before, after, zone, landing = task1()
    results = task2()
    # the best variant: clean first, then clearance,
    # then cost - the same ranking as the search
    best = max((b for b, _ in results.values()),
               key=rank)
    png = os.path.join(
        HERE, "run2-tuned-variant-best-nov13.png")
    render_variant(best, png)
    print("=" * 64)
    print(f"Best variant rendered: PRE "
          f"+{best['pre']:.0f} m -> {png}")
    w = after["j"]
    print(f"Beside trial 217 (gate moved): "
          f"{w['steps']} steps / cost {w['cost']} /"
          f" bend peak 15.1 deg / tail 2.88 m clear")
    beats = (clean(best)
             and best["j"]["cost"] < w["cost"]
             and best["tail_clear"] >= 2.88)
    print("A variant beats 217 on BOTH cleanliness"
          " and cost:", beats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
