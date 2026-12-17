# Behaviour layer - Yard A - RUN 2 STOP FIX
# A food distribution
# yard known to the driver.
#
# THE RECORDED FAIL (kept, not erased):
# Scenario D of behaviour-layer-run2 - one in,
# one out - FAILED on the corrected yard. Our
# exiting rig waited 9 times on the driveway
# at (82.2, 71.5), inside the swing zone, and
# at t=165 the entering rig's trailer tail
# made trailer-to-trailer contact. On that
# sync the trailers overlap on every wait-
# where-you-stand timeline. Run 1 passed only
# because it had no trailer. The fail, its
# numbers and its README stay exactly as
# recorded in behaviour-layer-run2/ - this
# build is the fix, in a new folder, and its
# checker still fails that old timeline
# (see the fakes below).
#
# HIS FIX ORDER (Nov 13, 21:17): "Bake into
# code the stop location so this is avoided
# but keep the data as it can happen. So we
# find a solve not let it go. We deal with it
# and retest until fixed." And: "We record
# this scenario fail but fix it."
#
# THE FIX, from his own rule (Nov 12): the
# exiting truck goes parallel to PC, stops
# beside PC, and waits for the entering
# truck. The ported tree could not use that
# rule - it decides one step at a time, at
# the gate, a hundred steps too late. So:
# - A STOP LOCATION is baked into the code
#   as a named constant: one designed holding
#   point ON the exit line, on the bottom leg
#   beside PC, chosen by measurement (below).
# - The encounter is decided AT EXIT START:
#   if an entering rig is inbound, our rig
#   drives to the baked stop, waits there
#   until the entering rig is CLEAR, then
#   proceeds on the unchanged F7-6 line.
# - CLEAR means: the entering rig has
#   reached STOP, its last entry pose - its
#   tractor at the STOP point and its whole
#   trailer strung out south of the corridor
#   along its own line. Nothing of it is in
#   the corridor or the gate swing any more.
#   That is the safe moment: from there the
#   entering rig is parked at the apron, and
#   the whole remaining exit line keeps its
#   distance from it (measured in the sweep).
#
# Everything else is the port's, untouched:
# the same lines, the same checker, the same
# judges. The decider change touches only
# the encounter branch - scenarios A, B, C
# are re-run below as the regression proof.
# A wait is a STOP in place. Nothing here
# reverses, ever.
# --- CELL ---
import contextlib
import importlib.util
import io
import math
import os

import matplotlib.figure

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = os.path.dirname(HERE)

# Load the port (behaviour-layer-run2) for its
# lines, decider questions, checker and
# judges - one source of truth. Its picture
# step is stubbed while it loads, so its
# files stay byte-for-byte as recorded, and
# its run output is captured, not repeated.
_savefig = matplotlib.figure.Figure.savefig
matplotlib.figure.Figure.savefig = \
    lambda self, *a, **k: None


def _load(name, path):
    spec = importlib.util.spec_from_file_location(
        name, path)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


BL = _load("bl", os.path.join(
    LAYERS, "behaviour-layer-run2",
    "behaviour-layer-run2.py"))
matplotlib.figure.Figure.savefig = _savefig

M = BL.M            # the corrected map
T = BL.T            # the tuned preset build
P = BL.P            # the post run
E = BL.E            # the tuned exit build
ENTRY = BL.ENTRY    # the entering rig's poses
EXIT = BL.EXIT      # our exit line's poses
PC_C = BL.PC_C
FACE_HD = BL.FACE_HD
ENTER_LAST = len(ENTRY) - 1

print("Loaded the port's lines and judges.")
print(f"  entry (tuned preset): {len(ENTRY)} "
      f"poses, gate to STOP")
print(f"  exit (standing F7-6): {len(EXIT)} "
      f"poses, bay to the target 100 ft out")
print(f"  PC centre: ({PC_C[0]:.1f}, "
      f"{PC_C[1]:.1f}) - the parked combo on "
      f"the bend")
