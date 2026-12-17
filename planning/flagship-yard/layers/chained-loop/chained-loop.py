# %% [md]
# # The chained loop — the weld's second half
#
# One continuous run: **Yard A yard run → the road leg → Yard B yard
# run → the road leg back → Yard A gate**, closed where it started,
# with **one checker over the whole loop**.
#
# This build ASSEMBLES the existing Run 2 pieces; it rebuilds
# nothing:
#
# - Yard A entry: the tuned preset, its own true-geometry judge, on
#   the tuned map layer (gate moved back — one map instance).
# - Yard A back-up: the Run 2 back-up, judged the way Run 2 judged it.
# - Yard A exit: the tuned exit loop in its settled configuration.
# - The road leg: the drive model's segment table and wait model,
#   carried over with anonymized names and ONE correction (CR1).
# - Yard B: the second yard's Run 2 build, run as-is; the chained
#   stage table must reproduce its own printed numbers exactly.
#
# Anonymized throughout: Yard A / Yard B, the arterial, Junction
# J1/J2/J3, the roundabout, the pedestrian crosswalk. No real
# company, site, street, or town name appears in this notebook or
# its outputs.
#
# **CR1 — the correction this build lands.** The source drive model
# listed the mid-route crossing point as a traffic light and counted
# it in the reds bucket. The driver's ground truth (Nov 21): that
# point is a **pedestrian crosswalk with a light — not a traffic
# light**; it stops the vehicle only if a pedestrian has activated
# it. Here it is its own decision-point type: never in any red
# count, charged a stated 20 s only in the scenario where it is
# activated. The true signal junctions are three.

# %%
import contextlib
import glob
import importlib.util
import io
import json
import math
import os
import platform
import sys
import tempfile
import time
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T0 = time.perf_counter()
TIMING = {}


def stamp(tag, t_start):
    TIMING[tag] = round(time.perf_counter() - t_start, 3)


def say(*args):
    print(*args, flush=True)


say("=" * 64)
say("THE CHAINED LOOP — Yard A -> road -> Yard B -> road -> Yard A")
say("machine: %s" % platform.platform())
say("python: %s" % sys.version.split()[0])
say("cpus: %s" % os.cpu_count())

# --- locate the layers root and load the source builds -----------
# The source builds are found by file pattern and by their contents
# (this build is anonymized; it does not write the yards' names).
_here = os.getcwd()
LAYERS = None
for _up in range(5):
    _cand = _here if _up == 0 else os.path.normpath(
        os.path.join(_here, *([".."] * _up)))
    if os.path.exists(os.path.join(_cand, "frobi-map-run2.py")):
        LAYERS = _cand
        break
assert LAYERS, "layers root not found from %s" % _here
say("layers root located")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_t = time.perf_counter()
# The tuned exit module loads, in one chain: the gate-variants
# layer, the tuned preset, and the shared Run 2 map — and applies
# the gate move to that one map instance. E.M is that map; E.T is
# the tuned preset module on the same instance.
E = _load("tuned_exit", os.path.join(
    LAYERS, "run2-tuned-exit-nov13.py"))
M = E.M
T = E.T
stamp("load Yard A sources", _t)

# %% [md]
# ## Yard A — stage 1: the entry (tuned preset)
#
# The fence-parallel entry with the bigger turn, judged by its own
# true-geometry judge: the fence is the straight line, grass is the
# hard fail, articulation is reported against the 50° working line.

# %%
_t = time.perf_counter()
entry_pts = T.build_tuned_preset()
je = T.true_judge(entry_pts)
entry_heads = je["heads"]
say("-" * 64)
say("YARD A ENTRY (tuned preset, true-geometry judge)")
say("  steps %d  length %.2f m  cost %d"
    % (je["steps"], je["length"], je["cost"]))
say("  route checker %s  turn %s  fold %s"
    % (je["checker"], je["turn"], je["fold"]))
say("  articulation peak %.1f deg (50 deg working line)"
    % je["peak"])
say("  grass %d  hard %d  curb %d  fence-raster contacts %d "
    "(counted, not violations)"
    % (je["grass"], je["hard"], je["curb"], je["raster"]))
say("  min clearance to the fence line: %.2f m"
    % je["clearance"])
say("  NO ISSUES: %s" % je["pass"])
say("  final heading at the stop point: %.1f deg"
    % entry_heads[-1])
stamp("Yard A entry", _t)

# %% [md]
# ## Yard A — stage 2: the back-up, and the STOP condition
#
# A stop is a condition, not a point: straight, and in line with
# the bay. Checked as numbers — the entry's final heading against
# the back-up's facing line (bar: within 10°), and the back-up
# running as one straight segment from the stop point into Bay 7,
# judged the way Run 2 judged it (the line-up portion under the
# footprint and combo judges; the whole move under the grid route
# checker).

# %%
_t = time.perf_counter()
bk_pts = [M.STOP_PT] + M.straight_pts(
    M.STOP_PT[0], M.STOP_PT[1], M.B7_PT[0], M.B7_PT[1])
bk_len = M.preset_length(bk_pts)
bk_cost = int(round(10 * bk_len))
# the line-up portion: all but the last 17 m of the reverse
_split = None
_acc = 0.0
for _i in range(1, len(bk_pts)):
    _acc += math.hypot(bk_pts[_i][0] - bk_pts[_i - 1][0],
                       bk_pts[_i][1] - bk_pts[_i - 1][1])
    if _acc >= bk_len - 17.0:
        _split = _i
        break
lu_pts = bk_pts[:_split + 1]
face_head = math.degrees(math.atan2(
    M.STOP_PT[1] - M.B7_PT[1], M.STOP_PT[0] - M.B7_PT[0]))
