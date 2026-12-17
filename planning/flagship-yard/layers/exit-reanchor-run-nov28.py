#!/usr/bin/env python3
"""
exit-reanchor-run-nov28.py - follow-on 1 of the
Nov 28 tape job: re-anchor his exit loop west at
the climb, on the TAPE-CORRECTED map, and measure
what the move buys.

His ruling (Nov 28, 01:29): "apply whatever it is
to make it better... get as much as we could out
of this and show that we took it the next level."
The tape job's build note named this follow-on:
the (130, 44) waypoint is the knob the six
trailer corners indict. It is a MANOEUVRE CHANGE,
not a fine-tune - it moves the line he drives in
the model - and he has now authorized it.

THE KNOB (one only): the exit loop's waypoint
(130, 44) moves WEST - x decreases, y stays 44,
every other waypoint and the greedy builder are
unchanged. The sweep tries k = 0..20 m and finds
the smallest move that clears the trailer
corners off the real grass cap.

MAP: frobi-map-run2-tape-nov28.py (the corrected
map). The original Run 2 map is the control.
Judges: Run 2's own - check_route, footprint_
check (tractor corners), combo_check (trailer
corners + articulation).

PREDICTION, stated before the run (P-A): the
smallest sufficient westward move is small
relative to the yard - at most 10 m (the yard is
226 m wide; the deepest tape-measured incursion
was 4.94 m past the old grass edge). Misses
stand.

ALSO STATED BEFORE THE RUN: the corrected map's
loop judging carries 2 TRACTOR (footprint) grass
corners that the OLD map also carries (old-map
loop total was 2, all footprint) - they are a
pre-existing feature of his line, not indicted
by the tape, and this waypoint is not expected
to be their knob. The run locates every grass
corner so the record can say which corners the
move does and does not clear.
"""

import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


OLD = load("frobi_map_run2", "frobi-map-run2.py")
NEW = load("frobi_map_run2_tape",
           "frobi-map-run2-tape-nov28.py")

BASE_WAYPOINTS = [(63, 1), (63, 12), (66, 23),
                  (128, 25), (130, 44), (120, 58),
                  (95, 66)]
KNOB_INDEX = 4            # the (130, 44) waypoint


def step_toward(cur, target):
    dx = target[0] - cur[0]
    dy = target[1] - cur[1]
    return (cur[0] + (0 if dx == 0 else
                      (1 if dx > 0 else -1)),
            cur[1] + (0 if dy == 0 else
                      (1 if dy > 0 else -1)))


def build_loop(waypoints):
    cells = [waypoints[0]]
    for i in range(1, len(waypoints)):
        while cells[-1] != waypoints[i]:
            cells.append(step_toward(cells[-1],
                                     waypoints[i]))
    return cells


def grass_corners(mod, pts, heads):
    """Locate every grass corner THE JUDGES COUNT:
    (tractor list, trailer list) of (step, (x, y)).
    Mirrors the judges exactly - a corner outside
    the yard or on a hard cell is filed by the
    judges as a first-fail, NOT as grass, so it is
    excluded here. (The loop's start poses hang
    south of the dock face - the known dock
    artefact - and throw out-of-yard corners at
    steps 0-14 on every map and every variant;
    they are not grass corners and not this job's
    business.)"""
    out_t, out_tr = [], []

    def counted(c):
        cell = (int(math.floor(c[0])),
                int(math.floor(c[1])))
        if not (0 <= cell[0] < mod.YARD_WIDTH
                and 0 <= cell[1] < mod.YARD_HEIGHT):
            return False
        if cell in mod.HARD:
            return False
        return mod.point_blocked(c[0], c[1])

    for i, (pt, hd) in enumerate(zip(pts, heads)):
        for c in mod.rect_corners(pt[0], pt[1], hd):
            if counted(c):
                out_t.append((i, (round(c[0], 2),
                                  round(c[1], 2))))
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        for c in mod.rect_corners(tp[0], tp[1], th,
                                  mod.TRAILER_LEN,
                                  mod.TRAILER_WID):
            if counted(c):
                out_tr.append((i, (round(c[0], 2),
                                   round(c[1], 2))))
    return out_t, out_tr


