# LOCALIZATION - THE REAL-DATA RUN, v2: THE THREE FIXES.
#
# estimator_real.py graded v5's estimator core on a real NCLT
# recording (2013-04-05) and came back with two named wounds:
# a 45 s burst of lying GPS fixes dragged the estimate to
# 804 m because the core has no outlier rejection, and the
# course-over-ground (CoG) channel poisoned the heading
# because at real fix spacing its baseline (~5 m) is the same
# size as the fix noise (median 3.26 m, p90 9.04 m). A third,
# quieter error sat under both: the wheels read +7.6% long.
# This build applies the three named fixes and re-grades THE
# IDENTICAL window of THE IDENTICAL recording, so before and
# after differ only by the fixes:
#
#   1. OUTLIER REJECTION - a fix that disagrees with the
#      dead-reckoned position by more than GATE_M is refused:
#      not blended, not used for CoG. GATE_M = 25 m, chosen
#      from the fix-error distribution, not from the burst:
#      the window's honest fixes run median 3.26 m / p90
#      9.04 m / p95 ~12 m, and a healthy estimate itself sits
#      ~10 m from truth, so an honest fix can disagree with
#      the estimate by ~20 m; 25 m is the round number above
#      that. Measured on the window: only ~2.7% of fixes sit
#      more than 25 m from truth, and they are the wild tail.
#      (The burst's fixes sit 50-799 m out - the gate did not
#      need to know that to be set where it is.)
#      THE GATE NEEDS A WAY BACK, and the first re-grade of
#      this build is the proof: with the gate alone, the
#      last fix was accepted at t=452 s; the gate then held
#      the estimate at 17-43 m all through the burst (its
#      job, done), but ~85 s of fix-free dead reckoning left
#      the estimate 47 m out when the burst ended - past its
#      own gate - and every honest fix after that (errors
#      0.2-4 m) was refused for the remaining 23 minutes:
#      587 of 720 refused, median error 257 m. A gate that
#      can never re-open fails the first time the ESTIMATE,
#      not the receiver, is the lost one. So the gate has
#      its standard companion, RE-ACQUISITION: if REACQ_K=8
#      consecutive refused fixes (20 s of fixes) all imply
#      nearly the same correction - each fix minus the
#      dead-reckoned position at its tick, all within
#      GATE_M of their median correction - the receiver has
#      been telling one consistent story and the estimate
#      is the lost one: apply the median correction and
#      resume. Honest fixes pass that test (their implied
#      corrections agree to ~14 m, measured); the burst's
#      wandering fixes cannot (their corrections scatter
#      ~800 m). But the second re-grade caught the cluster
#      test alone being fooled once: late in the burst the
#      receiver FROZE on one wrong position for ~30 s while
#      the vehicle crept, so its corrections looked
#      consistent too, and a re-acquisition at t=517 s
#      teleported the estimate 760 m (max error 814.85 m -
#      worse than no gate). The cap that separates the two
#      cases is geometry, not tuning: a re-acquisition may
#      only apply a correction up to GATE_M plus the
#      distance travelled since the last accepted fix -
#      dead reckoning cannot have lost more than it has
#      travelled, plus the gate. The frozen burst demanded
#      ~760 m against a ~110 m cap; the honest recovery
#      after the burst needed ~50 m against a ~140 m cap.
#      With the cap, the burst is refused end to end and
#      the gate re-opens once, on the honest fixes.
#   2. CoG BASELINE GATE - CoG heading is read only between
#      two accepted fixes at least COG_BASELINE_M = 30 m
#      apart (v5's yard rule was "on straights"; the turn
#      gate, <5 deg turned over the leg, is kept). 30 m is
#      ~3.3x the p90 fix error: the course between the fixes
#      is then set by the travel, not by the fix jitter -
#      a channel's soundness is a ratio (baseline / fix
#      noise), and this restores the ratio the yard had.
#   3. WHEEL SCALE CALIBRATION - the wheel distances are
#      multiplied by a scale measured on a SEPARATE stretch
#      of the same session: everything after the graded
#      window (the estimator's window data ends at the
#      window files' last row; the calibration files begin
#      with a 2 s fetch margin overlapping that, which is
#      skipped). Over that stretch the wheels read
#      ~2,715 m against the truth's ~2,521 m.
#      THE FLAG, PLAINLY: the calibration stretch is graded
#      against the dataset's ground truth standing in for a
#      measured course. In the field this one number comes
#      from driving a measured straight or a long clean GPS
#      leg; here the recording's own truth plays that part.
#      The graded window itself was NOT used to set the
#      scale - the calibration is in-sample with respect to
#      the session, out-of-sample with respect to the
#      window being graded.
#
# The gains are v5's, unchanged (fix every 25 ticks at 0.5,
# CoG at 0.3). The before column below is v1's mode B loop
# re-run in this file on the same streams, and it reproduces
# the recorded numbers (max 804.08 m, mean 33.34 m, median
# 9.02 m, final 9.55 m, heading max 172.1 deg) - checked in
# the printout. This build does not displace v5 either; it
# grades the fixed core. The yard channels still do not
# transfer.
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
WINDOW = (120.0, 1920.0)   # s, v1's convention, unchanged

