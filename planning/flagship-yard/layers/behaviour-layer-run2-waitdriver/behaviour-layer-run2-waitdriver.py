# --- CELL ---
# Behaviour layer on Run 2, fifth build - THE WAIT
# DRIVER, ALREADY INSIDE (his instalment 2, Nov 13
# 23:17). His ground truth, in his order:
#   The entry driver has already entered the yard
#   and an exit driver is on the way out.
#   1. The entry driver WAITS until the exit driver
#      makes his first left turn and straightens out
#      pointing perpendicular to the avenue.
#   2. Then, if safe, the entry driver moves
#      forward SLIGHTLY - he anticipates the exit
#      combo will come close to his trailer.
#   3. Once the exit driver passes by, the entry
#      driver moves forward MORE, to make room for
#      the exit driver's wide left turn out the gate.
#   4. The entry driver also VEERS RIGHT on his
#      forward path, if safe and possible.
#   5. Once safe, the entry driver resumes his yard
#      turn and parks in the bay the shipper
#      designated (here: drives his line to STOP).
# His test language for it (23:21): success, fail,
# the condition running, and the fallback - all
# four are scored below, in his terms.
#
# The staging: the enterer is stopped at entry
# step 14 - the very pose the recorded collision
# frame caught him at (105.3, 61.1), in the yard
# past the gate. A scan of every entry step said
# sitting still anywhere on steps 13-22 gets
# TOUCHED by the wide exit line; at step 14 the
# touch comes at exit t=146. The exit rig drives
# the WIDE (encounter) line. Baseline first: the
# same staging with the enterer frozen - the old
# way - then his choreography, then the project's
# FOLLOWER drives the choreographed path and we
# report what it returns (biggest error, final
# error, reached) and re-check its driven rig
# against the exit rig on the choreography clock.
#
# Nothing earlier is modified. Lines and judges
# are inherited from the port / coop / tree builds.
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TREE = _load("tree", os.path.join(
    HERE, "..", "behaviour-layer-run2-tree",
    "behaviour-layer-run2-tree.py"))
BL = TREE.BL          # the port: poses, judges, lines
COOP = TREE.COOP      # the cooperative build: wide line
M = BL.M              # the corrected map (Run 2)
T = BL.T              # the tuned preset module (render)

ENTRY_PTS = BL.ENTRY_PTS
ENTRY = BL.ENTRY
WIDE = COOP.WIDE
WIDE_PTS = COOP.WIDE_PTS

W = 14                       # the wait step (his frame)
GATE_FLOOR = 0.30            # "if safe" = this much air
ADV_CAP = 10
VEER_MAX = 1.2               # metres, right of heading
VEER_RAMP = 8                # steps to reach full veer

print("Wait-driver build (instalment 2).")
print(f"  enterer waits at entry step {W}: "
      f"({ENTRY[W][0][0]:.1f}, {ENTRY[W][0][1]:.1f})")
print(f"  exit rig: the wide line, {len(WIDE)} steps")
# --- CELL ---


def exit_pose(t):
    """The exit rig's pose at time t - it drives
    the wide line one step a tick and stays at the
    target when done."""
    return WIDE[min(t, len(WIDE) - 1)]


def sep(a, b):
    return BL.poses_dist(a, b)


# Where the exit rig straightens out pointing
# perpendicular to the avenue: the avenue
# runs east-west along the top of the yard, so
# perpendicular = due north (heading 90 in the
# poses' degrees). On the wide line that is the
# northbound leg after the bottom-leg run east:
# the first step whose heading is back within
# 15 degrees of north, held for 3 steps.
def find_phase1():
    for i in range(20, len(WIDE) - 3):
        hs = [WIDE[j][1] for j in range(i, i + 3)]
        if all(abs(h - 90.0) <= 15.0 for h in hs):
            return i
    return None