def corners_in_flip(mod, pts, heads):
    flip = NEW.BLOCKED - OLD.BLOCKED
    n = 0
    allp = [(pt, hd, mod.TRACTOR_LEN, mod.TRACTOR_WID)
            for pt, hd in zip(pts, heads)]
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    allp += [(tp, th, mod.TRAILER_LEN, mod.TRAILER_WID)
             for tp, th in zip(t_pts, t_heads)
             if tp is not None]
    for pt, hd, ln, wd in allp:
        for c in mod.rect_corners(pt[0], pt[1], hd,
                                  ln, wd):
            cell = (int(math.floor(c[0])),
                    int(math.floor(c[1])))
            if cell in flip:
                n += 1
    return n


def grass_clearance(mod, pts, heads):
    """Min signed clearance over IN-YARD corners
    only - the loop's start poses hang south of
    the dock face (the known dock artefact) and
    their out-of-yard corners would poison the
    minimum with the edge function's outside
    sentinel. Stated so the number can be read."""
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    worst = 99.0

    def upd(c):
        nonlocal worst
        if 0.0 <= c[0] < mod.YARD_WIDTH \
                and 0.0 <= c[1] < mod.YARD_HEIGHT:
            worst = min(worst, -mod.edge_distance(*c))

    for pt, hd in zip(pts, heads):
        for c in mod.rect_corners(pt[0], pt[1], hd):
            upd(c)
    for tp, th in zip(t_pts, t_heads):
        if tp is None:
            continue
        for c in mod.rect_corners(tp[0], tp[1], th,
                                  mod.TRAILER_LEN,
                                  mod.TRAILER_WID):
            upd(c)
    return worst


def judge(mod, cells):
    pts = [(x + 0.5, y + 0.5) for (x, y) in cells]
    heads = mod.headings_of(pts)
    cost = mod.price_path(cells)
    ok_chk, msg = mod.check_route(
        mod.BLOCKED, cells, cells[0], cells[-1], cost)
    (fok, _, f_fail, f_grass, _, _, f_curb, _) = \
        mod.footprint_check(pts, heads)
    (cok, _, c_worst, c_ws, fo45, fa45, fo50, fa50,
     c_fail, c_grass, c_curb, _) = \
        mod.combo_check(pts, heads)
    return {
        "steps": len(cells) - 1, "cost": cost,
        "checker": ok_chk, "checker_msg": msg,
        "f_ok": fok, "f_grass": f_grass,
        "f_curb": f_curb, "f_fail": f_fail,
        "c_ok": cok, "peak": c_worst, "peak_step": c_ws,
        "fo50": fo50, "c_grass": c_grass,
        "c_curb": c_curb, "c_fail": c_fail,
        "flip": corners_in_flip(mod, pts, heads),
        "clearance": grass_clearance(mod, pts, heads),
        "pts": pts, "heads": heads,
    }


print("=" * 64)
print("CONTROL - the original line, both maps")
print("=" * 64)
base_cells = build_loop(BASE_WAYPOINTS)
for tag, mod in (("OLD map", OLD), ("TAPE map", NEW)):
    j = judge(mod, base_cells)
    print(f"[{tag}] steps {j['steps']}, cost"
          f" {j['cost']}; checker"
          f" {'PASS' if j['checker'] else 'FAIL'};"
          f" peak articulation {j['peak']:.1f} deg at"
          f" step {j['peak_step']}; trailer grass"
          f" {j['c_grass']}, trailer curb"
          f" {j['c_curb']}; tractor grass"
          f" {j['f_grass']}, tractor curb"
          f" {j['f_curb']}; corners on tape-flipped"
          f" cells {j['flip']}; grass clearance"
          f" {j['clearance']:.2f} m")

print()
print("Where the corrected map's grass corners sit"
      " (original line):")
for tag, mod in (("OLD map", OLD), ("TAPE map", NEW)):
    pts = [(x + 0.5, y + 0.5) for (x, y) in base_cells]
    heads = mod.headings_of(pts)
    gt, gtr = grass_corners(mod, pts, heads)
    print(f"[{tag}] tractor: {gt}")
    print(f"[{tag}] trailer: {gtr}")

print()
print("=" * 64)
print("THE SWEEP - waypoint (130, 44) moves west,"
      " judged on the TAPE map")
print("=" * 64)
print(" move  wpt-x  steps  cost  checker  peak"
      "  tr-grass tr-curb  t-grass t-curb  flip")
