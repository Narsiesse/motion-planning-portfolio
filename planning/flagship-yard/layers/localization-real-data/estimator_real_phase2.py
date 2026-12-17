# LOCALIZATION - REAL DATA, PHASE 2: THE FIXED ESTIMATOR,
# GATES UNCHANGED, ON A DIFFERENT RECORDING.
#
# estimator_real_v2.py built the three fixes (outlier gate
# with re-acquisition, CoG baseline gate, wheel scale) and
# graded them on the NCLT session of 2013-04-05. A fix tuned
# to one recording proves little, so this build runs THE
# SAME fixed estimator - GATE_M, REACQ_K, COG_BASELINE_M,
# the turn gate and both gains copied unchanged below - on
# a different day's recording: NCLT 2013-02-23, the same
# Segway and receiver on the same campus, 79.5 minutes.
# (2013-01-10 was checked first and rejected: at 17 minutes
# it is too short for the standing rule - a 30-minute graded
# window plus a SEPARATE calibration stretch after it.)
#
# What is re-measured here, and why that is not retuning:
# the frame alignment (plumbing, as in v1) and the WHEEL
# SCALE, by the identical procedure - truth length over
# wheel length on the stretch after the graded window, the
# window itself never used. A wheel scale is a property of
# the vehicle and its tyres that day; a calibration is
# re-measured, not retuned. The gates - the actual fixes -
# are frozen. If they were going to fail on a different
# day's noise, this is where it would show.
#
# This session's window is ruder than the first one's, in
# different ways: the honest fixes run a little noisier
# (median ~3.5 m, p90 ~10 m), the receiver drops out
# entirely for ~93 s in the middle of the window, and the
# stretch after the gap is not wild but BIASED - consumed
# fixes sitting a consistent ~30-58 m from truth for
# minutes. A third failure shape, neither honest nor wild:
# shifted. What it exposes is the wound the three fixes
# never claimed to treat - the heading. CoG fires zero
# times again on this winding route, the gyro's drift is
# never re-read, and the heading error grows all window
# (median ~4 deg in the first minutes, ~132 deg at the
# end). Position survives that while fixes flow; the
# outage-plus-bias stretch is where it collects its bill.
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SESSION = "2013-02-23"
WIN_DIR = os.path.join(DATA, f"session_{SESSION}", "window")
CAL_DIR = os.path.join(DATA, f"session_{SESSION}", "calib")

# v5's gain structure, unchanged
GPS_EVERY = 25        # ticks between fixes
GPS_GAIN = 0.5
COG_GAIN = 0.3
DT = 0.1              # s per tick (10 Hz grid)
WINDOW = (120.0, 1920.0)   # s, v1's convention, unchanged

# THE FIXES - FROZEN, copied unchanged from
# estimator_real_v2.py. Changing them here would break
# the experiment.
GATE_M = 25.0            # outlier rejection gate (m)
REACQ_K = 8              # refused fixes whose implied
                         # corrections must agree before
                         # the gate re-opens
COG_BASELINE_M = 30.0    # CoG minimum baseline (m)
COG_TURN_MAX = 5.0       # turn gate over the CoG leg (deg)


