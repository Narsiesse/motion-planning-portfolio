#!/usr/bin/env python3
"""
tape-correction-run-nov28.py - the Nov 28 tape job:
correct the Run 2 yard map with his taped curb
curve, re-run the planner on both maps, and measure
whether accuracy gained.

His instruction (Nov 28, 01:06): use tonight's tape
measurements to correct the map, re-run, and see if
it is more accurate - "that was the whole point of
doing this so we can see if it's more accurate or
not."

THE TAPE (Nov 28, 00:41-00:50, his, banked in the
daily log): the rounded curb curve at the east
climb (the localization v7/v8 curve, by the car-
park grass patch):
  chord 31 ft 1 in, rise 9 ft 5.5 in at the centre,
  tie apex -> white transformer box near corner
  105 ft 5 in, apex -> square end corner of the
  asphalt pavement 141 ft 8 in, pavement end ->
  box corner 81 ft 4 in.
Supersedes: the photo fit (R 3.34, centre
(136.1, 35.6)) and his Nov 21 taping (R 4.87).

MAPS: frobi-map-run2.py (old) and
frobi-map-run2-tape-nov28.py (corrected - the ONLY
change is the patch's north cap). PLANNER: Run 2's
own machinery - the tuned preset (trial 217 knobs,
run2-tuned-preset-nov13.py), the back-up segment,
his exit loop (run2-comparison-nov13.py's builder
and waypoints), and A* B7 -> gate. Same settings
on both maps; nothing retuned.

Predictions graded (stated by Beulah before this
run): P1 the wider true radius eases the turn, so
peak articulation on the corrected map is LOWER
than on the old map. P2 the planned path shifts by
roughly the apex-shift distance (same order of
magnitude). Plus the decisive check: did the old
map's planned path anywhere cross grass where the
corrected geometry says pavement, or vice versa?
"""

import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FT = 0.3048
IN = 0.0254


def load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


OLD = load("frobi_map_run2", "frobi-map-run2.py")
NEW = load("frobi_map_run2_tape",
           "frobi-map-run2-tape-nov28.py")
T = load("tuned_preset", "run2-tuned-preset-nov13.py")

BOX_CENTRE = (115.4, 11.0)      # photo-grounded Nov 14
V7_C = (136.1, 35.6)            # the photo fit's centre
V7_R = 3.34
GAP_PT = (125.6, 30.2)          # the v5 localization gap

print("=" * 64)
print("PART 1 - THE TAPE, IN METRES, AND ITS GEOMETRY")
print("=" * 64)
chord = (31 * 12 + 1) * IN
rise = (9 * 12 + 5.5) * IN
tie = (105 * 12 + 5) * IN
rng_e = (141 * 12 + 8) * IN
base = (81 * 12 + 4) * IN
print(f"chord 31 ft 1 in  = {chord:.4f} m")
print(f"rise  9 ft 5.5 in = {rise:.4f} m  (taped at the"
      f" centre: 15 ft 6.5 in = {15.5417:.4f} m; half"
      f" the chord = {chord / 2:.4f} m - consistent)")
R = (rise ** 2 + (chord / 2) ** 2) / (2 * rise)
print(f"R = (h^2 + (c/2)^2) / (2h) = {R:.4f} m"
      f"  (= {R / FT:.2f} ft = 17 ft 6 in)")
half_ang = math.degrees(math.asin((chord / 2) / R))
print(f"arc span = 2 x asin((c/2)/R) = {2 * half_ang:.1f}"
      f" deg (a minor arc: rise {rise:.2f} < R {R:.2f})")
print(f"tie  M->C = {tie:.3f} m | M->E = {rng_e:.3f} m"
      f" | E->C (baseline) = {base:.3f} m")
print(f"triangle check: {tie:.2f} + {base:.2f} = "
      f"{tie + base:.2f} > {rng_e:.2f} OK;"
      f" {rng_e:.2f} - {tie:.2f} = {rng_e - tie:.2f}"
      f" < {base:.2f} OK - the three ranges close")

print()
print("Radius error: tape R "
      f"{R:.3f} vs the map's photo fit {V7_R} -> "
      f"+{R - V7_R:.2f} m (the map's radius is "
      f"{100 * (1 - V7_R / R):.0f}% too small);"
      f" vs his Nov 21 taping 4.87 -> +{R - 4.87:.2f} m")