rev_pts = list(reversed(lu_pts))
rev_heads = [face_head] * len(rev_pts)
(bk_fok, _, bk_ffail, bk_fgrass, _, _, bk_fcurb, _) = \
    M.footprint_check(rev_pts, rev_heads)
(bk_cok, _, bk_cworst, _, _, _, _, _, bk_cfail, bk_cgrass,
 bk_ccurb, _) = M.combo_check(rev_pts, rev_heads)


def _step_toward(cur, target):
    """The source builds' greedy step helper, unchanged."""
    dx = target[0] - cur[0]
    dy = target[1] - cur[1]
    return (cur[0] + (0 if dx == 0 else (1 if dx > 0 else -1)),
            cur[1] + (0 if dy == 0 else (1 if dy > 0 else -1)))


bk_cells = [M.STOP]
while bk_cells[-1] != M.B7:
    bk_cells.append(_step_toward(bk_cells[-1], M.B7))
bk_grid_cost = M.price_path(bk_cells)
bk_ok, bk_msg = M.check_route(M.BLOCKED, bk_cells, M.STOP, M.B7,
                              bk_grid_cost)
stop_agree = abs(entry_heads[-1] - face_head)
say("-" * 64)
say("YARD A BACK-UP (one straight reverse, stop point -> Bay 7)")
say("  continuous: %d steps, %.2f m, cost %d"
    % (len(bk_pts) - 1, bk_len, bk_cost))
say("  line-up portion: footprint %s (grass %d, curb %d); "
    "combo %s — peak %.1f deg, trailer grass %d, curb %d"
    % ("PASS" if bk_fok else "FAIL", bk_fgrass, bk_fcurb,
       "PASS" if bk_cok else "FAIL", bk_cworst, bk_cgrass,
       bk_ccurb))
say("  grid: %d steps, cost %d; route checker: %s — %s"
    % (len(bk_cells) - 1, bk_grid_cost,
       "PASS" if bk_ok else "FAIL", bk_msg))
say("  STOP CONDITION: entry arrives heading %.1f deg; the "
    "back-up's facing line is %.1f deg; agreement %.1f deg "
    "(bar 10) — %s"
    % (entry_heads[-1], face_head, stop_agree,
       "MET" if stop_agree <= 10.0 else "NOT MET"))
stamp("Yard A back-up", _t)

# %% [md]
# ## Yard A — stage 3: the exit (tuned loop, settled configuration)
#
# His exit loop with the three settled knob turns applied — the
# east-side leg 1 m west, the gate-road approach lowered, and the
# staircase corners merged into single corners and filleted at
# R 6 m — reproduced here exactly as the source build settled it,
# and judged by that build's own continuous judge, corner scan,
# and follower.

# %%
_t = time.perf_counter()
EXIT_WPS = [(63, 1), (63, 12), (66, 23), (128, 25), (129, 44),
            (120, 56), (95, 65)]
exit_cells0 = E.build_loop(EXIT_WPS)
exit_spine = E.spine_from_cells(exit_cells0)
exit_merged, exit_merges = E.merge_spine(exit_spine)
exit_pts, exit_fitted = E.fillet_path(exit_merged, 6.0)
jx = E.judge_continuous(exit_pts)
exit_clean = E.cont_clean(jx, exit_pts)
fx = E.follower_report(exit_pts)
say("-" * 64)
say("YARD A EXIT (tuned loop, settled configuration)")
say("  smoothed: %d steps, %.2f m, cost %d"
    % (jx["steps"], jx["length"], jx["cost"]))
say("  checker %s  turn %s  fold %s"
    % (jx["checker"], jx["turn"], jx["fold"]))
say("  combo peak %.1f deg (50 deg working line)"
    % jx["combo"][2])
say("  corner scan: grass %d  hard %d  outside %d  curb %d  "
    "patch cells %d; fence line never crossed (tractor "
    "%.2f m, trailer %.2f m clear)"
    % (jx["scan"]["grass"], jx["scan"]["hard"],
       jx["scan"]["outside"], jx["scan"]["curb"],
       jx["scan"]["patch_cells"],
       -jx["scan"]["jog_tractor"][0],
       -jx["scan"]["jog_trailer"][0]))
say("  artefact contacts at the docked start (named, as in "
    "the source): %d" % len(jx["scan"]["artefact"]))
say("  settled clean bar: %s" % exit_clean)
say("  follower: reached the gate %s, biggest error %.2f m, "
    "final %.2f m; pavement %s"
    % (fx["reached"], fx["biggest"], fx["final"],
       fx["pave_ok"]))
stamp("Yard A exit", _t)

# %% [md]
# ## The road leg — the drive model, corrected (CR1)
#
# The source model's segment table and wait model, carried over:
# same segment lengths, same wait constants, same 50 km/h moving
# speed. Two changes only: anonymized names, and the correction —
# the mid-route crossing point is a **pedestrian crosswalk with a
# light**, its own decision-point type. It is never counted as a
# red light; it charges a stated 20 s only when activated.
#
# Scenarios (the source's pair): **A** — no reds, crosswalk not
# activated, roundabout clear. **B** — two reds drawn from the
# three true signal junctions, crosswalk activated, roundabout
# busy.