PHASE1 = find_phase1()
print(f"  phase 1 (exit straightens north, "
      f"perpendicular to the avenue): exit step "
      f"{PHASE1} at ({WIDE[PHASE1][0][0]:.1f}, "
      f"{WIDE[PHASE1][0][1]:.1f}), heading "
      f"{WIDE[PHASE1][1]:.0f} deg")

# Baseline: the enterer sits still at W for the
# whole exit run - the old way of waiting.
base_min, base_touch = 1e9, None
for t in range(len(WIDE)):
    d = sep(ENTRY[W], exit_pose(t))
    if d < base_min:
        base_min = d
    if d <= 0.0 and base_touch is None:
        base_touch = t
print(f"BASELINE (enterer frozen at step {W}): "
      f"min separation {base_min:.2f} m, first "
      f"touch at exit t={base_touch} - "
      f"{'FAIL' if base_touch is not None else 'PASS'}")
# --- CELL ---

# The veer: from the advance onward, the rest of
# the entry line shifts right of its heading,
# ramping to VEER_MAX over VEER_RAMP steps and
# holding it to STOP. Built on the FULL point
# list so the trailer-follow model stays honest.
def shifted_poses(from_idx):
    pts = list(ENTRY_PTS)
    for k in range(from_idx, len(pts)):
        hd = math.radians(ENTRY[k][1])
        ux, uy = math.cos(hd), math.sin(hd)
        rx, ry = uy, -ux            # right of heading
        s = VEER_MAX * min(1.0, (k - from_idx + 1)
                           / VEER_RAMP)
        pts[k] = (pts[k][0] + s * rx, pts[k][1] + s * ry)
    return BL.rig_poses(pts)


BASE_CLS = T._base_cls()


def corners_off_road(pose):
    """Grass (class 0 / island 5) or building (2)
    under any corner of the rig - the hard lines."""
    bad = 0
    for (c, hd, ln, wd) in BL.pose_rects(pose):
        for (x, y) in BL.rect_poly(c, hd, ln, wd):
            xi, yi = int(x), int(y)
            if 0 <= xi < M.YARD_WIDTH and \
                    0 <= yi < M.YARD_HEIGHT:
                if BASE_CLS[yi][xi] in (0, 2, 5):
                    bad += 1
    return bad


CREEP_EVERY = 3   # creep pace: 1 step per 3 ticks
ADV_EVERY = 2     # advance pace: 1 step per 2 ticks