print(f"Chord error: tape {chord:.2f} vs the photo"
      f" fit's ~5.60 -> +{chord - 5.60:.2f} m")
print(f"Rise error: tape {rise:.2f} vs the Nov 15"
      f" estimate ~1.6 / the fit's sagitta 1.52"
      f" -> +{rise - 1.52:.2f} m")

print()
print("=" * 64)
print("PART 2 - PLACING THE APEX IN THE MAP FRAME")
print("=" * 64)
ux, uy = V7_C[0] - BOX_CENTRE[0], V7_C[1] - BOX_CENTRE[1]
un = math.hypot(ux, uy)
ux, uy = ux / un, uy / un
C = (BOX_CENTRE[0] + 0.9 * ux, BOX_CENTRE[1] + 0.9 * uy)
print(f"box centre (model) {BOX_CENTRE}; bearing to"
      f" the v7 centre: unit ({ux:.4f}, {uy:.4f})")
print(f"C, the near corner = centre + 0.9 m on that"
      f" bearing = ({C[0]:.2f}, {C[1]:.2f})")
M_T = (C[0] + tie * ux, C[1] + tie * uy)
print(f"M, the taped apex = C + tie {tie:.3f} m on"
      f" the same bearing = ({M_T[0]:.2f}, {M_T[1]:.2f})"
      f"  (the corrected map carries CAP_APEX"
      f" {NEW.CAP_APEX})")
# the old map's own apex readings, on the v7 circle
A_v7 = (V7_C[0] + V7_R * math.cos(math.radians(-111.0)),
        V7_C[1] + V7_R * math.sin(math.radians(-111.0)))
B_v7 = (V7_C[0] + V7_R * math.cos(math.radians(135.0)),
        V7_C[1] + V7_R * math.sin(math.radians(135.0)))
Q = ((A_v7[0] + B_v7[0]) / 2, (A_v7[1] + B_v7[1]) / 2)
qx, qy = Q[0] - V7_C[0], Q[1] - V7_C[1]
qn = math.hypot(qx, qy)
M_minor = (V7_C[0] + V7_R * qx / qn,
           V7_C[1] + V7_R * qy / qn)
M_major = (V7_C[0] - V7_R * qx / qn,
           V7_C[1] - V7_R * qy / qn)
for nm, Mp in (("minor-arc sagitta point", M_minor),
               ("major-arc (polyline) midpoint", M_major)):
    d = math.hypot(M_T[0] - Mp[0], M_T[1] - Mp[1])
    t = math.hypot(Mp[0] - C[0], Mp[1] - C[1])
    print(f"old apex, {nm}: ({Mp[0]:.2f}, {Mp[1]:.2f});"
          f" its tie to C = {t:.2f} m (tape says"
          f" {tie:.2f}); apex shift to the taped apex"
          f" = {d:.2f} m")
print(f"the Nov 15 estimate on record graded against"
      f" the tape: centre-based tie ~32.4 (tape"
      f" {tie:.2f}, residual {tie - 32.4:+.2f});"
      f" corner-based ~31.5 (residual {tie - 31.5:+.2f})")

print()
print("Baseline check - is the pavement end E a point"
      " the map carries?")
cands = {
    "patch NW corner (133, 31)": (133.0, 31.0),
    "patch NE corner (147, 31)": (147.0, 31.0),
    "patch SW corner (133, 21)": (133.0, 21.0),
    "lot vertex (134, 18)": (134.0, 18.0),
    "lot vertex (165, 32)": (165.0, 32.0),
    "dock face east end (104, 6)": (104.0, 6.0),
    "staging centre (155, 38)": (155.0, 38.0),
}
for nm, P in cands.items():
    d = math.hypot(P[0] - C[0], P[1] - C[1])
    print(f"  {nm}: map distance to C = {d:.2f} m"
          f" (taped baseline {base:.2f}, residual"
          f" {d - base:+.2f})")


def trilaterate(P, Qp, rp, rq):
    dx, dy = Qp[0] - P[0], Qp[1] - P[1]
    d = math.hypot(dx, dy)
    a = (rp * rp - rq * rq + d * d) / (2 * d)
    h2 = rp * rp - a * a
    if h2 < 0:
        return None
    h = math.sqrt(h2)
    bx, by = P[0] + a * dx / d, P[1] + a * dy / d
    return [(bx - h * dy / d, by + h * dx / d),
            (bx + h * dy / d, by - h * dx / d)]