# %%
_t = time.perf_counter()
# (name, km, decision point at the end of the segment)
SEGMENTS = [
    ("Yard A gate to the end of the driveway", 0.15, None),
    ("Right turn onto the yard road",          0.35, None),
    ("The arterial to Junction J1",            0.90, "signal"),
    ("The arterial to the roundabout",         0.80, "roundabout"),
    ("The arterial to the pedestrian crosswalk",
     0.70, "pedestrian_crosswalk"),
    ("The arterial to Junction J2",            0.60, "signal"),
    ("The arterial to Junction J3",            0.50, "signal"),
    ("Past the side road to the median end, left in",
     0.60, "gate"),
]
ROAD_KM = sum(s[1] for s in SEGMENTS)
STRAIGHT_KM = 3.41   # the source model's verified straight-line
                     # distance, carried as its published figure
SPEED_KMH = 50.0     # stated assumption, as in the source
MOVING_S = ROAD_KM / SPEED_KMH * 3600

RED_LIGHT_S = 30     # a red light costs 30 s (source, unchanged)
PED_WAIT_S = 20      # crosswalk activated: stated simulation wait
ROUNDABOUT_BUSY_S = 15
FOB_GATE_S = 20      # Yard B entrance gate stop — every entry
PAD_GATE_S = 10      # Yard B pressure-pad gate — every exit
STOP_SIGN_S = 5      # the stop sign at the Yard B exit


def census():
    c = {"signal": 0, "roundabout": 0,
         "pedestrian_crosswalk": 0, "gate": 0}
    for _, _, point in SEGMENTS:
        if point:
            c[point] += 1
    return c


def road_time(direction, reds, ped_active, roundabout_busy):
    """Total seconds and the wait breakdown. The crosswalk is
    charged only when activated, and never as a red."""
    waits = {"gate": FOB_GATE_S if direction == "out"
             else STOP_SIGN_S + PAD_GATE_S,
             "reds": reds * RED_LIGHT_S,
             "pedestrian_crosswalk":
                 PED_WAIT_S if ped_active else 0,
             "roundabout":
                 ROUNDABOUT_BUSY_S if roundabout_busy else 0}
    return MOVING_S + sum(waits.values()), waits


def check_road_time(reported, direction, reds, ped_active,
                    roundabout_busy):
    total, _ = road_time(direction, reds, ped_active,
                         roundabout_busy)
    return abs(reported - total) < 0.51


def check_road_distance(claimed_km):
    if abs(claimed_km - STRAIGHT_KM) < 0.05:
        return False   # the straight line claimed as road distance
    return abs(claimed_km - ROAD_KM) < 0.005


ROAD = {}
for _label, _dir, _reds, _ped, _rb in (
        ("out_A", "out", 0, False, False),
        ("out_B", "out", 2, True, True),
        ("back_A", "in", 0, False, False),
        ("back_B", "in", 2, True, True)):
    _total, _waits = road_time(_dir, _reds, _ped, _rb)
    ROAD[_label] = _total
    ROAD[_label + "_waits"] = _waits

CENSUS = census()
say("-" * 64)
say("THE ROAD LEG (source model, corrected per CR1)")
say("  road distance %.2f km — segment sum, an estimate as "
    "the source left it" % ROAD_KM)
say("  distance checker on the segment sum: %s; on the "
    "straight line: %s (expect PASS / FAIL)"
    % ("PASS" if check_road_distance(ROAD_KM) else "FAIL",
       "PASS" if check_road_distance(STRAIGHT_KM) else "FAIL"))
say("  decision-point census per direction: %s" % CENSUS)
say("  moving time at 50 km/h: %.0f s" % MOVING_S)
say("  OUTBOUND  A %.0f s | B %.0f s   RETURN  A %.0f s | "
    "B %.0f s"
    % (ROAD["out_A"], ROAD["out_B"], ROAD["back_A"],
       ROAD["back_B"]))
say("  ROUND TRIP A %.0f s | B %.0f s"
    % (ROAD["out_A"] + ROAD["back_A"],
       ROAD["out_B"] + ROAD["back_B"]))
say("  time checker, outbound B as reported: %s; with the "
    "crosswalk wait left out: %s (expect PASS / FAIL)"
    % ("PASS" if check_road_time(ROAD["out_B"], "out", 2, True,
                                 True) else "FAIL",
       "PASS" if check_road_time(ROAD["out_B"] - PED_WAIT_S,
                                 "out", 2, True, True)
       else "FAIL"))
stamp("road leg", _t)

# %% [md]
# ## Yard B — the second yard's Run 2 build, run as-is
#
# One road, a backwards L: in at the north gate, turn onto the
# long east lane, south past the bays, stop past the target bay,
# back in across the apron, dwell, pull out, south and around the
# small building to the pressure-pad gate. The source build is
# located by its contents and executed unchanged; its own printed
# numbers are captured, and the chained stage table below must
# reproduce them exactly — that equality is a gate inside this run,
# not a claim about it.

# %%
_t = time.perf_counter()
_cands = []
for _py in glob.glob(os.path.join(LAYERS, "*-run2", "*.py")):
    with open(_py) as _fh:
        _src = _fh.read()
    if "GATE_IN" in _src and "backup_preset" in _src \
            and "trailer_sweep" in _src:
        _cands.append(_py)
assert len(_cands) == 1, "Yard B source build not located"
_buf = io.StringIO()
_scratch = tempfile.mkdtemp(prefix="chained-loop-yardb-")
_cwd = os.getcwd()
try:
    os.chdir(_scratch)
    with contextlib.redirect_stdout(_buf):
        B = _load("yard_b_run2", _cands[0])
finally:
    os.chdir(_cwd)
YB_PRINTS = _buf.getvalue()


def _path_m(pts):
    return sum(math.hypot(pts[i][0] - pts[i - 1][0],
                          pts[i][1] - pts[i - 1][1])
               for i in range(1, len(pts)))