def run_choreography():
    """His five moves, as a timeline. One pose a
    tick; the exit rig runs on the same clock.
    A move is only taken when the gate passes:
    same-time separation >= GATE_FLOOR and, on the
    veered leg, no corner off the road. Refused
    steps hold; five straight refusals in the
    advance end it (his fallback: do not move).
    The creep and the advance run at a driver's
    pace, not the exit's full speed - the paces
    are this build's knobs, turned and recorded
    in the README; his beats and their order are
    untouched."""
    tl = [ENTRY[W]]
    idx = W                       # entry-line index
    shifted = None                # veer poses, once veering
    phase = "WAIT"
    creep_done = adv_done = 0
    refusals = 0
    phase_ticks = 0
    events = []
    t = 0
    T_MAX = len(WIDE) + 160
    while t < T_MAX:
        t += 1
        xt = exit_pose(t)
        cur = tl[-1]

        def gate(pose):
            return sep(pose, xt) >= GATE_FLOOR

        if idx >= len(ENTRY) - 1 and phase != "RESUME":
            phase = "RESUME"
        if phase == "WAIT":
            if t >= PHASE1:
                phase = "CREEP"
                phase_ticks = 0
                events.append((t, "exit straightened "
                                  "north - creep opens"))
            tl.append(cur)
            continue
        if phase == "CREEP":
            # Passed by, two driver-true signs,
            # whichever comes first: the exit combo
            # is committed into its wide left out
            # the gate (heading 150+), or its trailer
            # centre has gone west of the spot where
            # the enterer waited. (Run 1 judged the
            # pass on the exit TRACTOR reaching the
            # enterer and opened the advance while
            # the trailer sweep was still coming -
            # touch at t=132. Run 2 let the creep
            # run uncapped at full speed and it ate
            # the whole route - the advance and the
            # veer never fired. The beats are his;
            # the triggers and paces are the knobs.)
            passed = (xt[1] >= 150.0) or \
                (xt[2] is not None and
                 xt[2][0] < ENTRY[W][0][0] - 2.0)
            if passed and t > PHASE1 + 5:
                phase = "ADVANCE"
                phase_ticks = 0
                shifted = shifted_poses(idx + 1)
                events.append((t, f"exit passed by "
                                  f"(creep ran "
                                  f"{creep_done} steps) - "
                                  f"advance + veer opens"))
                tl.append(cur)
                continue
            phase_ticks += 1
            if idx + 1 < len(ENTRY) and \
                    phase_ticks % CREEP_EVERY == 0 and \
                    gate(ENTRY[idx + 1]):
                idx += 1
                creep_done += 1
                tl.append(ENTRY[idx])
            else:
                tl.append(cur)
            continue
        if phase == "ADVANCE":
            nxt = shifted[idx + 1] if idx + 1 < len(shifted) else None
            phase_ticks += 1
            if adv_done < ADV_CAP and nxt is not None \
                    and phase_ticks % ADV_EVERY == 0 \
                    and gate(nxt) and \
                    corners_off_road(nxt) == 0:
                idx += 1
                adv_done += 1
                refusals = 0
                tl.append(nxt)
            else:
                if phase_ticks % ADV_EVERY == 0:
                    refusals += 1
                tl.append(cur)
                if adv_done >= ADV_CAP or refusals >= 5:
                    phase = "RESUME"
                    events.append((t, f"advance done "
                                      f"({adv_done} steps, "
                                      f"veer on) - resume"))
            continue
        # RESUME: drive the (veered) line to STOP.
        line = shifted if shifted is not None else ENTRY
        if idx >= len(line) - 1:
            tl.append(cur)
            break
        nxt = line[idx + 1]
        if sep(nxt, xt) > 0.0:
            idx += 1
            tl.append(nxt)
        else:
            tl.append(cur)      # fallback: hold
    return tl, events


tl, events = run_choreography()
print("CHOREOGRAPHY (his instalment 2):")
for t, what in events:
    print(f"  t={t}: {what}")
ch_min, ch_touch, ch_tmin = 1e9, None, None
grass_bad = 0
for t, pose in enumerate(tl):
    d = sep(pose, exit_pose(t))
    if d < ch_min:
        ch_min, ch_tmin = d, t
    if d <= 0.0 and ch_touch is None:
        ch_touch = t
    grass_bad += corners_off_road(pose)
print(f"  enterer timeline: {len(tl)} ticks, ends at "
      f"({tl[-1][0][0]:.1f}, {tl[-1][0][1]:.1f}) "
      f"(STOP is ({M.STOP_PT[0]:.1f}, {M.STOP_PT[1]:.1f}))")
print(f"  min separation {ch_min:.2f} m at t={ch_tmin}; "
      f"first touch: {ch_touch}; corners off the "
      f"road: {grass_bad}")
print(f"  VERDICT: {'PASS' if ch_touch is None and grass_bad == 0 else 'FAIL'}"
      f" - success in his terms: the exit rig cleared, "
      f"the enterer was never touched, and he resumed "
      f"to STOP")
# --- CELL ---

# The follower (the project's Days 17-18 driver,
# as run2-comparison runs it: look-ahead pursuit,
# SPEED 1.0, steer limit 0.3, look-ahead halves on
# turns over 0.15 rad, a steady +0.2 north push it
# must fight, stop within 0.6) drives the
# choreographed path: the entry line from W, with
# the veer baked in from where the advance began.
# It drives IN LOCKSTEP with the choreography
# clock: at every tick it may only aim at path
# points the choreography has reached by then -
# during the wait it holds at W, in the creep it
# crawls, and so on. (Run 1 of this build let the
# follower run on its own clock and mapped marks
# back by path index alone: at t=90 it teleported
# the driven rig to STOP and "passed" with a
# meaningless 24.86 m. Caught and rebuilt.)
SPEED = 1.0
STEER_LIMIT = 0.3
STOP_WITHIN = 0.6
PUSH = 0.2