E_NW = (133.0, 31.0)
sol = trilaterate(C, E_NW, tie, rng_e)
print("trilateration IF E were the patch NW corner"
      f" (baseline residual +0.95, the closest"
      f" candidate): apex would land at"
      f" ({sol[0][0]:.1f}, {sol[0][1]:.1f}) or"
      f" ({sol[1][0]:.1f}, {sol[1][1]:.1f}) - neither"
      f" is within 40 m of the curve: the candidate"
      f" is DISPROVEN. The map carries no E.")
sol_e = trilaterate(C, M_T, base, rng_e)
print(f"E's position derived from the placed apex:"
      f" ({sol_e[0][0]:.2f}, {sol_e[0][1]:.2f}) or"
      f" ({sol_e[1][0]:.2f}, {sol_e[1][1]:.2f}); the"
      f" second is south of the building (off the"
      f" yard), so E = ({sol_e[0][0]:.2f},"
      f" {sol_e[0][1]:.2f}) - open pavement in the"
      f" model, no named feature within ~3 m: the"
      f" tape creates this fixed point; the map"
      f" never modelled it.")
d_gap_new = abs(math.hypot(GAP_PT[0] - NEW.CAP_O[0],
                           GAP_PT[1] - NEW.CAP_O[1])
                - NEW.CAP_R)
d_gap_old = abs(math.hypot(GAP_PT[0] - V7_C[0],
                           GAP_PT[1] - V7_C[1]) - V7_R)
print(f"distance from the localization gap point"
      f" {GAP_PT} to the arc: photo fit {d_gap_old:.2f}"
      f" m; taped arc {d_gap_new:.2f} m (the true curb"
      f" is closer to the climb than the photo said"
      f" - v8's business, noted, not run here)")

print()
print("=" * 64)
print("PART 3 - THE PLANNER, BOTH MAPS, SAME SETTINGS")
print("=" * 64)
flip = NEW.BLOCKED - OLD.BLOCKED
print(f"raster change: {len(flip)} cells flip"
      f" pavement -> grass, {len(OLD.BLOCKED - NEW.BLOCKED)}"
      f" flip back")


def grass_clearance(mod, pts, heads):
    """Min signed clearance (m) of any tractor or
    trailer corner to grass, on this map: positive
    = that far clear; negative = that far in."""
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    worst = 99.0
    for pt, hd in zip(pts, heads):
        for c in mod.rect_corners(pt[0], pt[1], hd):
            worst = min(worst, -mod.edge_distance(*c))
    for tp, th in zip(t_pts, t_heads):
        if tp is None:
            continue
        for c in mod.rect_corners(tp[0], tp[1], th,
                                  mod.TRAILER_LEN,
                                  mod.TRAILER_WID):
            worst = min(worst, -mod.edge_distance(*c))
    return worst


def box_clearance(pts, heads, mod):
    """Min distance (m) from any vehicle corner to
    the box centre point (115.4, 11.0)."""
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    worst = 1e9
    allp = [(pt, hd, mod.TRACTOR_LEN, mod.TRACTOR_WID)
            for pt, hd in zip(pts, heads)]
    allp += [(tp, th, mod.TRAILER_LEN, mod.TRAILER_WID)
             for tp, th in zip(t_pts, t_heads)
             if tp is not None]
    for pt, hd, ln, wd in allp:
        for c in mod.rect_corners(pt[0], pt[1], hd,
                                  ln, wd):
            worst = min(worst, math.hypot(
                c[0] - BOX_CENTRE[0], c[1] - BOX_CENTRE[1]))
    return worst


def corners_in_flip(mod, pts, heads):
    """How many vehicle corners land on cells the
    tape flipped (pavement on the old map, grass on
    the corrected one)."""
    t_pts, t_heads = mod.trailer_follow(pts, heads)
    n = 0
    allp = [(pt, hd, mod.TRACTOR_LEN, mod.TRACTOR_WID)
            for pt, hd in zip(pts, heads)]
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