# THE THREE FIXES - frozen constants
GATE_M = 25.0            # fix 1: outlier rejection gate (m)
REACQ_K = 8              # fix 1: refused fixes in a row whose
                         # implied corrections must agree
                         # (within GATE_M of their median)
                         # before the gate re-opens
COG_BASELINE_M = 30.0    # fix 2: CoG minimum baseline (m)
COG_TURN_MAX = 5.0       # v5's turn gate over the CoG leg (deg)
# fix 3's scale is measured below, on the calibration stretch


def wrap(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def load(name, folder=DATA):
    return np.loadtxt(os.path.join(folder, name), delimiter=",")


# ---------- the window streams - v1's loading, verbatim logic
gt = load("groundtruth_2013-04-05.csv")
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

wh = load("wheels.csv")
tw = (wh[:, 0] - T0) / 1e6
vmean = 0.5 * (wh[:, 1] + wh[:, 2])
cum_w = np.concatenate(
    ([0.0], np.cumsum(0.5 * (vmean[1:] + vmean[:-1])
                      * np.diff(tw))))
dist_at = np.interp(grid, tw, cum_w)
STEP_D = np.diff(dist_at)

ms = load("ms25.csv")
tm = (ms[:, 0] - T0) / 1e6
rate = ms[:, 9]                       # rad/s, heading rate
cum_g = np.concatenate(
    ([0.0], np.cumsum(0.5 * (rate[1:] + rate[:-1])
                      * np.diff(tm))))
gyro_at = np.interp(grid, tm, cum_g)
STEP_DH = np.degrees(np.diff(gyro_at))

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

# ---------- fix 3: the wheel scale, measured off-window
CAL = os.path.join(DATA, "calib_2013-04-05")
cgt = load("groundtruth_2013-04-05.csv", CAL)
CT0 = cgt[0, 0]
ct = (cgt[:, 0] - CT0) / 1e6
# the first ~2 s of the calib files are the fetch margin,
# overlapping the window files' margin - skip them, so the
# stretch is strictly data the graded run never saw
ckeep = ct >= 2.0
CX, CY = cgt[ckeep, 1], cgt[ckeep, 2]
CAL_TRUTH_M = float(np.sum(np.hypot(np.diff(CX), np.diff(CY))))
cwh = load("wheels.csv", CAL)
ctw = (cwh[:, 0] - CT0) / 1e6
cvm = 0.5 * (cwh[:, 1] + cwh[:, 2])
ccum = np.concatenate(
    ([0.0], np.cumsum(0.5 * (cvm[1:] + cvm[:-1])
                      * np.diff(ctw))))
CAL_WHEEL_M = float(
    np.interp(ct[ckeep][-1], ctw, ccum)
    - np.interp(ct[ckeep][0], ctw, ccum))
WHEEL_SCALE = CAL_TRUTH_M / CAL_WHEEL_M


def run_before():
    """v1's mode B, verbatim: uncalibrated steps, every fix
    blended, CoG on a >5 m baseline behind the <5 deg gate."""
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    est = [(ex, ey)]
    perr, herr = [0.0], [0.0]
    last_fix = None
    turn_since_fix = 0.0
    fixes = cog_fixes = 0
    gi = 0
    for i in range(N - 1):
        d_meas = STEP_D[i]
        dh_meas = STEP_DH[i]
        eh = eh + dh_meas
        turn_since_fix += abs(dh_meas)
        ex = ex + d_meas * math.cos(math.radians(eh))
        ey = ey + d_meas * math.sin(math.radians(eh))
        if (i + 1) % GPS_EVERY == 0:
            t_now = grid[i + 1]
            while gi < len(tg_w) - 1 and tg_w[gi + 1] <= t_now:
                gi += 1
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
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return est, perr, herr, fixes, cog_fixes


def run_after():
    """The fixed core: calibrated steps, the outlier gate
    with re-acquisition, CoG on a >=30 m baseline of
    accepted fixes."""
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    est = [(ex, ey)]
    perr, herr = [0.0], [0.0]
    cog_ref = None
    turn_since_ref = 0.0
    offered = accepted = refused = cog_fires = 0
    refused_span = []
    refused_wild = 0
    streak = []          # implied corrections of refused fixes
    reacq_times = []
    dist_since_acc = 0.0   # travel since the last accepted fix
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
                        # the receiver has told one consistent
                        # story for REACQ_K fixes, and the
                        # correction it demands is no larger
                        # than dead reckoning could have lost
                        # over the outage - the estimate is
                        # the lost one; take the correction
                        ex = ex + mx
                        ey = ey + my
                        reacq_times.append(t_now)
                        streak = []
                        dist_since_acc = 0.0
                        cog_ref = (fx, fy)
                        turn_since_ref = 0.0
                est.append((ex, ey))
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
        est.append((ex, ey))
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return est, perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v2 - the three fixes, same window: NCLT "
      f"2013-04-05, window {WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, "
      f"{N} ticks; truth path {truth_len:.0f} m")