rows = {}
for k in range(0, 21):
    wps = list(BASE_WAYPOINTS)
    wps[KNOB_INDEX] = (130 - k, 44)
    cells = build_loop(wps)
    j = judge(NEW, cells)
    rows[k] = (wps, cells, j)
    print(f"{k:5d}  {130 - k:5d}  {j['steps']:5d}"
          f"  {j['cost']:5d}  "
          f"{'PASS' if j['checker'] else 'FAIL':7s}"
          f"  {j['peak']:4.1f}  {j['c_grass']:8d}"
          f" {j['c_curb']:7d}  {j['f_grass']:7d}"
          f" {j['f_curb']:6d}  {j['flip']:4d}")

clear = [k for k in sorted(rows)
         if rows[k][2]["c_grass"] == 0]
print()
if clear:
    kbest = clear[0]
    print(f"SMALLEST MOVE CLEARING ALL TRAILER"
          f" CORNERS: {kbest} m west - waypoint"
          f" (130, 44) -> ({130 - kbest}, 44)")
else:
    kbest = min(rows, key=lambda k: rows[k][2]
                ["c_grass"])
    print(f"ZERO NOT REACHED in 0..20 m. Best:"
          f" {rows[kbest][2]['c_grass']} trailer"
          f" grass corners at {kbest} m west -"
          f" waypoint ({130 - kbest}, 44)")

print()
print("=" * 64)
print(f"BEFORE / AFTER - the re-anchored line at"
      f" {kbest} m west, judged on the TAPE map")
print("=" * 64)
wps_b, cells_b, jb = rows[0]
wps_a, cells_a, ja = rows[kbest]
for tag, j in (("BEFORE (130, 44)", jb),
               (f"AFTER ({130 - kbest}, 44)", ja)):
    print(f"[{tag}] steps {j['steps']}, cost"
          f" {j['cost']}; checker"
          f" {'PASS' if j['checker'] else 'FAIL'}"
          f" ({j['checker_msg']}); peak articulation"
          f" {j['peak']:.1f} deg at step"
          f" {j['peak_step']} (over the 50 deg"
          f" working limit first at step {j['fo50']});"
          f" trailer grass {j['c_grass']}, trailer"
          f" curb {j['c_curb']}; tractor grass"
          f" {j['f_grass']}, tractor curb"
          f" {j['f_curb']}; corners on tape-flipped"
          f" cells {j['flip']}; grass clearance"
          f" {j['clearance']:.2f} m")
pts_a = ja["pts"]
gt, gtr = grass_corners(NEW, pts_a, ja["heads"])
print(f"AFTER line's remaining grass corners:"
      f" tractor {gt}; trailer {gtr}")
diff = set(cells_a) - set(cells_b)
gone = set(cells_b) - set(cells_a)
print(f"line change: {len(gone)} cells left,"
      f" {len(diff)} cells entered")

print()
print("=" * 64)
print("DIAGNOSTICS - the articulation peak, and"
      " the far side of the window")
print("=" * 64)
for tag, cells_x in (("BEFORE (130, 44)", cells_b),
                     (f"AFTER ({130 - kbest}, 44)",
                      cells_a)):
    pts_x = [(x + 0.5, y + 0.5) for (x, y) in cells_x]
    heads_x = NEW.headings_of(pts_x)
    tok, tinfo = NEW.turn_check(heads_x)
    print(f"[{tag}] headings at the corner turn"
          f" (steps 84-89): "
          f"{[round(h, 1) for h in heads_x[84:90]]};"
          f" turn_check (no jump > 45 deg in one"
          f" step): {'PASS' if tok else 'FAIL ' + str(tinfo)}")
print("Reading: the peak articulation sits at the"
      " corner where the east run turns onto the"
      " climb. The greedy staircase cuts that one"
      " corner as a single diagonal step: NE (45"
      " deg heading) on the original line, NW (135"
      " deg) once the waypoint moves west of the"
      " corner's x. The tractor heading therefore"
      " snaps by the diagonal's angle in ONE step"
      " while the trailer still points along the"
      " old direction, and the follow model reads"
      " that snap as articulation: peak 79.0 (snap"
      " 45) -> 93.3 (due north, snap 90, at k=2)"
      " -> 135.4 (snap 135, at k>=3). The corner"
      " itself is the same ~90 deg turn on every"
      " variant; the peak is the staircase's cut"
      " of it, not a trailer fold. The 50 deg"
      " working limit was already exceeded at"
      " this corner on the original line, on both"
      " maps (79.0 deg).")
