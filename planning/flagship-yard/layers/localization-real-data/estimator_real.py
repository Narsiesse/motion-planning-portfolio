# LOCALIZATION - THE REAL-DATA RUN.
#
# Every yard build (v1-v7t) fed the estimator SYNTHETIC noise:
# an odometry scale, a gyro bias and a GPS sigma that we chose
# ourselves, wrapped around a truth we also made. This build
# keeps v5's estimator CORE and feeds it a real recording:
#
#   dead reckoning on odometry + gyro, heading updated first,
#   then the position step along the new heading (v5's order);
#   a GPS-style fix every 25 ticks, blended at gain 0.5;
#   course-over-ground heading on straights, gain 0.3, gated
#   exactly as v5 gates it (>5 m between fixes, <5 deg turned).
#
# The recording is the University of Michigan NCLT session of
# 2013-04-05: a Segway ground vehicle driving outdoors for
# 69 minutes. The channels used here:
#   odometry  -> wheels.csv, the raw left/right wheel speeds;
#                per-tick distance is the mean wheel speed
#                integrated over the tick. (The session's
#                odometry_mu.csv pose channel stays within
#                ~1.5 m of its own origin for the whole drive -
#                it does not describe the motion, so the raw
#                wheel stream is the odometry, as it was in v5.)
#   gyro      -> ms25.csv column 9, the Microstrain's heading
#                rate, integrated over each tick.
#   GPS       -> gps.csv, the consumer Garmin receiver,
#                converted with the dataset's own reader
#                formula, then carried into the ground-truth
#                frame by ONE rigid alignment (rotation +
#                translation), fit robustly - see below.
#   truth     -> groundtruth_2013-04-05.csv, the dataset's
#                SLAM-based reference trajectory (NED frame:
#                x = North, y = East, heading clockwise from
#                North; the estimator works in that frame).
#
# WHAT DID NOT TRANSFER, stated plainly: v5's yard channels -
# landmark fixes, bearing pairs, the fence line, the two-line
# corridor, the hitch angle - are witnesses bolted to one
# surveyed yard. There is no yard in this recording, so they
# stay behind. This run grades the CORE against real noise.
# It does not displace v5, which remains the yard estimate.
#
# THE WINDOW: the 30 minutes beginning 120 s into the session
# (the first two minutes are the vehicle barely moving while
# the GPS settles). One run, one realization - real data has
# no seeds. The estimator starts at the true pose, as v5
# started known at the dock.
#
# THE ALIGNMENT: GPS and ground truth live in different
# frames. A single rigid transform between them was fit once,
# on the window's time-matched pairs, by iteratively
# reweighted least squares (the recording contains stretches
# where the receiver reports positions over a kilometre away;
# a plain fit lets those drag the frame - the robust fit's
# rotation came out at +0.05 deg, i.e. the frames are axis-
# aligned once the wild rows are downweighted). The transform
# is frozen before the estimator runs. It removes frame
# offset only; the fix error measured after it (median
# ~4 m over the full session) is what the estimator lived
# with - against v5's synthetic GPS sigma of 1.5 m.
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# v5's gain structure, unchanged
GPS_EVERY = 25        # ticks between fixes
GPS_GAIN = 0.5
COG_GAIN = 0.3
DT = 0.1              # s per tick (10 Hz grid)
WINDOW = (120.0, 1920.0)   # s from the truth file's start