def _grab(pattern):
    import re
    m = re.search(pattern, YB_PRINTS)
    assert m, "source print not found: %s" % pattern
    return m.groups()


YB = {}
YB["entry_steps"] = len(B.entry_preset) - 1
YB["entry_cost"] = B.preset_cost(B.entry_preset)
YB["entry_m"] = _path_m(B.entry_preset)
YB["astar_steps"], YB["astar_cost"] = (
    len(B.astar(B.GATE_IN, B.STOP)[0]) - 1,
    B.astar(B.GATE_IN, B.STOP)[1])
YB["backup_steps"] = len(B.backup_preset) - 1
YB["backup_cost"] = B.preset_cost(B.backup_preset)
YB["backup_m"] = _path_m(B.backup_preset)
YB["pullout_steps"] = len(B.pullout_preset) - 1
YB["pullout_cost"] = B.preset_cost(B.pullout_preset)
YB["pullout_m"] = _path_m(B.pullout_preset)
YB["exit_steps"] = len(B.exit_preset) - 1
YB["exit_cost"] = B.preset_cost(B.exit_preset)
YB["exit_m"] = _path_m(B.exit_preset)
YB["sweep_entry"] = B.trailer_sweep(B.entry_preset)
YB["sweep_out"] = B.trailer_sweep(
    B.pullout_preset + B.exit_preset[1:])
YB["sweep_backin"] = B.trailer_sweep(
    list(reversed(B.backup_preset)))

# the reproduction gate: the chained numbers vs the source's own
# printed numbers, parsed from its run
_src_entry = _grab(r"ENTRY preset \(his line\): (\d+) steps, "
                   r"cost (\d+)")
_src_astar = _grab(r"ENTRY A\* cheapest: (\d+) steps, cost (\d+)")
_src_back = _grab(r"BACK-IN preset \(reverse, from past the "
                  r"bay\): (\d+) steps, cost (\d+)")
_src_pull = _grab(r"PULL-OUT preset: (\d+) steps, cost (\d+)")
_src_exit = _grab(r"EXIT preset: (\d+) steps, cost (\d+)")
_src_sw1 = _grab(r"COMBO SWEEP \(entry\): peak articulation "
                 r"([\d.]+) deg")
_src_sw2 = _grab(r"COMBO SWEEP \(pull-out \+ exit\): peak "
                 r"articulation ([\d.]+) deg")
_src_sw3 = _grab(r"COMBO SWEEP \(back-in, run in travel "
                 r"order\): peak articulation ([\d.]+) deg")
YB_REPRO = (
    (YB["entry_steps"], YB["entry_cost"])
    == (int(_src_entry[0]), int(_src_entry[1]))
    and (YB["astar_steps"], YB["astar_cost"])
    == (int(_src_astar[0]), int(_src_astar[1]))
    and (YB["backup_steps"], YB["backup_cost"])
    == (int(_src_back[0]), int(_src_back[1]))
    and (YB["pullout_steps"], YB["pullout_cost"])
    == (int(_src_pull[0]), int(_src_pull[1]))
    and (YB["exit_steps"], YB["exit_cost"])
    == (int(_src_exit[0]), int(_src_exit[1]))
    and abs(YB["sweep_entry"][0] - float(_src_sw1[0])) < 0.051
    and abs(YB["sweep_out"][0] - float(_src_sw2[0])) < 0.051
    and abs(YB["sweep_backin"][0] - float(_src_sw3[0])) < 0.051)

say("-" * 64)
say("YARD B (source build run as-is; chained table vs its own "
    "printed numbers)")
say("  ENTRY preset: %d steps, cost %d (%.1f m); A* cheapest: "
    "%d steps, cost %d"
    % (YB["entry_steps"], YB["entry_cost"], YB["entry_m"],
       YB["astar_steps"], YB["astar_cost"]))
say("  BACK-IN preset (reverse): %d steps, cost %d (%.1f m) — "
    "docked at the empty bay"
    % (YB["backup_steps"], YB["backup_cost"], YB["backup_m"]))
say("  PULL-OUT preset: %d steps, cost %d (%.1f m)"
    % (YB["pullout_steps"], YB["pullout_cost"], YB["pullout_m"]))
say("  EXIT preset: %d steps, cost %d (%.1f m, grade steps "
    "included)" % (YB["exit_steps"], YB["exit_cost"],
                    YB["exit_m"]))
say("  combo sweeps: entry peak %.1f deg (clearance %.2f m); "
    "pull-out + exit peak %.1f deg (%.2f m); back-in peak "
    "%.1f deg (%.2f m)"
    % (YB["sweep_entry"][0], YB["sweep_entry"][1],
       YB["sweep_out"][0], YB["sweep_out"][1],
       YB["sweep_backin"][0], YB["sweep_backin"][1]))
say("  REPRODUCTION GATE (chained table == source prints): %s"
    % ("PASS" if YB_REPRO else "FAIL"))
stamp("Yard B", _t)

# %% [md]
# ## The loop — one checker over the whole chain
#
# The stages are assembled in order and handed to a single loop
# checker, which verifies: every handoff is continuous (same
# point, same cell, adjacent cells at the source's own joint, or
# the same named gate), every stage starts on the anchor its
# source build defines, the chain closes at the Yard A gate, every
# stage's own verdict stands, the decision-point census is the
# corrected one, and the loop totals equal an independent re-sum.
# Three sabotage cases must FAIL it: the crosswalk wait dropped,
# the crosswalk counted as a red light (the old way), and a stage
# start shifted off its anchor. (The anchor check is finding F1:
# the first desk run's shifted-start sabotage slipped past the
# label-based gate handoff until the anchors were added — see
# the build note.)