print(f"\nFix-error distribution in the window (after "
      f"alignment): median {np.median(GPS_RES):.2f} m, p90 "
      f"{np.percentile(GPS_RES, 90):.2f} m, p95 "
      f"{np.percentile(GPS_RES, 95):.2f} m; "
      f"{100 * (GPS_RES > GATE_M).mean():.1f}% of fixes sit "
      f">{GATE_M:.0f} m from truth (the wild tail)")
print(f"Fix 1 - outlier gate: refuse a fix disagreeing with "
      f"dead reckoning by > {GATE_M:.0f} m (~2.8x p90, above "
      f"p95 fix error + the estimate's own ~10 m)")
print(f"Fix 2 - CoG baseline: heading only between accepted "
      f"fixes >= {COG_BASELINE_M:.0f} m apart (~3.3x p90), "
      f"turn over the leg < {COG_TURN_MAX:.0f} deg, gain "
      f"{COG_GAIN}")
print(f"Fix 3 - wheel scale, measured on the calibration "
      f"stretch (the rest of the session after the window; "
      f"graded window NOT used): truth {CAL_TRUTH_M:.0f} m, "
      f"wheels {CAL_WHEEL_M:.0f} m, scale {WHEEL_SCALE:.4f} "
      f"(the dataset's truth stands in for a measured course "
      f"- in-sample for the session, out-of-sample for the "
      f"window)")

est_b, perr_b, herr_b, fx_b, cf_b = run_before()
est_a, perr_a, herr_a, off, acc, ref, cf_a, rspan, rwild, \
    reacq = run_after()
sb = stats(perr_b, herr_b)
sa = stats(perr_a, herr_a)
REC = (804.08, 33.34, 9.02, 9.55, 172.1)
print(f"\nBEFORE (v1's mode B, re-run here): max {sb[0]:.2f} "
      f"m, mean {sb[1]:.2f} m, median {sb[2]:.2f} m, final "
      f"{sb[3]:.2f} m, heading max {sb[4]:.1f} deg; {fx_b} "
      f"fixes, {cf_b} CoG fires")
print(f"  recorded v1: max {REC[0]:.2f}, mean {REC[1]:.2f}, "
      f"median {REC[2]:.2f}, final {REC[3]:.2f}, heading "
      f"{REC[4]:.1f} - "
      f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
print(f"AFTER (the three fixes): max {sa[0]:.2f} m, mean "
      f"{sa[1]:.2f} m, median {sa[2]:.2f} m, final "
      f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
print(f"  fixes offered {off}, accepted {acc}, refused "
      f"{ref} (of the refused, {rwild} were in fact wild, "
      f">50 m from truth - grading-side knowledge; the gate "
      f"saw only the disagreement)")
if rspan:
    print(f"  refusals span t={min(rspan):.0f}-{max(rspan):.0f}"
          f" s; CoG fires {cf_a} (before: {cf_b})")
print(f"  re-acquisitions: {len(reacq)}"
      + (f", at t=" + ", ".join(f"{t:.0f}" for t in reacq)
         + " s" if reacq else " - the gate never re-opened"))
print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m | "
      f"mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
      f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} -> "
      f"{sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
      f"{sa[4]:.1f} deg")


def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(15, 7.5),
        gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(gy, gx, color="#148f77", lw=1.6,
            label="true path (NCLT ground truth)")
    ax.plot([p[1] for p in est_a], [p[0] for p in est_a],
            color="#1a5276", lw=1.2, linestyle="--",
            label="estimated path (v2: the three fixes)")
    ax.set_xlabel("East (m) - dataset ground-truth frame")
    ax.set_ylabel("North (m)")
    ax.set_aspect("equal")
    ax.legend(loc="best", fontsize=9)
    ax.set_title("Localization, real data v2: truth vs "
                 "estimate")
    mins = (grid - WINDOW[0]) / 60.0
    ax2.plot(mins, perr_b, color="#922b21", lw=1.2,
             label="Before - v1 mode B (no fixes)")
    ax2.plot(mins, perr_a, color="#1a5276", lw=1.2,
             label="After - outlier gate + CoG baseline + "
                   "wheel scale")
    ax2.axhline(1.0, color="black", lw=1, linestyle=":")
    ax2.annotate("the 1.0 m yard bar", (0.5, 1.6),
                 fontsize=9)
    ax2.set_xlabel("minutes into the window")
    ax2.set_ylabel("position error (m)")
    ax2.set_title("Error before / after the three fixes")
    ax2.legend(fontsize=9)
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE, "real-data-error-v2.png"))