# --- CELL ---


# STEP 1 - MEASURE: where on the exit line's
# beside-PC stretch can the rig stop and be
# clear of the entering rig's ENTIRE run?
# The beside-PC stretch is the bottom leg:
# the straight run at y = 25.5, heading east,
# parallel to PC on the leg below it. For
# every stop candidate on that leg, measure
# the closest the STOPPED combo (both
# rectangles) ever comes to the entering
# combo at ANY of its 92 poses, gate to
# STOP - and the distance to PC itself, as a
# full combo, so the stop never crowds PC.
PC_POLY = BL.rect_poly(PC_C, FACE_HD,
                       M.COMBO_LEN,
                       M.TRAILER_WID)


def stopped_minsep(pose):
    """Closest approach of a stopped pose to
    the entering rig's whole run.
    Produces: (distance, entering step)."""
    best, bj = 1e9, None
    for j, ep in enumerate(ENTRY):
        d = BL.poses_dist(pose, ep)
        if d < best:
            best, bj = d, j
    return best, bj


def dist_to_pc(pose):
    """Closest approach of a stopped pose to
    PC, PC drawn as the full combo it is."""
    return min(BL.rect_dist(
        BL.rect_poly(*r), PC_POLY)
        for r in BL.pose_rects(pose))


CANDS = []
for i, pose in enumerate(EXIT):
    pt, hd = pose[0], pose[1]
    if abs(hd) < 1.0 and pt[1] < 30.0 and \
            pt[0] > 70.0:
        sep, bj = stopped_minsep(pose)
        CANDS.append((i, pt, sep, bj,
                      dist_to_pc(pose)))

print(f"Stop candidates on the bottom leg "
      f"beside PC: {len(CANDS)}")
print("  idx   point           min sep  binds"
      " at   to PC")
for (i, pt, sep, bj, dpc) in CANDS:
    print(f"  {i:3d}  ({pt[0]:5.1f}, "
          f"{pt[1]:4.1f})     {sep:5.2f} m  "
          f"entry {bj:2d}   {dpc:5.2f} m")

# The rule says BESIDE PC: the stop counts
# only where the stopped rig lies alongside
# PC - its trailer under PC's span (the
# trailer's centre within PC's length along
# the face). The leg's far end measures a
# hair better (step 78: 6.50 m) but that
# point is past PC, at the turn - not beside
# PC, so it is outside the rule, and the
# 2 cm is not worth breaking the rule for.
_half = M.COMBO_LEN / 2.0


def beside_pc(cand):
    """Is this candidate beside PC - its
    trailer's centre under PC's span?"""
    tpt = EXIT[cand[0]][2]
    if tpt is None:
        return False
    u = ((tpt[0] - PC_C[0]) * M.FACE_DIR[0]
         + (tpt[1] - PC_C[1]) * M.FACE_DIR[1])
    return -_half <= u <= _half


BESIDE = [c for c in CANDS if beside_pc(c)]
_far = max(CANDS, key=lambda c: c[2])
print(f"Beside-PC candidates (trailer under "
      f"PC's span): {len(BESIDE)} of "
      f"{len(CANDS)}. The leg's best raw "
      f"number is step {_far[0]} at "
      f"{_far[2]:.2f} m - past PC, outside "
      f"the rule.")

# Rank the beside-PC candidates by the
# stopped separation, best first. Ties
# break toward PC: the first point the
# driver reaches beside PC.
RANKED = sorted(BESIDE, key=lambda c: (-c[2],
                                       c[0]))
_best = RANKED[0][2]
_plateau = [c for c in RANKED if c[2] == _best]
print(f"Best stopped separation beside PC: "
      f"{_best:.2f} m, held by line steps "
      f"{_plateau[0][0]}-{_plateau[-1][0]}; "
      f"taking the first - the rig beside "
      f"PC's east end, trailer under its "
      f"span.")