# %%
_t = time.perf_counter()
YARD_SPEED_MS = 5.0 / 3.6   # stated yard crawl, 5 km/h
DWELL_S = 120               # stated dwell at each dock


def _yt(dist_m):
    return dist_m / YARD_SPEED_MS


STAGES = [
    {"name": "Yard A entry", "dist_m": je["length"],
     "time_A": _yt(je["length"]), "time_B": _yt(je["length"]),
     "start_label": "Yard A gate", "start_pt": M.START_PT,
     "anchor_pt": M.START_PT,
     "end_pt": M.STOP_PT, "end_cell": M.STOP,
     "ok": bool(je["pass"]), "peak": je["peak"]},
    {"name": "Yard A back-up", "dist_m": bk_len,
     "time_A": _yt(bk_len), "time_B": _yt(bk_len),
     "start_pt": M.STOP_PT, "start_cell": M.STOP,
     "anchor_cell": M.STOP,
     "end_pt": M.B7_PT, "end_cell": M.B7,
     "ok": bool(bk_fok and bk_cok and bk_ok),
     "peak": bk_cworst},
    {"name": "Yard A dwell", "dist_m": 0.0,
     "time_A": DWELL_S, "time_B": DWELL_S,
     "start_cell": M.B7, "end_cell": M.B7, "ok": True,
     "anchor_cell": M.B7,
     "peak": None},
    {"name": "Yard A exit", "dist_m": jx["length"],
     "time_A": _yt(jx["length"]), "time_B": _yt(jx["length"]),
     "start_cell": M.B7, "end_pt": exit_pts[-1],
     "anchor_cell": M.B7,
     "end_label": "Yard A gate",
     "ok": bool(exit_clean and fx["reached"]),
     "peak": jx["combo"][2]},
    {"name": "Road leg out", "dist_m": ROAD_KM * 1000,
     "time_A": ROAD["out_A"], "time_B": ROAD["out_B"],
     "start_label": "Yard A gate", "end_label": "Yard B gate",
     "ok": bool(check_road_distance(ROAD_KM)
                and check_road_time(ROAD["out_B"], "out", 2,
                                    True, True)),
     "peak": None},
    {"name": "Yard B entry", "dist_m": YB["entry_m"],
     "time_A": _yt(YB["entry_m"]), "time_B": _yt(YB["entry_m"]),
     "start_label": "Yard B gate", "start_cell": B.GATE_IN,
     "anchor_cell": B.GATE_IN,
     "end_cell": B.STOP, "ok": bool(YB_REPRO),
     "peak": YB["sweep_entry"][0]},
    {"name": "Yard B back-in", "dist_m": YB["backup_m"],
     "time_A": _yt(YB["backup_m"]),
     "time_B": _yt(YB["backup_m"]),
     "start_cell": B.STOP, "end_cell": B.DOCK,
     "anchor_cell": B.STOP,
     "ok": bool(YB_REPRO), "peak": YB["sweep_backin"][0]},
    {"name": "Yard B dwell", "dist_m": 0.0,
     "time_A": DWELL_S, "time_B": DWELL_S,
     "start_cell": B.DOCK, "end_cell": B.DOCK, "ok": True,
     "anchor_cell": B.DOCK,
     "peak": None},
    {"name": "Yard B pull-out", "dist_m": YB["pullout_m"],
     "time_A": _yt(YB["pullout_m"]),
     "time_B": _yt(YB["pullout_m"]),
     "start_cell": B.DOCK, "end_cell": B.pullout_preset[-1],
     "anchor_cell": B.DOCK,
     "ok": bool(YB_REPRO), "peak": None},
    {"name": "Yard B exit", "dist_m": YB["exit_m"],
     "time_A": _yt(YB["exit_m"]), "time_B": _yt(YB["exit_m"]),
     "start_cell": B.exit_preset[0], "end_cell": B.EXIT,
     "anchor_cell": B.exit_preset[0],
     "end_label": "Yard B gate", "ok": bool(YB_REPRO),
     "peak": YB["sweep_out"][0]},
    {"name": "Road leg back", "dist_m": ROAD_KM * 1000,
     "time_A": ROAD["back_A"], "time_B": ROAD["back_B"],
     "start_label": "Yard B gate", "end_label": "Yard A gate",
     "ok": bool(check_road_distance(ROAD_KM)
                and check_road_time(ROAD["back_B"], "in", 2,
                                    True, True)),
     "peak": None},
]

TOTALS = {
    "dist_m": sum(s["dist_m"] for s in STAGES),
    "time_A": sum(s["time_A"] for s in STAGES),
    "time_B": sum(s["time_B"] for s in STAGES),
}
LOOP_PEAK = max(s["peak"] for s in STAGES
                if s["peak"] is not None)

EXPECTED_CENSUS = {"signal": 3, "roundabout": 1,
                   "pedestrian_crosswalk": 1, "gate": 1}


def _handoff(a, b):
    if a.get("end_label") and \
            a["end_label"] == b.get("start_label"):
        return True, "named gate"
    ae, bs = a.get("end_cell"), b.get("start_cell")
    if ae is not None and bs is not None:
        if ae == bs:
            return True, "same cell"
        if max(abs(ae[0] - bs[0]), abs(ae[1] - bs[1])) <= 1:
            return True, "adjacent cells (the source's joint)"
    ap, bp = a.get("end_pt"), b.get("start_pt")
    if ap is not None and bp is not None and \
            math.hypot(ap[0] - bp[0], ap[1] - bp[1]) <= 0.01:
        return True, "same point"
    return False, "NO CONTINUITY"