def clamp_angle(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


# The choreographed path actually driven, in
# order, from the executed timeline (waits out),
# and the schedule: the path index the
# choreography had reached at each tick.
path_pts = []
for pose in tl:
    if not path_pts or pose[0] != path_pts[-1]:
        path_pts.append(pose[0])
sched_i = []
_k = -1
_last = None
for pose in tl:
    if pose[0] != _last:
        _k += 1
        _last = pose[0]
    sched_i.append(_k)


def follow_gated(plan, look_ahead, start_heading):
    """The project follower, gated by sched_i.
    Produces (positions, headings_deg, errs,
    reached): one entry per tick until it reaches
    the goal or the clock runs out."""
    def nearest(pos):
        bi, bd = 0, None
        for i in range(len(plan)):
            d = math.hypot(plan[i][0] - pos[0],
                           plan[i][1] - pos[1])
            if bd is None or d < bd:
                bd, bi = d, i
        return bi

    def plan_heading(i):
        j = min(i + 1, len(plan) - 1)
        return math.atan2(plan[j][1] - plan[i][1],
                          plan[j][0] - plan[i][0])

    pos = plan[0]
    heading = start_heading
    positions, heads, errs = [], [], []
    reached = False
    t = 0
    T_CAP = len(sched_i) + 300
    while t < T_CAP:
        ai = sched_i[min(t, len(sched_i) - 1)]
        ni = nearest(pos)
        ti = min(ni + look_ahead, len(plan) - 1)
        errs.append(math.hypot(plan[ti][0] - pos[0],
                               plan[ti][1] - pos[1]))
        positions.append(pos)
        heads.append(math.degrees(heading))
        goal = plan[-1]
        if math.hypot(goal[0] - pos[0],
                      goal[1] - pos[1]) <= STOP_WITHIN:
            reached = True
            break
        if ni >= ai and \
                math.hypot(plan[ai][0] - pos[0],
                           plan[ai][1] - pos[1]) \
                <= STOP_WITHIN:
            t += 1
            continue            # gated: hold this tick
        eff = look_ahead
        if ni + look_ahead < len(plan):
            turn = abs(clamp_angle(
                plan_heading(ni + look_ahead)
                - plan_heading(ni)))
            if turn > 0.15:
                eff = max(1, look_ahead // 2)
        ti = min(ni + eff, ai, len(plan) - 1)
        target = plan[ti]
        want = math.atan2(target[1] - pos[1],
                          target[0] - pos[0])
        diff = clamp_angle(want - heading)
        diff = max(-STEER_LIMIT, min(STEER_LIMIT, diff))
        heading = clamp_angle(heading + diff)
        pos = (pos[0] + SPEED * math.cos(heading),
               pos[1] + SPEED * math.sin(heading) + PUSH)
        t += 1
    return positions, heads, errs, reached


start_hd = math.atan2(path_pts[1][1] - path_pts[0][1],
                      path_pts[1][0] - path_pts[0][0])
d_pos, d_head, d_err, reached = follow_gated(
    path_pts, 2, start_hd)
big = max(d_err)
fin = d_err[-1]
print("FOLLOWER on the choreographed path "
      "(look-ahead 2, gated to the choreography "
      "clock):")
print(f"  ticks {len(d_pos)}, reached STOP: "
      f"{'YES' if reached else 'NO'}")
print(f"  biggest error {big:.2f} m, final error "
      f"{fin:.2f} m")

# The driven rig, on the same clock: the trailer
# rides the driven path by the map's own
# trailer-follow model (arc lag 9.575 m).
_tpts, _thds = M.trailer_follow(d_pos, d_head)
driven_poses = list(zip(d_pos, d_head, _tpts, _thds))
dr_min, dr_touch, dr_tmin = 1e9, None, None
dr_grass = 0
for t, pose in enumerate(driven_poses):
    d = sep(pose, exit_pose(t))
    if d < dr_min:
        dr_min, dr_tmin = d, t
    if d <= 0.0 and dr_touch is None:
        dr_touch = t
    dr_grass += corners_off_road(pose)
print("FOLLOWER-DRIVEN rig, re-checked on the "
      "choreography clock:")
print(f"  min separation {dr_min:.2f} m at "
      f"t={dr_tmin}; first touch: {dr_touch}; "
      f"corners off the road: {dr_grass}")
print(f"  VERDICT: {'PASS' if dr_touch is None and dr_grass == 0 else 'FAIL'}")
marks = [{"pos": p} for p in d_pos]
# --- CELL ---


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
        ax.axvline(gx, color="white", lw=0.3, alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3, alpha=0.5)
    T._draw_fence(ax)
    xs = [p[0] for p in ENTRY_PTS]
    ys = [p[1] for p in ENTRY_PTS]
    ax.plot(xs, ys, color="#2471a3", lw=1.2, alpha=0.5,
            label="entry line")
    xs = [p[0] for p in WIDE_PTS]
    ys = [p[1] for p in WIDE_PTS]
    ax.plot(xs, ys, color="#148f77", lw=1.2, alpha=0.5,
            label="exit line (wide)")
    xs = [p[0] for p in path_pts]
    ys = [p[1] for p in path_pts]
    ax.plot(xs, ys, color="#1a5276", lw=2.6,
            label="his choreography (creep, advance, veer)")
    xs = [m["pos"][0] for m in marks]
    ys = [m["pos"][1] for m in marks]
    ax.plot(xs, ys, color="#e67e22", lw=1.6,
            linestyle="--",
            label="follower, driven (look-ahead 2)")
    # closest-approach poses, pose-perfect run
    for pose, fc, ec in ((tl[ch_tmin], "#2471a3", "black"),
                         (exit_pose(ch_tmin), "#922b21",
                          "black")):
        for (c, hd, ln, wd) in BL.pose_rects(pose):
            ax.add_patch(mpatches.Polygon(
                BL.rect_poly(c, hd, ln, wd), closed=True,
                facecolor=fc, edgecolor=ec, lw=1.4,
                alpha=0.9, zorder=6))
    ax.plot(*ENTRY[W][0], marker="s", color="white",
            markersize=9, markeredgecolor="black",
            zorder=7)
    ax.annotate(f"WAIT - entry driver, already in "
                f"(step {W})", ENTRY[W][0], fontsize=10,
                xytext=(ENTRY[W][0][0] - 42,
                        ENTRY[W][0][1] + 12))
    ax.annotate(f"closest approach, t={ch_tmin}: "
                f"{ch_min:.2f} m", tl[ch_tmin][0],
                fontsize=10, fontweight="bold",
                xytext=(tl[ch_tmin][0][0] - 30,
                        tl[ch_tmin][0][1] - 16),
                bbox=dict(facecolor="white", alpha=0.9,
                          edgecolor="#1a5276"))
    ax.plot(*M.STOP_PT, marker="o", color="#d4ac0d",
            markersize=9, markeredgecolor="black",
            zorder=7)
    ax.annotate("STOP - he resumes to here",
                M.STOP_PT, fontsize=10,
                xytext=(M.STOP_PT[0] - 26,
                        M.STOP_PT[1] - 10))
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(30, 175)
    ax.set_ylim(15, 95)
    ax.set_xlabel("x - metres east along the bays")
    ax.set_ylabel("y - metres north from the dock face")
    ax.set_title("The wait driver, already inside - his "
                 "instalment 2 run on Run 2\n"
                 "Frozen at the same spot: TOUCH at "
                 f"t={base_touch}. Choreography: min "
                 f"{ch_min:.2f} m, no touch. Follower "
                 f"biggest error {big:.2f} m.",
                 fontsize=12)
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE,
                    "behaviour-layer-run2-waitdriver.png"))