def wrap(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def load(name, folder):
    return np.loadtxt(os.path.join(folder, name), delimiter=",")


# ---------- the window streams - v1's loading, verbatim logic
gt = load(f"groundtruth_{SESSION}.csv", WIN_DIR)
T0 = gt[0, 0]
tgt = (gt[:, 0] - T0) / 1e6
TX, TY = gt[:, 1], gt[:, 2]          # North, East (m)
TYAW = gt[:, 6]                      # rad, clockwise from N

grid = np.arange(WINDOW[0], WINDOW[1] + 1e-9, DT)
gx = np.interp(grid, tgt, TX)
gy = np.interp(grid, tgt, TY)
gyaw_u = np.interp(grid, tgt, np.unwrap(TYAW))
gyaw = np.degrees(gyaw_u)
N = len(grid)

wh = load("wheels.csv", WIN_DIR)
tw = (wh[:, 0] - T0) / 1e6
vmean = 0.5 * (wh[:, 1] + wh[:, 2])
cum_w = np.concatenate(
    ([0.0], np.cumsum(0.5 * (vmean[1:] + vmean[:-1])
                      * np.diff(tw))))
dist_at = np.interp(grid, tw, cum_w)
STEP_D = np.diff(dist_at)

ms = load("ms25.csv", WIN_DIR)
tm = (ms[:, 0] - T0) / 1e6
rate = ms[:, 9]                       # rad/s, heading rate
cum_g = np.concatenate(
    ([0.0], np.cumsum(0.5 * (rate[1:] + rate[:-1])
                      * np.diff(tm))))
gyro_at = np.interp(grid, tm, cum_g)
STEP_DH = np.degrees(np.diff(gyro_at))

gps = load("gps.csv", WIN_DIR)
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

# ---------- the wheel scale, identical procedure to v2:
# measured on the stretch after the graded window (the
# first ~2 s of the calib files are the fetch margin and
# are skipped); the window itself is never used
cgt = load(f"groundtruth_{SESSION}.csv", CAL_DIR)
CT0 = cgt[0, 0]
ct = (cgt[:, 0] - CT0) / 1e6
ckeep = ct >= 2.0
CX, CY = cgt[ckeep, 1], cgt[ckeep, 2]
CAL_TRUTH_M = float(np.sum(np.hypot(np.diff(CX), np.diff(CY))))
cwh = load("wheels.csv", CAL_DIR)
ctw = (cwh[:, 0] - CT0) / 1e6
cvm = 0.5 * (cwh[:, 1] + cwh[:, 2])
ccum = np.concatenate(
    ([0.0], np.cumsum(0.5 * (cvm[1:] + cvm[:-1])
                      * np.diff(ctw))))
CAL_WHEEL_M = float(
    np.interp(ct[ckeep][-1], ctw, ccum)
    - np.interp(ct[ckeep][0], ctw, ccum))
WHEEL_SCALE = CAL_TRUTH_M / CAL_WHEEL_M


def run_fixed():
    """v2's fixed core, unchanged: calibrated steps, the
    outlier gate with re-acquisition, CoG on a >=30 m
    baseline of accepted fixes."""
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    perr, herr = [0.0], [0.0]
    cog_ref = None
    turn_since_ref = 0.0
    offered = accepted = refused = cog_fires = 0
    refused_span = []
    refused_wild = 0
    streak = []
    reacq_times = []
    dist_since_acc = 0.0
    gi = 0
    for i in range(N - 1):
        d_meas = STEP_D[i] * WHEEL_SCALE
        dh_meas = STEP_DH[i]
        eh = eh + dh_meas
        turn_since_ref += abs(dh_meas)
        dist_since_acc += abs(d_meas)
        ex = ex + d_meas * math.cos(math.radians(eh))
        ey = ey + d_meas * math.sin(math.radians(eh))
        if (i + 1) % GPS_EVERY == 0:
            t_now = grid[i + 1]
            while gi < len(tg_w) - 1 and tg_w[gi + 1] <= t_now:
                gi += 1
            fx, fy = GPS_XY[gi]
            offered += 1
            if math.hypot(fx - ex, fy - ey) > GATE_M:
                refused += 1
                refused_span.append(t_now)
                if GPS_RES[gi] > 50.0:
                    refused_wild += 1
                streak.append((fx - ex, fy - ey))
                if len(streak) >= REACQ_K:
                    win = streak[-REACQ_K:]
                    mx = float(np.median([c[0] for c in win]))
                    my = float(np.median([c[1] for c in win]))
                    if all(math.hypot(c[0] - mx, c[1] - my)
                           <= GATE_M for c in win) \
                            and math.hypot(mx, my) <= \
                            GATE_M + dist_since_acc:
                        ex = ex + mx
                        ey = ey + my
                        reacq_times.append(t_now)
                        streak = []
                        dist_since_acc = 0.0
                        cog_ref = (fx, fy)
                        turn_since_ref = 0.0
                perr.append(math.hypot(ex - gx[i + 1],
                                       ey - gy[i + 1]))
                herr.append(abs(wrap(eh - gyaw[i + 1])))
                continue
            accepted += 1
            streak = []
            dist_since_acc = 0.0
            ex = ex + GPS_GAIN * (fx - ex)
            ey = ey + GPS_GAIN * (fy - ey)
            if cog_ref is None:
                cog_ref = (fx, fy)
                turn_since_ref = 0.0
            elif math.hypot(fx - cog_ref[0],
                            fy - cog_ref[1]) >= COG_BASELINE_M:
                if turn_since_ref < COG_TURN_MAX:
                    cog = math.degrees(math.atan2(
                        fy - cog_ref[1], fx - cog_ref[0]))
                    eh = eh + COG_GAIN * wrap(cog - eh)
                    cog_fires += 1
                cog_ref = (fx, fy)
                turn_since_ref = 0.0
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
wheel_len = float(dist_at[-1] - dist_at[0])
print(f"Real-data phase 2 - the fixed estimator, gates "
      f"unchanged, on a different recording: NCLT {SESSION}, "
      f"window {WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, {N} ticks; "
      f"truth path {truth_len:.0f} m; wheels read "
      f"{wheel_len:.0f} m raw in the window "
      f"({100 * (wheel_len / truth_len - 1):+.1f}%)")
print(f"Fix-error distribution in this window (after "
      f"alignment): median {np.median(GPS_RES):.2f} m, p90 "
      f"{np.percentile(GPS_RES, 90):.2f} m, p95 "
      f"{np.percentile(GPS_RES, 95):.2f} m; "
      f"{100 * (GPS_RES > 50).mean():.1f}% of rows wild "
      f"(>50 m)")
print(f"Wheel scale by v2's procedure (stretch after the "
      f"window; window never used): truth {CAL_TRUTH_M:.0f} "
      f"m, wheels {CAL_WHEEL_M:.0f} m, scale "
      f"{WHEEL_SCALE:.4f}")
print(f"Gates frozen from v2: GATE {GATE_M:.0f} m, "
      f"REACQ_K {REACQ_K}, CoG baseline {COG_BASELINE_M:.0f} "
      f"m, turn gate {COG_TURN_MAX:.0f} deg, gains "
      f"{GPS_GAIN}/{COG_GAIN}")

perr, herr, off, acc, ref, cf, rspan, rwild, reacq = \
    run_fixed()
_gaps = np.diff(tg_w)
print(f"Receiver gaps in the window: largest "
      f"{_gaps.max():.0f} s with no GPS rows at all "
      f"(at t={tg_w[int(np.argmax(_gaps))]:.0f} s)")
print(f"\nFIXED ESTIMATOR on {SESSION}: max {max(perr):.2f} "
      f"m, mean {sum(perr) / len(perr):.2f} m, median "
      f"{float(np.median(perr)):.2f} m, final {perr[-1]:.2f} "
      f"m, heading max {max(herr):.1f} deg")
print(f"  max error at t="
      f"{grid[int(np.argmax(perr))]:.0f} s; final is read "
      f"under v1's frozen-tail convention (the grid runs "
      f"past the data's end, as in v1 and v2)")
print(f"  fixes offered {off}, accepted {acc}, refused "
      f"{ref} (of the refused, {rwild} were in fact wild, "
      f">50 m from truth)")
if rspan:
    print(f"  refusals span t={min(rspan):.0f}-{max(rspan):.0f}"
          f" s; CoG fires {cf}")
print(f"  re-acquisitions: {len(reacq)}"
      + (f", at t=" + ", ".join(f"{t:.0f}" for t in reacq)
         + " s" if reacq else " - the gate never re-opened"))