def check_loop(stages, totals, census_dict):
    problems = []
    for i in range(len(stages) - 1):
        ok_h, how = _handoff(stages[i], stages[i + 1])
        if not ok_h:
            problems.append("handoff %s -> %s: %s"
                            % (stages[i]["name"],
                               stages[i + 1]["name"], how))
    if stages[-1].get("end_label") != \
            stages[0].get("start_label"):
        problems.append("the loop does not close at its "
                        "starting gate")
    for s in stages:
        ac = s.get("anchor_cell")
        if ac is not None and s.get("start_cell") != ac:
            problems.append("stage start off its source "
                            "anchor: %s" % s["name"])
        ap = s.get("anchor_pt")
        if ap is not None:
            sp = s.get("start_pt")
            if sp is None or math.hypot(
                    sp[0] - ap[0], sp[1] - ap[1]) > 0.01:
                problems.append("stage start off its source "
                                "anchor: %s" % s["name"])
        if not s["ok"]:
            problems.append("stage verdict down: %s"
                            % s["name"])
    if census_dict != EXPECTED_CENSUS:
        problems.append("census %s — not the corrected census"
                        % (census_dict,))
    d = sum(s["dist_m"] for s in stages)
    ta = sum(s["time_A"] for s in stages)
    tb = sum(s["time_B"] for s in stages)
    if abs(d - totals["dist_m"]) > 0.05:
        problems.append("distance total does not re-sum")
    if abs(ta - totals["time_A"]) > 0.6 or \
            abs(tb - totals["time_B"]) > 0.6:
        problems.append("time totals do not re-sum")
    return (not problems), problems


LOOP_OK, LOOP_PROBLEMS = check_loop(STAGES, TOTALS, CENSUS)

# negative controls — each must FAIL the loop checker
_nc1_totals = dict(TOTALS)
_nc1_totals["time_B"] = TOTALS["time_B"] - PED_WAIT_S
NC1_OK, _ = check_loop(STAGES, _nc1_totals, CENSUS)
_nc2_census = dict(CENSUS)
_nc2_census["signal"] = 4
_nc2_census["pedestrian_crosswalk"] = 0
NC2_OK, _ = check_loop(STAGES, TOTALS, _nc2_census)
_nc3_stages = [dict(s) for s in STAGES]
_nc3_stages[5]["start_cell"] = (
    STAGES[5]["start_cell"][0] + 3, STAGES[5]["start_cell"][1])
NC3_OK, _ = check_loop(_nc3_stages, TOTALS, CENSUS)

say("-" * 64)
say("THE LOOP CHECKER (one checker over the whole chain)")
for i in range(len(STAGES) - 1):
    _ok_h, _how = _handoff(STAGES[i], STAGES[i + 1])
    say("  handoff %-16s -> %-16s %s (%s)"
        % (STAGES[i]["name"], STAGES[i + 1]["name"],
           "OK" if _ok_h else "BROKEN", _how))
say("  closure at the Yard A gate: %s"
    % (STAGES[-1].get("end_label")
       == STAGES[0].get("start_label")))
say("  LOOP CHECKER: %s%s"
    % ("PASS" if LOOP_OK else "FAIL",
       "" if LOOP_OK else " — " + "; ".join(LOOP_PROBLEMS)))
say("  negative controls (each must FAIL): crosswalk wait "
    "dropped -> %s; crosswalk counted as a red -> %s; stage "
    "start shifted -> %s"
    % ("FAIL" if not NC1_OK else "PASSED?!",
       "FAIL" if not NC2_OK else "PASSED?!",
       "FAIL" if not NC3_OK else "PASSED?!"))
say("  loop totals: distance %.1f m; time A %.0f s "
    "(%.1f min); time B %.0f s (%.1f min); B - A = %.0f s"
    % (TOTALS["dist_m"], TOTALS["time_A"],
       TOTALS["time_A"] / 60, TOTALS["time_B"],
       TOTALS["time_B"] / 60,
       TOTALS["time_B"] - TOTALS["time_A"]))
say("  loop peak articulation: %.1f deg" % LOOP_PEAK)
stamp("loop assembly + checker", _t)

# %% [md]
# ## Pictures, predictions graded, and the filed outputs

# %%
_t = time.perf_counter()
OUTDIR = os.getcwd()

# --- Yard A picture: the three chained stages on the yard map ---
from matplotlib.colors import ListedColormap
_cmap = ListedColormap(["#8fd07a", "#eadfc6", "#5a5a5a",
                        "#e8862e", "#8e44ad", "#57ab3f"])
fig, ax = plt.subplots(figsize=(16, 7.5))
ax.imshow(T._base_cls(), origin="lower", cmap=_cmap, vmin=0,
          vmax=5, interpolation="nearest",
          extent=(0, M.YARD_WIDTH, 0, M.YARD_HEIGHT),
          aspect="equal")
T._draw_fence(ax)
ax.plot([p[0] for p in entry_pts], [p[1] for p in entry_pts],
        color="#2471a3", lw=2.0, label="entry (tuned preset)")
ax.plot([p[0] for p in bk_pts], [p[1] for p in bk_pts],
        color="#7d3c98", lw=2.0, ls="--",
        label="back-up (reverse, into Bay 7)")
ax.plot([p[0] for p in exit_pts], [p[1] for p in exit_pts],
        color="#117a65", lw=2.0, label="exit (tuned loop)")
ax.plot(*M.GATE_PT, marker="s", color="#1e8449", markersize=9)
ax.plot(*M.START_PT, marker="s", color="white",
        markeredgecolor="black", markersize=9)