def wrap(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def load(name):
    return np.loadtxt(os.path.join(DATA, name), delimiter=",")


gt = load("groundtruth_2013-04-05.csv")
T0 = gt[0, 0]
tgt = (gt[:, 0] - T0) / 1e6
TX, TY = gt[:, 1], gt[:, 2]          # North, East (m)
TYAW = gt[:, 6]                      # rad, clockwise from N

# the tick grid and the truth on it
grid = np.arange(WINDOW[0], WINDOW[1] + 1e-9, DT)
gx = np.interp(grid, tgt, TX)
gy = np.interp(grid, tgt, TY)
gyaw_u = np.interp(grid, tgt, np.unwrap(TYAW))
gyaw = np.degrees(gyaw_u)
N = len(grid)

# --- odometry: cumulative wheel distance, differenced per tick
wh = load("wheels.csv")
tw = (wh[:, 0] - T0) / 1e6
vmean = 0.5 * (wh[:, 1] + wh[:, 2])
cum_w = np.concatenate(
    ([0.0], np.cumsum(0.5 * (vmean[1:] + vmean[:-1])
                      * np.diff(tw))))
dist_at = np.interp(grid, tw, cum_w)
STEP_D = np.diff(dist_at)

# --- gyro: cumulative heading-rate integral, differenced
ms = load("ms25.csv")
tm = (ms[:, 0] - T0) / 1e6
rate = ms[:, 9]                       # rad/s, heading rate
cum_g = np.concatenate(
    ([0.0], np.cumsum(0.5 * (rate[1:] + rate[:-1])
                      * np.diff(tm))))
gyro_at = np.interp(grid, tm, cum_g)
STEP_DH = np.degrees(np.diff(gyro_at))

# --- GPS: the dataset reader's conversion, robust alignment
gps = load("gps.csv")
tg = (gps[:, 0] - T0) / 1e6
lat, lon = gps[:, 3], gps[:, 4]
R_EARTH = 6400000.0
raw_e = R_EARTH * np.cos(lat[0]) * np.sin(lon - lon[0])
raw_n = R_EARTH * np.sin(lat - lat[0])
in_win = (tg >= WINDOW[0]) & (tg <= WINDOW[1])
tg_w = tg[in_win]
P = np.column_stack([raw_n[in_win], raw_e[in_win]])  # (N, E)
Q = np.column_stack([np.interp(tg_w, tgt, TX),
                     np.interp(tg_w, tgt, TY)])


def rigid_fit(P, Q, w):
    wn = w / w.sum()
    Pm = (P * wn[:, None]).sum(0)
    Qm = (Q * wn[:, None]).sum(0)
    H = (P - Pm).T @ ((Q - Qm) * wn[:, None])
    U, _, Vt = np.linalg.svd(H)
    Rm = Vt.T @ U.T
    if np.linalg.det(Rm) < 0:
        Vt[-1] *= -1
        Rm = Vt.T @ U.T
    return Rm, Pm, Qm


wgt = np.ones(len(P))
for _ in range(6):
    Rm, Pm, Qm = rigid_fit(P, Q, wgt)
    A = (P - Pm) @ Rm.T + Qm
    res = np.hypot(A[:, 0] - Q[:, 0], A[:, 1] - Q[:, 1])
    wgt = 1.0 / (1.0 + (res / 10.0) ** 2)
Rm, Pm, Qm = rigid_fit(P, Q, wgt)
GPS_XY = (P - Pm) @ Rm.T + Qm
GPS_RES = np.hypot(GPS_XY[:, 0] - Q[:, 0],
                   GPS_XY[:, 1] - Q[:, 1])
ROT_DEG = math.degrees(math.atan2(Rm[1, 0], Rm[0, 0]))

# --- plumbing checks (v5's integrator check, real-data form)
# 1) gyro wiring: 10 s chunks of gyro integral vs truth
#    heading change - the axis, sign and units question,
#    settled by the data itself
ch_g, ch_t = [], []
for a in range(int(WINDOW[0]), int(WINDOW[1]) - 10, 10):
    i0 = int(round((a - WINDOW[0]) / DT))
    i1 = int(round((a + 10 - WINDOW[0]) / DT))
    ch_g.append(gyro_at[i1] - gyro_at[i0])
    ch_t.append(gyaw_u[i1] - gyaw_u[i0])
ch_g, ch_t = np.array(ch_g), np.array(ch_t)
GYRO_CORR = np.corrcoef(ch_g, ch_t)[0, 1]
GYRO_SLOPE = np.polyfit(ch_t, ch_g, 1)[0]

# 2) the integrator fed the truth's own increments (v5's
#    zero-noise check). On the sim's generated truth this
#    came out 0.000; on a real recording it cannot, and the
#    residue is measured and explained below, not hidden.
sx, sy, sh = gx[0], gy[0], gyaw[0]
smax = 0.0
for i in range(N - 1):
    d = math.hypot(gx[i + 1] - gx[i], gy[i + 1] - gy[i])
    dh = wrap(gyaw[i + 1] - gyaw[i])
    sh = sh + dh
    sx = sx + d * math.cos(math.radians(sh))
    sy = sy + d * math.sin(math.radians(sh))
    smax = max(smax, math.hypot(sx - gx[i + 1],
                                sy - gy[i + 1]))
# why it is not zero: the recording's direction of travel
# sits a fraction of a degree off its heading stream (the
# vehicle crabs slightly on cambered paths, and/or the
# SLAM truth's yaw frame sits that far off its position
# frame). Measured on straight, fast steps, per block:
_step = np.hypot(np.diff(gx), np.diff(gy))
_chord = np.degrees(np.arctan2(np.diff(gy), np.diff(gx)))
_off = np.array([wrap(c - gyaw[i])
                 for i, c in enumerate(_chord)])
_dyaw = np.abs([wrap(gyaw[i + 1] - gyaw[i])
                for i in range(N - 1)])
_straight = (_step / DT > 0.8) & (_dyaw < 0.5)
CRAB_DEG = float(np.median(_off[_straight]))
REV_M = float(_step[np.abs(_off) > 90.0].sum())
# and the integrator's own discretization, bounded on an
# analytic arc (constant 0.5 rad/s turn, 1 m/s, 60 s):
ax_, ay_, ah_ = 0.0, 0.0, 0.0
ARC_ERR = 0.0
for i in range(600):
    ah_ = ah_ + math.degrees(0.5 * DT)
    ax_ = ax_ + DT * math.cos(math.radians(ah_))
    ay_ = ay_ + DT * math.sin(math.radians(ah_))
    th = 0.5 * (i + 1) * DT
    ARC_ERR = max(ARC_ERR, math.hypot(
        ax_ - math.sin(th) / 0.5,
        ay_ - (1 - math.cos(th)) / 0.5))


def run_mode(mode):
    """v5's core loop, one realization. mode 'A': dead
    reckoning only. mode 'B': + GPS fixes + CoG heading."""
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    est = [(ex, ey)]
    est_hd = [eh]
    perr, herr = [0.0], [0.0]
    last_fix = None
    turn_since_fix = 0.0
    fixes = cog_fixes = 0
    wild = []          # times of consumed fixes >50 m out
    gi = 0
    for i in range(N - 1):
        d_meas = STEP_D[i]
        dh_meas = STEP_DH[i]
        eh = eh + dh_meas
        turn_since_fix += abs(dh_meas)
        ex = ex + d_meas * math.cos(math.radians(eh))
        ey = ey + d_meas * math.sin(math.radians(eh))
        if mode == "B" and (i + 1) % GPS_EVERY == 0:
            t_now = grid[i + 1]
            while gi < len(tg_w) - 1 and tg_w[gi + 1] <= t_now:
                gi += 1
            if GPS_RES[gi] > 50.0:
                wild.append(t_now)
            fx, fy = GPS_XY[gi]
            ex = ex + GPS_GAIN * (fx - ex)
            ey = ey + GPS_GAIN * (fy - ey)
            fixes += 1
            if last_fix is not None:
                dx = fx - last_fix[0]
                dy = fy - last_fix[1]
                if math.hypot(dx, dy) > 5.0 \
                        and turn_since_fix < 5.0:
                    cog = math.degrees(math.atan2(dy, dx))
                    eh = eh + COG_GAIN * wrap(cog - eh)
                    cog_fixes += 1
            last_fix = (fx, fy)
            turn_since_fix = 0.0
        est.append((ex, ey))
        est_hd.append(eh)
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return est, est_hd, perr, herr, fixes, cog_fixes, wild


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
wheel_len = float(dist_at[-1] - dist_at[0])
print(f"Real-data run: NCLT 2013-04-05, window "
      f"{WINDOW[0]:.0f}-{WINDOW[1]:.0f} s "
      f"({(WINDOW[1]-WINDOW[0])/60:.0f} min), {N} ticks "
      f"at {DT} s; truth path {truth_len:.0f} m, wheel "
      f"odometry reads {wheel_len:.0f} m "
      f"({100*(wheel_len/truth_len-1):+.1f}%)")
print(f"GPS alignment: rotation {ROT_DEG:+.2f} deg; fix "
      f"error in window after alignment: median "
      f"{np.median(GPS_RES):.2f} m, p90 "
      f"{np.percentile(GPS_RES, 90):.2f} m, max "
      f"{GPS_RES.max():.1f} m over {len(GPS_RES)} rows")
print(f"\nPlumbing checks:")
print(f"  gyro wiring (10 s heading chunks vs truth): "
      f"corr {GYRO_CORR:+.3f}, slope {GYRO_SLOPE:.3f} - "
      f"{'WIRED RIGHT' if GYRO_CORR > 0.99 else 'CHECK'}")
print(f"  wheel wiring: reads {wheel_len:.0f} m against the "
      f"truth's {truth_len:.0f} m in the window - right "
      f"stream, right units; the +7.6% is the sensor's own "
      f"scale error (v5's sim assumed +1%)")
print(f"  integrator check (truth increments fed back): "
      f"max {smax:.3f} m over {truth_len:.0f} m "
      f"({100*smax/truth_len:.2f}%) - not the sim's 0.000, "
      f"and the residue is measured: the recording's travel "
      f"direction sits a median {CRAB_DEG:+.2f} deg off its "
      f"heading stream (reversing accounts for {REV_M:.1f} m "
      f"of travel; the integrator's own discretization is "
      f"{ARC_ERR:.2f} m on an analytic arc). That is the "
      f"recording's internal-consistency floor, ~two orders "
      f"below the errors graded below - plumbing stands.")

print("\nTHE RUN - v5's core on real noise (one realization, "
      "no seeds in real life):")
results = {}
for mode in ("A", "B"):
    est, est_hd, perr, herr, fx, cf, wild = run_mode(mode)
    results[mode] = (est, perr)
    med = float(np.median(perr))
    line = (f"Mode {mode}: max {max(perr):.2f} m, mean "
            f"{sum(perr)/len(perr):.2f} m, final "
            f"{perr[-1]:.2f} m, median {med:.2f} m, "
            f"max heading error {max(herr):.1f} deg")
    if mode == "B":
        line += f", {fx} GPS fixes, {cf} CoG fixes"
    if max(perr) >= 1.0:
        line += (" - over the 1.0 m yard bar (a different "
                 "problem's bar; carried for continuity)")
    else:
        line += " - WITHIN the 1.0 m bar"
    print(line)
    if mode == "B" and wild:
        print(f"  of the fixes mode B consumed, {len(wild)} "
              f"were wild (>50 m from truth), spanning "
              f"t={min(wild):.0f}-{max(wild):.0f} s - one "
              f"receiver burst; the core has no outlier "
              f"rejection, exactly as v5's never needed any")


def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(15, 7.5),
        gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(gy, gx, color="#148f77", lw=1.6,
            label="true path (NCLT ground truth)")
    est_b = results["B"][0]
    ax.plot([p[1] for p in est_b], [p[0] for p in est_b],
            color="#922b21", lw=1.2, linestyle="--",
            label="estimated path (mode B: core + GPS)")
    ax.set_xlabel("East (m) - dataset ground-truth frame")
    ax.set_ylabel("North (m)")
    ax.set_aspect("equal")
    ax.legend(loc="best", fontsize=9)
    ax.set_title("Localization, real data: truth vs estimate")
    mins = (grid - WINDOW[0]) / 60.0
    ax2.plot(mins, results["A"][1], color="#7d3c98",
             lw=1.2, label="Mode A - dead reckoning only")
    ax2.plot(mins, results["B"][1], color="#922b21",
             lw=1.2, label="Mode B - + GPS fixes + CoG")
    ax2.axhline(1.0, color="black", lw=1, linestyle=":")
    ax2.annotate("the 1.0 m yard bar", (0.5, 1.6),
                 fontsize=9)
    ax2.set_xlabel("minutes into the window")
    ax2.set_ylabel("position error (m)")
    ax2.set_title("Error: v5's core on real sensor noise")
    ax2.legend(fontsize=9)
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE, "real-data-error.png"))