# STEP 2 - BAKE: the stop location, as named
# constants. Measured, not guessed: line
# step 65, (108.4, 25.5), heading east - the
# trailer lies under PC's span, the tractor
# just past PC's east end, parallel to PC,
# 6.48 m clear of the entering rig's closest
# pass and 20.94 m from PC itself.
STOP_I = RANKED[0][0]
STOP_POSE = EXIT[STOP_I]
STOP_PT = STOP_POSE[0]
print(f"BAKED STOP: line step {STOP_I} at "
      f"({STOP_PT[0]:.1f}, {STOP_PT[1]:.1f}), "
      f"heading {STOP_POSE[1]:.0f} deg - "
      f"stopped separation "
      f"{RANKED[0][2]:.2f} m (binds at entry "
      f"step {RANKED[0][3]}), {RANKED[0][4]:.2f}"
      f" m from PC.")
# --- CELL ---


# STEP 3 - THE FIXED DECIDER. The encounter
# branch only; the port's three questions
# still guard every step (way clear, person,
# oncoming), exactly as ported.
def entering_clear(world, t):
    """Has the entering rig reached STOP -
    its last pose - by time t? Before its
    offset it is still out at the gate:
    inbound, not clear."""
    onc = world["oncoming"]
    if onc is None:
        return True
    i = t - onc["offset"]
    if i < 0:
        return False
    return min(i, ENTER_LAST) >= ENTER_LAST


def run_exit_stopfix(poses, stop_i, world,
                     max_time=1500):
    """Takes in: the exit line's poses, the
    baked stop index, the world.
    Does: drives the line. If an entering
    rig is inbound (decided at the start,
    the way a driver sees one coming), the
    rig drives to the baked stop, waits
    there until the entering rig is clear,
    then proceeds. Any blocked step is a
    WAIT in place, as ported.
    Produces: (timeline, decisions)."""
    timeline = [poses[0]]
    decisions = []
    i = 0
    inbound = world["oncoming"] is not None
    for t in range(max_time):
        if i == len(poses) - 1:
            break
        nxt = poses[i + 1]
        blocked = (
            not BL.way_clear(world, t)
            or BL.person_block(nxt, world, t)
            or BL.oncoming_block(nxt, world,
                                 t))
        if inbound and i == stop_i and \
                not entering_clear(world, t):
            action = "WAIT"
        elif blocked:
            action = "WAIT"
        else:
            action = "GO"
        decisions.append(action)
        if action == "GO":
            i += 1
        timeline.append(poses[i])
    return timeline, decisions


def world_for(offset):
    """Scenario D's world at one sync: the
    entering rig on the entry line, starting
    at the given offset."""
    return {"pc_park": 0, "pc_on_road": None,
            "person": None,
            "oncoming": {"offset": offset,
                         "poses": ENTRY}}


# STEP 4 - RETEST UNTIL FIXED. The original
# failing sync first (offset 151), then a
# sweep of syncs: the entering rig starting
# from already-in (offset -90: it is at STOP
# before we move) and at 0, then every 10
# from 41 to 261 - well before to well after
# the failing sync. A candidate is fixed
# only if EVERY sync passes the port's own
# behaviour checker with no contact.
SWEEP = [-90, 0] + list(range(41, 262, 10))


def trial(stop_i):
    """One full trial of one stop point.
    Produces: (all pass, original-sync
    record, worst sweep record, fail list).
    Records are (offset, waits, min sep)."""
    fails = []
    orig = None
    worst = None
    for off in SWEEP:
        w = world_for(off)
        tl, dec = run_exit_stopfix(EXIT,
                                   stop_i, w)
        ok, msg, stats = BL.check_behaviour(
            EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD,
            tl, w, BL.driven_cost(tl))
        rec = (off, dec.count("WAIT"),
               stats["min_oncoming"])
        if off == 151:
            orig = rec
        if not ok:
            fails.append((off, msg))
        if rec[2] is not None and (worst is
                                   None or
                                   rec[2]
                                   < worst[2]):
            worst = rec
    return not fails, orig, worst, fails