ax.plot(*M.STOP_PT, marker="o", color="#d4ac0d",
        markeredgecolor="black", markersize=10)
ax.plot(*M.B7_PT, marker="*", color="red", markersize=16)
for _txt, _xy in (("GATE", M.GATE_PT), ("START", M.START_PT),
                  ("STOP point", M.STOP_PT), ("Bay 7", M.B7_PT)):
    ax.annotate(_txt, _xy, fontsize=9, xytext=(4, 4),
                textcoords="offset points")
ax.set_title("Yard A — the chained stages of the loop")
ax.legend(loc="lower left", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUTDIR, "yard-a-loop.png"), dpi=110)
plt.close(fig)

# --- Yard B picture: the four presets on the yard grid -----------
import numpy as np
_grid = np.zeros((B.H, B.W), dtype=int)
for _y in range(B.H):
    for _x in range(B.W):
        if B.blocked[_y][_x]:
            _grid[_y, _x] = 1
        elif B.grade[_y][_x]:
            _grid[_y, _x] = 2
fig, ax = plt.subplots(figsize=(10.3, 7.85))
ax.imshow(_grid, origin="lower",
          cmap=ListedColormap(["#e8e2d0", "#8f959d",
                               "#d9c9a8"]),
          vmin=0, vmax=2, interpolation="nearest",
          extent=(0, B.W, 0, B.H), aspect="equal")
for _nm, _path, _col in (
        ("entry (his line)", B.entry_preset, "#d62728"),
        ("back-in (reverse)", B.backup_preset, "#9467bd"),
        ("pull-out", B.pullout_preset, "#2ca02c"),
        ("exit", B.exit_preset, "#1f77b4")):
    ax.plot([p[0] for p in _path], [p[1] for p in _path],
            color=_col, lw=2.0, label=_nm)
for _txt, _xy in (("GATE IN", B.GATE_IN),
                  ("STOP point", B.STOP),
                  ("the empty bay", B.DOCK),
                  ("PAD GATE OUT", B.EXIT)):
    ax.plot(*_xy, "ko", markersize=5)
    ax.annotate(_txt, _xy, fontsize=8, xytext=(4, 4),
                textcoords="offset points")
ax.set_title("Yard B — the chained stages of the loop")
ax.legend(loc="lower left", fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUTDIR, "yard-b-loop.png"), dpi=100)
plt.close(fig)

# --- the loop schematic -------------------------------------------
fig, ax = plt.subplots(figsize=(15, 2.6))
ax.set_xlim(0, 15)
ax.set_ylim(0, 2.6)
ax.axis("off")
_boxes = [
    "Yard A\nentry", "Yard A\nback-up", "dwell", "Yard A\nexit",
    "ROAD OUT\n3 signals · roundabout\nped crosswalk · gate",
    "Yard B\nentry", "Yard B\nback-in", "dwell",
    "Yard B\npull-out", "Yard B\nexit",
    "ROAD BACK\nstop sign · pad gate\nped crosswalk · 3 signals",
    "closed at\nYard A gate",
]
for _i, _txt in enumerate(_boxes):
    _x = 0.15 + _i * 1.23
    ax.add_patch(plt.Rectangle((_x, 0.7), 1.08, 1.2,
                               facecolor="#eadfc6",
                               edgecolor="#333333"))
    ax.text(_x + 0.54, 1.3, _txt, ha="center", va="center",
            fontsize=6.2)
    if _i < len(_boxes) - 1:
        ax.annotate("", xy=(_x + 1.21, 1.3),
                    xytext=(_x + 1.09, 1.3),
                    arrowprops=dict(arrowstyle="->", lw=1.0))
ax.set_title("The chained loop — one run, one checker; "
             "loop time A %.1f min / B %.1f min"
             % (TOTALS["time_A"] / 60, TOTALS["time_B"] / 60),
             fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(OUTDIR, "loop-schematic.png"), dpi=110)
plt.close(fig)
stamp("pictures", _t)
_t = time.perf_counter()

# --- predictions, graded ------------------------------------------
def _close(a, b, tol):
    return abs(a - b) <= tol


PRED = {}
PRED["P1"] = (
    je["steps"] == 91 and je["cost"] == 897
    and _close(je["peak"], 29.2, 0.06) and je["pass"]
    and len(bk_pts) - 1 == 44 and _close(bk_len, 44.18, 0.01)
    and bk_cost == 442 and len(bk_cells) - 1 == 44
    and bk_grid_cost == 456 and bk_ok and bk_cworst <= 1.0
    and jx["steps"] == 149 and _close(jx["length"], 145.23, 0.01)
    and jx["cost"] == 1452 and _close(jx["combo"][2], 48.2, 0.06)
    and exit_clean and fx["reached"])
PRED["P2"] = bool(YB_REPRO)
PRED["P3"] = (
    _close(ROAD_KM, 4.60, 0.005) and round(MOVING_S) == 331
    and round(ROAD["out_A"]) == 351
    and round(ROAD["out_B"]) == 446
    and round(ROAD["back_A"]) == 346
    and round(ROAD["back_B"]) == 441
    and round(ROAD["out_A"] + ROAD["back_A"]) == 697
    and round(ROAD["out_B"] + ROAD["back_B"]) == 887)
PRED["P4"] = (
    CENSUS == EXPECTED_CENSUS
    and ROAD["out_B_waits"]["reds"] == 2 * RED_LIGHT_S
    and ROAD["out_B_waits"]["pedestrian_crosswalk"] == PED_WAIT_S
    and ROAD["out_A_waits"]["pedestrian_crosswalk"] == 0)