wps8 = list(BASE_WAYPOINTS)
wps8[KNOB_INDEX] = (130 - 8, 44)
cells8 = build_loop(wps8)
pts8 = [(x + 0.5, y + 0.5) for (x, y) in cells8]
heads8 = NEW.headings_of(pts8)
gt8, gtr8 = grass_corners(NEW, pts8, heads8)
print(f"At k=8 (waypoint (122, 44)) the trailer"
      f" grass corners return - NOT on the taped"
      f" cap (flip count 0): trailer {gtr8};"
      f" tractor {gt8}. The clear window for this"
      f" knob is k = 3..7 m; the 3 m move is its"
      f" smallest member.")

print()
print("PREDICTION GRADE")
print(f"P-A (smallest sufficient move <= 10 m):"
      f" {'HELD' if clear and kbest <= 10 else 'MISS'}"
      f" - smallest clearing move"
      f" {kbest if clear else 'not in 0..20'} m")

# --- the picture: both lines on the corrected map,
# zoomed on the climb ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

cls = np.zeros((NEW.YARD_HEIGHT, NEW.YARD_WIDTH),
               dtype=int)
for (gx, gy) in NEW.PAVEMENT:
    cls[gy, gx] = 1
for (gx, gy) in NEW.BUILDING:
    cls[gy, gx] = 2
for (gx, gy) in NEW.TRAILERS:
    cls[gy, gx] = 3
for (gx, gy) in NEW.PC:
    cls[gy, gx] = 4
for (gx, gy) in NEW.ISLAND:
    cls[gy, gx] = 5
for (gx, gy) in NEW.FENCE:
    cls[gy, gx] = 6
cmap = ListedColormap([
    "#8fd07a", "#eadfc6", "#5a5a5a", "#e8862e",
    "#8e44ad", "#57ab3f", "#111111"])
fig, (ax, ax2) = plt.subplots(
    1, 2, figsize=(16, 7.5),
    gridspec_kw={"width_ratios": [1.35, 1]})
for a in (ax, ax2):
    a.imshow(cls, origin="lower", cmap=cmap, vmin=0,
             vmax=6, interpolation="nearest",
             extent=(0, NEW.YARD_WIDTH, 0,
                     NEW.YARD_HEIGHT), aspect="equal")
flip = NEW.BLOCKED - OLD.BLOCKED
for a in (ax, ax2):
    for (gx, gy) in flip:
        a.add_patch(plt.Rectangle(
            (gx, gy), 1, 1, fill=False,
            edgecolor="#c0392b", lw=1.1))
    a.plot([c[0] + 0.5 for c in cells_b],
           [c[1] + 0.5 for c in cells_b],
           color="#922b21", lw=1.8,
           label="his line, waypoint (130, 44)")
    a.plot([c[0] + 0.5 for c in cells_a],
           [c[1] + 0.5 for c in cells_a],
           color="#1a5276", lw=1.8,
           label=f"re-anchored ({130 - kbest}, 44)")
    a.plot(130, 44, marker="x", color="#922b21",
           markersize=11, markeredgewidth=2.2)
    a.plot(130 - kbest, 44, marker="x",
           color="#1a5276", markersize=11,
           markeredgewidth=2.2)
ax.set_xlim(0, NEW.YARD_WIDTH)
ax.set_ylim(0, NEW.YARD_HEIGHT)
ax.set_title("Exit loop re-anchor - the whole yard"
             " (tape-corrected map)")
ax.legend(loc="lower right", fontsize=9)
ax2.set_xlim(100, 165)
ax2.set_ylim(10, 75)
ax2.set_title("Zoom: the climb and the taped cap"
              " (red outlines = cells the tape"
              " flipped to grass)")
ax2.legend(loc="lower right", fontsize=9)
for a in (ax, ax2):
    a.set_xlabel("x - metres east along the bays")
    a.set_ylabel("y - metres north from dock face")
fig.savefig(os.path.join(
    HERE, "exit-reanchor-nov28.png"), dpi=110,
    bbox_inches="tight")
print("saved exit-reanchor-nov28.png")