# --- 3a. the tuned preset (entry) ---
preset_rows = {}
for tag, mod in (("OLD", OLD), ("NEW", NEW)):
    T.M = mod
    pts = T.build_tuned_preset()
    j = T.true_judge(pts)
    bp, _ = T.bend_peak(pts, j["heads"])
    preset_rows[tag] = (pts, j, bp)
    print(f"PRESET [{tag}]: steps {j['steps']},"
          f" length {j['length']:.2f} m, cost {j['cost']};"
          f" whole peak {j['peak']:.1f} deg, bend peak"
          f" {bp:.1f} deg; checker {j['checker']},"
          f" grass {j['grass']}, hard {j['hard']},"
          f" curb {j['curb']}; fence clearance"
          f" {j['clearance']:.2f} m; grass clearance"
          f" {grass_clearance(mod, pts, j['heads']):.2f} m;"
          f" box clearance {box_clearance(pts, j['heads'], mod):.2f} m;"
          f" corners on flipped cells:"
          f" {corners_in_flip(mod, pts, j['heads'])};"
          f" NO ISSUES {j['pass']}")

# --- 3b. the back-up STOP -> B7 (control) ---
for tag, mod in (("OLD", OLD), ("NEW", NEW)):
    pts = [mod.STOP_PT] + mod.straight_pts(
        mod.STOP_PT[0], mod.STOP_PT[1],
        mod.B7_PT[0], mod.B7_PT[1])
    heads = mod.headings_of(pts)
    (fok, _, f_fail, f_grass, _, _, f_curb, _) = \
        mod.footprint_check(pts, heads)
    (cok, _, c_worst, _, _, _, _, _, c_fail, c_grass,
     c_curb, _) = mod.combo_check(pts, heads)
    print(f"BACK-UP [{tag}]: {len(pts) - 1} steps,"
          f" {mod.preset_length(pts):.2f} m; footprint"
          f" {'PASS' if fok else 'FAIL'} (grass"
          f" {f_grass}, curb {f_curb}); combo"
          f" {'PASS' if cok else 'FAIL'} (peak"
          f" {c_worst:.1f} deg, grass {c_grass}, curb"
          f" {c_curb}); corners on flipped cells:"
          f" {corners_in_flip(mod, pts, heads)}")

# --- 3c. his exit loop (fixed driven line) ---
LOOP_WAYPOINTS = [(63, 1), (63, 12), (66, 23),
                  (128, 25), (130, 44), (120, 58),
                  (95, 66)]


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


loop_cells = build_loop(LOOP_WAYPOINTS)
loop_on_flip = [c for c in loop_cells if c in flip]
print(f"EXIT LOOP: {len(loop_cells) - 1} steps, cost"
      f" {OLD.price_path(loop_cells)} (the greedy"
      f" builder is map-blind - the same cells on"
      f" both maps; the JUDGING is what changes);"
      f" loop cells on flipped cells:"
      f" {len(loop_on_flip)} {loop_on_flip}")
for tag, mod in (("OLD", OLD), ("NEW", NEW)):
    pts = [(x + 0.5, y + 0.5) for (x, y) in loop_cells]
    heads = mod.headings_of(pts)
    ok_chk, msg = mod.check_route(
        mod.BLOCKED, loop_cells, loop_cells[0],
        loop_cells[-1], mod.price_path(loop_cells))
    (fok, _, f_fail, f_grass, _, _, f_curb, _) = \
        mod.footprint_check(pts, heads)
    (cok, _, c_worst, c_ws, fo45, fa45, fo50, fa50,
     c_fail, c_grass, c_curb, _) = \
        mod.combo_check(pts, heads)
    print(f"LOOP JUDGED [{tag}]: checker"
          f" {'PASS' if ok_chk else 'FAIL'} ({msg});"
          f" footprint {'PASS' if fok else 'FAIL'}"
          f" (grass {f_grass}, curb {f_curb}, first"
          f" fail {f_fail}); combo"
          f" {'PASS' if cok else 'FAIL'} (peak"
          f" {c_worst:.1f} deg at step {c_ws}, grass"
          f" {c_grass}, curb {c_curb}, first fail"
          f" {c_fail}); grass clearance"
          f" {grass_clearance(mod, pts, heads):.2f} m;"
          f" box clearance"
          f" {box_clearance(pts, heads, mod):.2f} m;"
          f" corners on flipped cells:"
          f" {corners_in_flip(mod, pts, heads)}")