PRED["P5"] = bool(LOOP_OK)
PRED["P6"] = (not NC1_OK) and (not NC2_OK) and (not NC3_OK)
PRED["P7"] = _close(LOOP_PEAK, 48.2, 0.06) and LOOP_PEAK <= 50.0
PRED["P8"] = (
    _close(entry_heads[-1], 90.0, 0.6)
    and _close(face_head, 84.8, 0.1)
    and _close(stop_agree, 5.2, 0.6) and stop_agree <= 10.0)
PRED["P9"] = _close(TOTALS["time_B"] - TOTALS["time_A"],
                    190.0, 0.6)
PRED["P10"] = all(p <= 50.0 for p in (
    YB["sweep_entry"][0], YB["sweep_out"][0],
    YB["sweep_backin"][0]))

say("-" * 64)
say("PREDICTIONS GRADED (written before the run; misses stand)")
for _k in sorted(PRED):
    say("  %s: %s" % (_k, "HELD" if PRED[_k] else "MISSED"))
stamp("grading", _t)

# --- summary + outputs zip -----------------------------------------
TIMING["total wall"] = round(time.perf_counter() - T0, 3)
SUMMARY = {
    "build": "the chained loop (the weld, second half)",
    "machine": platform.platform(),
    "python": sys.version.split()[0],
    "cpus": os.cpu_count(),
    "yard_a": {
        "entry": {"steps": je["steps"], "length_m": je["length"],
                  "cost": je["cost"], "peak_deg": je["peak"],
                  "no_issues": bool(je["pass"]),
                  "fence_clearance_m": je["clearance"]},
        "backup": {"steps": len(bk_pts) - 1,
                   "length_m": bk_len, "cost": bk_cost,
                   "grid_steps": len(bk_cells) - 1,
                   "grid_cost": bk_grid_cost,
                   "route_checker": bool(bk_ok),
                   "lineup_combo_peak_deg": bk_cworst},
        "stop_condition": {
            "entry_final_heading_deg": entry_heads[-1],
            "backup_facing_deg": face_head,
            "agreement_deg": stop_agree},
        "exit": {"steps": jx["steps"], "length_m": jx["length"],
                 "cost": jx["cost"],
                 "combo_peak_deg": jx["combo"][2],
                 "clean_bar": bool(exit_clean),
                 "follower_reached": bool(fx["reached"]),
                 "follower_biggest_err_m": fx["biggest"],
                 "follower_final_err_m": fx["final"]},
    },
    "road_leg": {
        "distance_km": ROAD_KM, "moving_s": MOVING_S,
        "census_per_direction": CENSUS,
        "scenarios_s": {"out_A": ROAD["out_A"],
                        "out_B": ROAD["out_B"],
                        "back_A": ROAD["back_A"],
                        "back_B": ROAD["back_B"]},
        "change_record": "CR1: the mid-route crossing point is "
                         "a pedestrian crosswalk with a light, "
                         "not a traffic light; never counted "
                         "as a red; stated 20 s wait only when "
                         "activated",
    },
    "yard_b": {
        "entry": {"steps": YB["entry_steps"],
                  "cost": YB["entry_cost"],
                  "length_m": YB["entry_m"]},
        "astar_reference": {"steps": YB["astar_steps"],
                            "cost": YB["astar_cost"]},
        "backin": {"steps": YB["backup_steps"],
                   "cost": YB["backup_cost"],
                   "length_m": YB["backup_m"]},
        "pullout": {"steps": YB["pullout_steps"],
                    "cost": YB["pullout_cost"],
                    "length_m": YB["pullout_m"]},
        "exit": {"steps": YB["exit_steps"],
                 "cost": YB["exit_cost"],
                 "length_m": YB["exit_m"]},
        "sweeps_peak_deg": {
            "entry": YB["sweep_entry"][0],
            "pullout_exit": YB["sweep_out"][0],
            "backin": YB["sweep_backin"][0]},
        "reproduction_gate": bool(YB_REPRO),
    },
    "loop": {
        "checker_pass": bool(LOOP_OK),
        "problems": LOOP_PROBLEMS,
        "negative_controls_fail_as_designed": {
            "crosswalk_wait_dropped": not NC1_OK,
            "crosswalk_counted_as_red": not NC2_OK,
            "stage_start_shifted": not NC3_OK},
        "distance_m": TOTALS["dist_m"],
        "time_A_s": TOTALS["time_A"],
        "time_B_s": TOTALS["time_B"],
        "peak_articulation_deg": LOOP_PEAK,
        "stages": [s["name"] for s in STAGES],
    },
    "predictions": {k: bool(v) for k, v in PRED.items()},
    "timing_s": TIMING,
}
with open(os.path.join(OUTDIR, "chained_loop_summary.json"),
          "w") as _fh:
    json.dump(SUMMARY, _fh, indent=2)
with zipfile.ZipFile(os.path.join(
        OUTDIR, "chained_loop_outputs.zip"), "w",
        zipfile.ZIP_DEFLATED) as _zf:
    for _fn in ("chained_loop_summary.json", "yard-a-loop.png",
                "yard-b-loop.png", "loop-schematic.png"):
        _zf.write(os.path.join(OUTDIR, _fn), _fn)
say("-" * 64)
say("TIMING (this machine, named above): %s" % TIMING)
say("FILES: chained_loop_summary.json, yard-a-loop.png, "
    "yard-b-loop.png, loop-schematic.png, "
    "chained_loop_outputs.zip")
say("LOOP RESULT: checker %s; predictions held %d of %d"
    % ("PASS" if LOOP_OK else "FAIL",
       sum(1 for v in PRED.values() if v), len(PRED)))