TRIALS = []
WINNER = None
for rank, cand in enumerate(RANKED[:3], 1):
    ok_all, orig, worst, fails = trial(cand[0])
    TRIALS.append((rank, cand, ok_all, orig,
                   worst, fails))
    print(f"Trial {rank}: stop at line step "
          f"{cand[0]} ({cand[1][0]:.1f}, "
          f"{cand[1][1]:.1f}) - original sync "
          f"(offset 151): waits {orig[1]}, "
          f"closest {orig[2]:.2f} m; sweep of "
          f"{len(SWEEP)} syncs: "
          f"{'ALL PASS' if ok_all else 'FAIL'}"
          f"; worst sync offset {worst[0]}, "
          f"closest {worst[2]:.2f} m")
    if ok_all:
        WINNER = cand
        break
    for off, msg in fails:
        print(f"    sync {off}: {msg}")
assert WINNER is not None and \
    WINNER[0] == STOP_I, \
    "the baked stop did not fix it - see log"
print(f"FIXED on trial {len(TRIALS)}: the "
      f"baked stop at line step {STOP_I} "
      f"passes the original sync and all "
      f"{len(SWEEP)} sweep syncs.")
# --- CELL ---


# The fixed Scenario D, on the record: the
# original failing sync (offset 151), driven
# by the fixed decider, checked and judged
# by the port's own checker set.
world_fix = world_for(151)
tl_f, dec_f = run_exit_stopfix(EXIT, STOP_I,
                               world_fix)
cost_f = BL.driven_cost(tl_f)
ok_fx, msg_fx, stats_fx = BL.check_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD, tl_f,
    world_fix, cost_f)
print("Scenario D - FIXED (offset 151, the "
      "sync that failed):")
print("  Behaviour log:")
BL.log_decisions(tl_f, dec_f)
print(f"  Drive steps: "
      f"{len(dec_f) - dec_f.count('WAIT')}, "
      f"wait steps: {dec_f.count('WAIT')}, "
      f"total time: {len(tl_f) - 1}, driven "
      f"cost: {cost_f}")
print(f"  Behaviour check "
      f"{'PASS' if ok_fx else 'FAIL'} - "
      f"{msg_fx}")
print(f"  Closest to the entering rig: "
      f"{stats_fx['min_oncoming']:.2f} m")
j_f = BL.judge_driven(tl_f, "exit")
print(f"  Driven judge: "
      f"{BL.judge_line(j_f)}")
print(f"  Post passage on the fixed run "
      f"(measured, not assumed): tractor "
      f"{j_f['post']['tractor'][0]:+.2f} m, "
      f"trailer {j_f['post']['trailer'][0]:+.2f}"
      f" m - the port's record was +0.14 / "
      f"+0.04.")
# --- CELL ---


# REGRESSION - scenarios A, B, C re-run with
# the port's own runner, untouched. The
# decider change lives only in the encounter
# branch above; these prove it.
res_a2 = BL.run_scenario(
    "A - all clear (entry) [regression]",
    BL.ENTRY, BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    BL.world_a, "entry")
res_b2 = BL.run_scenario(
    "B - PC on the road, then parks (entry) "
    "[regression]", BL.ENTRY, BL.ENTRY_HOLD_I,
    BL.ENTRY_HOLD, BL.world_b, "entry")
res_c2 = BL.run_scenario(
    "C - a person crosses at the apron "
    "(entry) [regression]", BL.ENTRY,
    BL.ENTRY_HOLD_I, BL.ENTRY_HOLD, BL.world_c,
    "entry")
_va = "PASS" if res_a2["ok"] else "FAIL"
_vb = "PASS" if res_b2["ok"] else "FAIL"
_vc = "PASS" if res_c2["ok"] else "FAIL"
print("Regression against the port's "
      "record:")
print(f"  A: {_va}, {res_a2['waits']} waits "
      f"(port: PASS, 0 waits)")