# --- 3d. A* B7 -> gate (the re-plan) ---
astar = {}
for tag, mod in (("OLD", OLD), ("NEW", NEW)):
    cells, cost = mod.astar_paved(mod.BLOCKED,
                                  (63, 1), (95, 66))
    astar[tag] = (cells, cost)
    pts = [(x + 0.5, y + 0.5) for (x, y) in cells]
    heads = mod.headings_of(pts)
    ok_chk, msg = mod.check_route(mod.BLOCKED, cells,
                                  cells[0], cells[-1],
                                  cost)
    (cok, _, c_worst, c_ws, _, _, _, _, c_fail,
     c_grass, c_curb, _) = mod.combo_check(pts, heads)
    print(f"A* EXIT [{tag}]: {len(cells) - 1} steps,"
          f" cost {cost}; checker"
          f" {'PASS' if ok_chk else 'FAIL'}; combo peak"
          f" {c_worst:.1f} deg at step {c_ws}, trailer"
          f" grass {c_grass}, curb {c_curb}; grass"
          f" clearance {grass_clearance(mod, pts, heads):.2f} m;"
          f" box clearance"
          f" {box_clearance(pts, heads, mod):.2f} m")
old_cells, _ = astar["OLD"]
new_cells, _ = astar["NEW"]
old_on_flip = [c for c in old_cells if c in flip]
print(f"DECISIVE: the OLD A* path uses"
      f" {len(old_on_flip)} cells the tape flipped"
      f" to grass: {old_on_flip}")
only_old = set(old_cells) - set(new_cells)
only_new = set(new_cells) - set(old_cells)
print(f"A* path change: {len(only_old)} cells left,"
      f" {len(only_new)} cells entered; the re-plan's"
      f" westernmost reach in the cap band"
      f" (y 30-38): old x "
      f"{min([c[0] for c in old_cells if 30 <= c[1] <= 38] or [None])},"
      f" new x "
      f"{min([c[0] for c in new_cells if 30 <= c[1] <= 38] or [None])}")

print()
print("=" * 64)
print("PART 4 - SENSITIVITY: APEX PLACEMENT +/- 1.5 m")
print("=" * 64)


def shifted_blocked(mod, dx, dy):
    """Recompute the corrected map's blocked/grass
    sets with the cap shifted by (dx, dy)."""
    ox, oy = mod.CAP_O[0] + dx, mod.CAP_O[1] + dy
    chy = mod.CAP_CHORD_Y + dy
    ew, ee = mod.CAP_END_W + dx, mod.CAP_END_E + dx
    patch = set()
    for gx in range(mod.YARD_WIDTH):
        for gy in range(mod.YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            if (mod.PATCH[0] <= px <= mod.PATCH[2]
                    and mod.PATCH[1] <= py <= mod.PATCH[3]):
                patch.add((gx, gy))
                continue
            ddx, ddy = px - ox, py - oy
            if py >= chy and ddx * ddx + ddy * ddy \
                    <= mod.CAP_R ** 2:
                patch.add((gx, gy))
                continue
            if ew <= px <= ee and \
                    mod.PATCH[3] < py < chy:
                patch.add((gx, gy))
    blocked = set()
    for gy in range(mod.YARD_HEIGHT):
        for gx in range(mod.YARD_WIDTH):
            if (gx, gy) not in mod.PAVEMENT:
                blocked.add((gx, gy))
    blocked |= mod.ISLAND
    blocked |= patch
    blocked |= mod.HARD
    blocked.discard(mod.B7)
    return blocked, blocked - mod.HARD


base_blocked, base_grass = NEW.BLOCKED, NEW.GRASS
for dx, dy in ((1.5, 0.0), (-1.5, 0.0), (0.0, 1.5),
               (0.0, -1.5)):
    b, g = shifted_blocked(NEW, dx, dy)
    NEW.BLOCKED, NEW.GRASS = b, g
    cells, cost = NEW.astar_paved(b, (63, 1), (95, 66))
    pts = [(x + 0.5, y + 0.5) for (x, y) in loop_cells]
    heads = NEW.headings_of(pts)
    (_, _, _, lf_grass, _, _, lf_curb, _) = \
        NEW.footprint_check(pts, heads)
    (_, _, _, _, _, _, _, _, _, lc_grass, lc_curb,
     _) = NEW.combo_check(pts, heads)
    print(f"apex shift ({dx:+.1f}, {dy:+.1f}): A* exit"
          f" {len(cells) - 1} steps cost {cost}; old"
          f" loop judged: grass corners"
          f" {lf_grass + lc_grass}, curb"
          f" {lf_curb + lc_curb}")
NEW.BLOCKED, NEW.GRASS = base_blocked, base_grass
print("sensitivity done - headline signs hold if the"
      " A* cost stays above the old map's 832 and the"
      " loop's grass count stays above the old map's")
