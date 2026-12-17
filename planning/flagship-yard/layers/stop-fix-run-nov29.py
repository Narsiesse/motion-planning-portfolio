#!/usr/bin/env python3
"""
stop-fix-run-nov29.py - the Nov 29 STOP fix: apply
his ground-truth STOP measure to the FROBI finish
build and re-run the planner + checker end to end.

HIS ORDER (Nov 29, lifting his own Nov 13
deferral): "just do it for now, only fix is a
ground truth measure."

THE GROUND TRUTH (his, Nov 13, 01:32 - exit-
driver-loop README, questions-list-nov13.md,
resurvey-questions-nov13.md): the real STOP sits
~15-20 m further west in the deeper parking lot
in front of the bays; in front of B7 is open
parking - no grass. Deferred Nov 13 ("deal with
it later, noted"); ordered applied Nov 29.

THE FIX (one knob only): the STOP in the map
module moves west 17 m - (67, 45) -> (50, 45) -
in the new versioned map file
frobi-map-run2-stopfix-nov29.py. The tape file is
NOT overwritten. 17 m is the middle of his stated
15-20 m band: his measure is a ballpark (a STOP
is a condition, not a point - straight, in line
with the bay, in the open lot), and the map names
no feature inside the band that picks one end
over the other, so the band's middle is the
honest single value. The row does not move:
y = 45 is the row the entry's north arc (R 10)
delivers, one radius north of the west row
(y = 35). Nothing else changes - same entry
construction, same back-up construction, same
exit line (the Nov 28 re-anchored waypoints),
same judges.

MAPS: OLD = frobi-map-run2-tape-nov28.py (the
current build, STOP (67, 45)); NEW =
frobi-map-run2-stopfix-nov29.py (STOP (50, 45)).
PLANNER + JUDGES: Run 2's own - the tuned preset
(run2-tuned-preset-nov13.py, trial 217 knobs) and
its true_judge; the back-up judged exactly as
the tape job judged it (footprint_check +
combo_check on the straight STOP -> B7 segment);
A* START -> STOP and the exit loop judged as
cell paths (check_route + footprint + combo, the
exit-reanchor judge form).

PREDICTIONS, stated before the run (misses
stand):
  P1  The tuned preset still passes on the
      shifted map; its steps and cost rise by
      about the shift (the west leg runs 17 m
      longer); its peaks live at the bend and
      the bottom arc, east of the move, and do
      not change in kind.
  P2  The back-up length grows from 44.18 m to
      about 45.9 m (the straight distance
      (50, 45) -> (63, 1)) and its grass stays
      0 - the whole corridor is open lot.
  P3  The back-up's combo check still PASSes:
      a straight reverse is a straight reverse,
      the follow-model trailer tracks the
      tractor's line, and the line ends on
      B7's point inside the 4 m notch.
  P4  (control) The exit loop's numbers on the
      shifted map are identical to the digit to
      the tape map's: 142 steps, cost 1504,
      checker PASS, 0 trailer grass corners.
      The STOP is not on the exit; any
      difference is a finding about this build,
      not the yard.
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


OLD = load("frobi_map_run2_tape",
           "frobi-map-run2-tape-nov28.py")
NEW = load("frobi_map_run2_stopfix",
           "frobi-map-run2-stopfix-nov29.py")
T = load("tuned_preset", "run2-tuned-preset-nov13.py")

MAPS = (("OLD STOP (67, 45)", OLD),
        ("NEW STOP (50, 45)", NEW))


def judge_cells(mod, cells):
    """The exit-reanchor judge form for a cell
    path: route checker + footprint + combo."""
    pts = [(x + 0.5, y + 0.5) for (x, y) in cells]
    heads = mod.headings_of(pts)
    cost = mod.price_path(cells)
    ok_chk, msg = mod.check_route(
        mod.BLOCKED, cells, cells[0], cells[-1],
        cost)
    (fok, _, f_fail, f_grass, _, _, f_curb, _) = \
        mod.footprint_check(pts, heads)
    (cok, _, c_worst, c_ws, _, _, _, _,
     c_fail, c_grass, c_curb, _) = \
        mod.combo_check(pts, heads)
    return {
        "steps": len(cells) - 1, "cost": cost,
        "checker": ok_chk, "checker_msg": msg,
        "f_ok": fok, "f_grass": f_grass,
        "f_curb": f_curb, "f_fail": f_fail,
        "c_ok": cok, "peak": c_worst,
        "peak_step": c_ws, "c_fail": c_fail,
        "c_grass": c_grass, "c_curb": c_curb,
    }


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


print("=" * 64)
print("PART 1 - THE STOP FACTS, BOTH MAPS")
print("=" * 64)
for tag, mod in MAPS:
    docked = set()
    for _, tcells in mod.docked_trailer_cells():
        docked |= tcells
    d = math.hypot(mod.STOP_PT[0] - mod.B7_PT[0],
                   mod.STOP_PT[1] - mod.B7_PT[1])
    ang = math.degrees(math.atan2(
        abs(mod.STOP_PT[0] - mod.B7_PT[0]),
        abs(mod.STOP_PT[1] - mod.B7_PT[1])))
    print(f"[{tag}] STOP cell {mod.STOP_CELL}: "
          f"blocked = {mod.STOP_CELL in mod.BLOCKED}"
          f" (expect False); in a docked trailer: "
          f"{mod.STOP_CELL in docked} (expect "
          f"False); STOP -> B7 straight distance "
          f"{d:.2f} m; the back-up line runs "
          f"{ang:.1f} deg off B7's column")

print()
print("=" * 64)
print("PART 2 - THE TUNED PRESET (ENTRY), BOTH MAPS")
print("=" * 64)
preset_rows = {}
for tag, mod in MAPS:
    T.M = mod
    pts = T.build_tuned_preset()
    j = T.true_judge(pts)
    bp, _ = T.bend_peak(pts, j["heads"])
    preset_rows[tag] = j
    print(f"PRESET [{tag}]: steps {j['steps']}, "
          f"length {j['length']:.2f} m, cost "
          f"{j['cost']}; whole peak {j['peak']:.1f} "
          f"deg, bend peak {bp:.1f} deg; checker "
          f"{j['checker']}, grass {j['grass']}, "
          f"hard {j['hard']}, curb {j['curb']}; "
          f"NO ISSUES {j['pass']}")

print()
print("=" * 64)
print("PART 3 - THE BACK-UP STOP -> B7, BOTH MAPS")
print("=" * 64)
backup_rows = {}
for tag, mod in MAPS:
    pts = [mod.STOP_PT] + mod.straight_pts(
        mod.STOP_PT[0], mod.STOP_PT[1],
        mod.B7_PT[0], mod.B7_PT[1])
    heads = mod.headings_of(pts)
    (fok, _, f_fail, f_grass, _, _, f_curb, _) = \
        mod.footprint_check(pts, heads)
    (cok, _, c_worst, _, _, _, _, _, c_fail,
     c_grass, c_curb, _) = mod.combo_check(
        pts, heads)
    backup_rows[tag] = {
        "steps": len(pts) - 1,
        "length": mod.preset_length(pts),
        "f_ok": fok, "f_grass": f_grass,
        "f_curb": f_curb, "f_fail": f_fail,
        "c_ok": cok, "peak": c_worst,
        "c_grass": c_grass, "c_curb": c_curb,
        "c_fail": c_fail}
    print(f"BACK-UP [{tag}]: {len(pts) - 1} steps,"
          f" {mod.preset_length(pts):.2f} m; "
          f"footprint "
          f"{'PASS' if fok else 'FAIL'} (grass "
          f"{f_grass}, curb {f_curb}); combo "
          f"{'PASS' if cok else 'FAIL'} (peak "
          f"{c_worst:.1f} deg, grass {c_grass}, "
          f"curb {c_curb})")
    if not fok:
        print(f"  footprint fail detail: {f_fail}")
    if not cok:
        print(f"  combo fail detail: {c_fail}")

print()
print("=" * 64)
print("PART 4 - A* START -> STOP (CONTROL), BOTH MAPS")
print("=" * 64)
for tag, mod in MAPS:
    cells, cost = mod.astar_paved(
        mod.BLOCKED, mod.START, mod.STOP_CELL)
    if cells is None:
        print(f"A* [{tag}]: NO PATH")
        continue
    j = judge_cells(mod, cells)
    print(f"A* [{tag}]: {j['steps']} steps, cost "
          f"{j['cost']}; route checker "
          f"{'PASS' if j['checker'] else 'FAIL'}; "
          f"footprint "
          f"{'PASS' if j['f_ok'] else 'FAIL'} "
          f"(grass {j['f_grass']}, curb "
          f"{j['f_curb']}); combo "
          f"{'PASS' if j['c_ok'] else 'FAIL'} "
          f"(peak {j['peak']:.1f} deg, grass "
          f"{j['c_grass']}, curb {j['c_curb']})")

print()
print("=" * 64)
print("PART 5 - THE EXIT LOOP (NOV 28 RE-ANCHORED), "
      "BOTH MAPS")
print("=" * 64)
EXIT_WAYPOINTS = [(63, 1), (63, 12), (66, 23),
                  (128, 25), (127, 44), (120, 58),
                  (95, 66)]
exit_rows = {}
for tag, mod in MAPS:
    cells = build_loop(EXIT_WAYPOINTS)
    j = judge_cells(mod, cells)
    exit_rows[tag] = j
    print(f"EXIT [{tag}]: {j['steps']} steps, cost "
          f"{j['cost']}; route checker "
          f"{'PASS' if j['checker'] else 'FAIL'}; "
          f"footprint grass {j['f_grass']}, curb "
          f"{j['f_curb']}; combo "
          f"{'PASS' if j['c_ok'] else 'FAIL'} "
          f"(peak {j['peak']:.1f} deg, trailer "
          f"grass {j['c_grass']}, curb "
          f"{j['c_curb']})")

print()
print("=" * 64)
print("PART 6 - THE FINISH VERDICT ON THE SHIFTED "
      "BUILD")
print("=" * 64)
ntag = "NEW STOP (50, 45)"
pj = preset_rows[ntag]
bj = backup_rows[ntag]
ej = exit_rows[ntag]
finish_ok = bool(pj["pass"]) and bj["f_ok"] \
    and bj["c_ok"] and bj["f_grass"] == 0 \
    and bj["c_grass"] == 0 and ej["checker"] \
    and ej["c_grass"] == 0
print(f"preset NO ISSUES: {pj['pass']}; back-up "
      f"footprint PASS: {bj['f_ok']}, combo PASS: "
      f"{bj['c_ok']}, grass (footprint + combo): "
      f"{bj['f_grass']} + {bj['c_grass']}; exit "
      f"checker PASS: {ej['checker']}, exit "
      f"trailer grass: {ej['c_grass']}")
print(f"FINISH VERDICT [NEW]: "
      f"{'PASS' if finish_ok else 'FAIL'}")