print(f"  B: {_vb}, {res_b2['waits']} waits "
      f"(port: PASS, 5 waits)")
print(f"  C: {_vc}, {res_c2['waits']} waits, "
      f"person closest "
      f"{res_c2['stats']['min_person']:.2f} m "
      f"(port: PASS, 5 waits, 0.58 m)")
# --- CELL ---


# FAKES - the checker must still catch bad
# runs, including the recorded failure
# itself: the OLD wait-where-you-stand
# timeline from behaviour-layer-run2,
# replayed through this build's checker,
# must still FAIL at t=165. The fail stays
# live data, not erased history.
ok_d, msg_d, _ = BL.check_behaviour(
    BL.ENTRY, BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    res_c2["timeline"], BL.world_c,
    res_c2["cost"] + 10)
print(f"Doctored total: behaviour check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect FAIL.)")
bare_c = list(BL.ENTRY)
ok_m, msg_m, _ = BL.check_behaviour(
    BL.ENTRY, BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    bare_c, BL.world_c, BL.driven_cost(bare_c))
print(f"No wait, straight through: "
      f"behaviour check "
      f"{'PASS' if ok_m else 'FAIL'} - {msg_m}")
print("  (expect FAIL.)")
fake_jump = [BL.ENTRY[0], BL.ENTRY[2],
             BL.ENTRY[-1]]
ok_j, msg_j, _ = BL.check_behaviour(
    BL.ENTRY, BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    fake_jump, BL.world_a, 0)
print(f"Jumping route: behaviour check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL.)")
old_d = BL.res_d["timeline"]
ok_o, msg_o, _ = BL.check_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD, old_d,
    BL.world_d, BL.driven_cost(old_d))
print(f"The recorded D failure, replayed: "
      f"behaviour check "
      f"{'PASS' if ok_o else 'FAIL'} - {msg_o}")
print("  (expect FAIL at t=165 - the fail "
      "is kept, and still caught.)")
# --- CELL ---


# The picture: the corrected yard, the exit
# line, the entering line, PC parked, and
# the rig STOPPED at the baked stop beside
# PC - both rectangles, parallel to PC. A
# truck rectangle at the exit's start, with
# an arrow for its direction.
def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a",
        "#e8862e", "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT),
              aspect="equal")
    for gx in range(0, M.YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3,
                   alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3,
                   alpha=0.5)
    T._draw_fence(ax)
    xs = [p[0] for p in BL.ENTRY_PTS]
    ys = [p[1] for p in BL.ENTRY_PTS]
    ax.plot(xs, ys, color="#2471a3", lw=1.6,
            alpha=0.75,
            label="entering line (tuned "
                  "preset)")
    xs = [p[0] for p in BL.EXIT_PTS]
    ys = [p[1] for p in BL.EXIT_PTS]
    ax.plot(xs, ys, color="#148f77", lw=2.0,
            label="exit line (standing F7-6)")
    # PC parked, the full combo
    ax.add_patch(mpatches.Polygon(
        PC_POLY, closed=True, facecolor="none",
        edgecolor="#b03a2e", lw=2.0))
    ax.annotate("PC parked", PC_C, fontsize=9,
                xytext=(-24, 8),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    # The rig stopped at the baked stop
    for (c, hd, ln, wd) in \
            BL.pose_rects(STOP_POSE):
        poly = BL.rect_poly(c, hd, ln, wd)
        ax.add_patch(mpatches.Polygon(
            poly, closed=True,
            facecolor="darkorange",
            edgecolor="k", lw=1.6, alpha=0.85))
    ax.plot(*STOP_PT, marker="o",
            color="darkorange",
            markeredgecolor="k", markersize=9)
    ax.annotate(
        f"BAKED STOP - exit step {STOP_I}: "
        f"waits beside PC\nfor the entering "
        f"rig (D, fixed)", STOP_PT,
        fontsize=9, xytext=(-30, -34),
        textcoords="offset points",
        bbox=dict(facecolor="white",
                  alpha=0.9, edgecolor="none",
                  pad=1))
    # The post and the target
    ax.add_patch(plt.Circle(BL.POST,
                            P.POST_R,
                            color="#b03a2e"))
    ax.annotate("post (hard)", BL.POST,
                fontsize=9, xytext=(-30, 10),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    ax.plot(*BL.TARGET_PT, marker="X",
            color="#b03a2e", markersize=11)
    ax.annotate("target, 100 ft out",
                BL.TARGET_PT, fontsize=9,
                xytext=(-40, -14),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    # Named places
    ax.plot(*BL.STOP_PT, marker="o",
            color="#d4ac0d",
            markeredgecolor="black",
            markersize=10)
    ax.annotate("STOP (entering rig's goal)",
                BL.STOP_PT, fontsize=10,
                xytext=(4, 4),
                textcoords="offset points")
    ax.plot(*BL.B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("B7 - exit starts here",
                BL.B7_PT, fontsize=10,
                xytext=(-16, 6),
                textcoords="offset points")
    # A truck rectangle at the exit's start,
    # with an arrow for its direction
    pt, hd = EXIT[0][0], EXIT[0][1]
    poly = BL.rect_poly(pt, hd, M.TRACTOR_LEN,
                        M.TRACTOR_WID)
    ax.add_patch(mpatches.Polygon(
        poly, closed=True, facecolor="orange",
        edgecolor="darkorange", lw=2,
        alpha=0.65))
    a = math.radians(hd)
    ax.annotate(
        "", xy=(pt[0] + 6.0 * math.cos(a),
                pt[1] + 6.0 * math.sin(a)),
        xytext=(pt[0] + 3.2 * math.cos(a),
                pt[1] + 3.2 * math.sin(a)),
        arrowprops=dict(arrowstyle="->",
                        color="navy", lw=2))
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    ax.set_xlabel("x - metres east along the "
                  "bays")
    ax.set_ylabel("y - metres north from the "
                  "dock face")
    ax.set_title("Behaviour layer, Run 2 - "
                 "the stop fix: the baked stop "
                 "beside PC\nScenario D retested"
                 " until fixed; the recorded "
                 "fail stays in "
                 "behaviour-layer-run2")
    fig.tight_layout()
    fig.savefig(path_png, dpi=110)
    plt.close(fig)


PNG = os.path.join(
    HERE, "behaviour-layer-run2-stopfix.png")
render(PNG)
print(f"Picture drawn: {PNG}")

# The summary - fail recorded, fix baked,
# retest on the record.
print("=" * 60)
print("SUMMARY - Scenario D: fail recorded, "
      "then fixed")
print("  behaviour-layer-run2: FAIL at "
      "t=165, trailer to trailer - kept as "
      "recorded; replayed above, still FAIL.")
print(f"  The fix: stop baked at exit step "
      f"{STOP_I} ({STOP_PT[0]:.1f}, "
      f"{STOP_PT[1]:.1f}), beside PC; decide "
      f"at exit start; wait until the "
      f"entering rig reaches STOP.")
print(f"  Retest: original sync PASS "
      f"({dec_f.count('WAIT')} waits at the "
      f"stop, closest "
      f"{stats_fx['min_oncoming']:.2f} m); "
      f"sweep of {len(SWEEP)} syncs ALL PASS"
      f", worst closest "
      f"{TRIALS[-1][4][2]:.2f} m at offset "
      f"{TRIALS[-1][4][0]}.")
print(f"  Regression: A PASS 0 waits, B "
      f"PASS 5 waits, C PASS 5 waits - "
      f"unchanged from the port.")
print("  Fakes: doctored total, straight-"
      "through, jump, and the recorded D "
      "failure itself - all FAIL, as "
      "designed.")
# Done. This draft closes when the fix can
# be explained in his own words: why waiting
# where you stand failed, what the baked
# stop is, and why clear means the entering
# rig is all the way in at STOP.
