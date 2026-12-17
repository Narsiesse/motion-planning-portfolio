# LOCALIZATION - REAL DATA, v3c PHASE 2: THE FIX-STREAM
# INTEGRITY MONITOR ON THE SECOND RECORDING.
#
# This is the day the monitor exists for. v3b closed
# this day's heading wound (131.9 -> 22.0 deg) and, with
# the freshness rule, cut the outage collapse - but the
# run still peaked at 84.29 m, and the peak is a
# separate, named event: in the session's last minutes
# the receiver's reported position RAMPS away
# (residuals against truth grow 6 -> 91 m over ~30 s),
# each fix small enough to pass the 25 m gate while the
# stream itself migrates, and the recording ends
# mid-capture (GPS rows stop at t=1755 s), freezing the
# error where it stood. A gate that tests each fix
# alone cannot see a stream that walks - baby steps
# beat it, because no single step is big enough to
# refuse.
#
# THE MONITOR (one mechanism; the full plain-words
# account is in estimator_real_v3c.py's header): keep
# the last 10 accepted fixes' corrections - the little
# moves each fix applied to the estimate - and add
# them up as arrows. If their net pull reaches
# 42.93 m, the stream has been dragging the estimate
# one way harder than honest fixes on held-out data
# ever did: declare the stream WALKING, stop blending
# GPS (dead reckoning on wheels/gyro/compass carries
# on), and trust the stream again only after 8 offered
# fixes in a row land back inside the 25 m gate.
# Constants derived from the two held-out calibration
# stretches ONLY (v3c-monitor-derivation.py): window
# 10 fix ticks = the candidate with the lowest worst
# honest net pull (21.46 m); threshold = twice that;
# release count = REACQ_K's 8. The consistency test
# was refuted by the derivation (honest consistency
# reaches 0.92-1.00 - this vehicle's dead reckoning
# drifts systematically, so honest corrections point
# one way for minutes) and gates nothing; it is
# logged at declare time for the record.
#
# THIS RUNG'S AIM on this day: (a) the ramp peak
# (84.29 m) cut materially, and the declare shown to
# land on the ramp event. The acceptance test itself
# already passed under v3b and is not redefined.
# Everything else is copied unchanged from
# estimator_real_v3b_phase2.py: v2's gates (GATE_M
# 25 m, REACQ_K 8 with the correction cap, CoG
# baseline 30 m / turn gate / gain 0.3, fix gain 0.5),
# v3's compass channel (gain 0.05 at the fix cadence,
# |B| calm band, offset and band fit on this day's
# held-out calibration stretch), the freshness rule,
# and the wheel scale by v2's identical procedure.
# The before column is v3b phase 2 re-run in this file
# (freshness on, monitor off) and checked against its
# recorded numbers.
import math
import os
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SESSION = "2013-02-23"
WIN_DIR = os.path.join(DATA, f"session_{SESSION}", "window")
CAL_DIR = os.path.join(DATA, f"session_{SESSION}", "calib")

# v5's gain structure, unchanged
GPS_EVERY = 25
GPS_GAIN = 0.5
COG_GAIN = 0.3
DT = 0.1
WINDOW = (120.0, 1920.0)

# THE FIXES - FROZEN, copied unchanged from v2
GATE_M = 25.0
REACQ_K = 8
COG_BASELINE_M = 30.0
COG_TURN_MAX = 5.0

# v3's knob and band - unchanged
COMPASS_GAIN = 0.05
MAG_BAND_FRAC = 0.10

# v3c's monitor - derived from the calibration
# stretches only (v3c-monitor-derivation.py)
FIX_DT = GPS_EVERY * DT   # 2.5 s between fix ticks
MON_W = 10                # corrections in the window
MON_PULL_M = 42.93        # net-pull declare threshold
MON_RELEASE_K = 8         # agreeing fixes to release


def wrap(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def wrap_arr(a):
    return (a + 180.0) % 360.0 - 180.0


def circ_mean_deg(a):
    r = np.radians(a)
    return float(np.degrees(np.arctan2(np.sin(r).mean(),
                                       np.cos(r).mean())))


def load(name, folder):
    return np.loadtxt(os.path.join(folder, name), delimiter=",")


def compass_heading(mx, my, mz, ax, ay, az):
    """Tilt-compensated magnetic heading - verbatim from
    estimator_real_v3.py."""
    gx_, gy_, gz_ = -ax, -ay, -az
    roll = np.arctan2(gy_, gz_)
    pitch = np.arctan2(-gx_, np.sqrt(gy_**2 + gz_**2))
    xh = (mx * np.cos(pitch)
          + my * np.sin(pitch) * np.sin(roll)
          + mz * np.sin(pitch) * np.cos(roll))
    yh = my * np.cos(roll) - mz * np.sin(roll)
    return np.degrees(np.arctan2(-yh, xh))


# ---------- the window streams - v1's loading, verbatim
gt = load(f"groundtruth_{SESSION}.csv", WIN_DIR)
T0 = gt[0, 0]
tgt = (gt[:, 0] - T0) / 1e6
TX, TY = gt[:, 1], gt[:, 2]
TYAW = gt[:, 6]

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
rate = ms[:, 9]
cum_g = np.concatenate(
    ([0.0], np.cumsum(0.5 * (rate[1:] + rate[:-1])
                      * np.diff(tm))))
gyro_at = np.interp(grid, tm, cum_g)
STEP_DH = np.degrees(np.diff(gyro_at))

MAG_G = np.column_stack(
    [np.interp(grid, tm, ms[:, k]) for k in (1, 2, 3)])
ACC_G = np.column_stack(
    [np.interp(grid, tm, ms[:, k]) for k in (4, 5, 6)])
COMPASS_RAW = compass_heading(
    MAG_G[:, 0], MAG_G[:, 1], MAG_G[:, 2],
    ACC_G[:, 0], ACC_G[:, 1], ACC_G[:, 2])
BMAG_G = np.sqrt((MAG_G**2).sum(axis=1))

gps = load("gps.csv", WIN_DIR)
tg = (gps[:, 0] - T0) / 1e6
lat, lon = gps[:, 3], gps[:, 4]
R_EARTH = 6400000.0
raw_e = R_EARTH * np.cos(lat[0]) * np.sin(lon - lon[0])
raw_n = R_EARTH * np.sin(lat - lat[0])
in_win = (tg >= WINDOW[0]) & (tg <= WINDOW[1])
tg_w = tg[in_win]
P = np.column_stack([raw_n[in_win], raw_e[in_win]])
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

# ---------- the wheel scale, identical procedure to v2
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

# ---------- v3's compass calibration, same stretch
cms = load("ms25.csv", CAL_DIR)
ctm = (cms[:, 0] - CT0) / 1e6
cmkeep = (ctm >= 2.0) & (ctm <= ct[ckeep][-1])
cms, ctm = cms[cmkeep], ctm[cmkeep]
_dec = np.arange(0, len(cms), 5)
cms, ctm = cms[_dec], ctm[_dec]
cal_truth_yaw = np.degrees(np.interp(
    ctm, ct[ckeep], np.unwrap(cgt[ckeep, 6])))
cal_compass = compass_heading(
    cms[:, 1], cms[:, 2], cms[:, 3],
    cms[:, 4], cms[:, 5], cms[:, 6])
cal_bmag = np.sqrt((cms[:, 1:4]**2).sum(axis=1))
BMAG_MED = float(np.median(cal_bmag))
BMAG_LO = BMAG_MED * (1.0 - MAG_BAND_FRAC)
BMAG_HI = BMAG_MED * (1.0 + MAG_BAND_FRAC)
cal_calm = (cal_bmag >= BMAG_LO) & (cal_bmag <= BMAG_HI)
COMPASS_OFFSET = circ_mean_deg(
    wrap_arr(cal_truth_yaw - cal_compass)[cal_calm])
cal_resid = wrap_arr(
    cal_truth_yaw - (cal_compass + COMPASS_OFFSET))
cal_resid_calm = cal_resid[cal_calm]

# ---------- the ramp marker (reporting only): the last
# sustained crossing of a 10 m fix residual - from here
# to the end of the rows the stream never comes back.
_late = np.where(tg_w >= 1500.0)[0]
RAMP_ONSET = None
for _i in _late:
    if np.all(GPS_RES[_i:] > 10.0):
        RAMP_ONSET = float(tg_w[_i])
        break
LAST_ROW_T = float(tg_w[-1])


def run_fixed(freshness=True, monitor=False):
    """v3b phase 2's core (compass + freshness);
    monitor=True adds v3c's one change, the fix-stream
    integrity monitor. With monitor=False this is v3b
    phase 2, checked against its recorded numbers."""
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
    comp_acc = comp_ref = 0
    stale_skips = 0
    last_gi = -1
    gi = 0
    # the monitor's state
    mon_dq = deque()
    walking = False
    agree_run = 0
    mon_log = []
    held = 0

    def apply_compass(eh, tick):
        nonlocal comp_acc, comp_ref
        if BMAG_LO <= BMAG_G[tick] <= BMAG_HI:
            comp_acc += 1
            return eh + COMPASS_GAIN * wrap(
                COMPASS_RAW[tick] + COMPASS_OFFSET - eh)
        comp_ref += 1
        return eh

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
            if freshness and gi == last_gi:
                stale_skips += 1
                eh = apply_compass(eh, i + 1)
                perr.append(math.hypot(ex - gx[i + 1],
                                       ey - gy[i + 1]))
                herr.append(abs(wrap(eh - gyaw[i + 1])))
                continue
            last_gi = gi
            fx, fy = GPS_XY[gi]
            if monitor and walking:
                # the stream is distrusted: this fix is
                # not blended, not gate-streaked - it is
                # only evidence for the release test
                if math.hypot(fx - ex, fy - ey) <= GATE_M:
                    agree_run += 1
                else:
                    agree_run = 0
                if agree_run >= MON_RELEASE_K:
                    walking = False
                    agree_run = 0
                    mon_dq.clear()
                    mon_log.append(("RELEASE", t_now,
                                    None, None))
                    # fall through: this fix is processed
                    # normally below
                else:
                    held += 1
                    eh = apply_compass(eh, i + 1)
                    perr.append(math.hypot(ex - gx[i + 1],
                                           ey - gy[i + 1]))
                    herr.append(abs(wrap(eh - gyaw[i + 1])))
                    continue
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
                        if monitor:
                            # a re-acquisition jump is not
                            # a correction, and the stream
                            # was just re-vetted: the
                            # monitor starts a fresh window
                            mon_dq.clear()
                eh = apply_compass(eh, i + 1)
                perr.append(math.hypot(ex - gx[i + 1],
                                       ey - gy[i + 1]))
                herr.append(abs(wrap(eh - gyaw[i + 1])))
                continue
            accepted += 1
            streak = []
            dist_since_acc = 0.0
            cx = GPS_GAIN * (fx - ex)
            cy = GPS_GAIN * (fy - ey)
            ex = ex + cx
            ey = ey + cy
            if monitor:
                mon_dq.append((t_now, cx, cy))
                while mon_dq and mon_dq[0][0] < \
                        t_now - 3 * MON_W * FIX_DT:
                    mon_dq.popleft()
                while len(mon_dq) > MON_W:
                    mon_dq.popleft()
                if len(mon_dq) == MON_W:
                    sx = sum(c[1] for c in mon_dq)
                    sy = sum(c[2] for c in mon_dq)
                    pull = math.hypot(sx, sy)
                    if pull >= MON_PULL_M:
                        mtot = sum(math.hypot(c[1], c[2])
                                   for c in mon_dq)
                        walking = True
                        agree_run = 0
                        mon_log.append(
                            ("DECLARE", t_now, pull,
                             pull / mtot if mtot > 0 else 0.0))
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
            eh = apply_compass(eh, i + 1)
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times, \
        comp_acc, comp_ref, stale_skips, mon_log, held


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v3c phase 2 - the fix-stream monitor "
      f"on the second recording: NCLT {SESSION}, window "
      f"{WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, {N} ticks; truth "
      f"path {truth_len:.0f} m")
print(f"Compass calibration (held-out stretch, as v3): "
      f"offset {COMPASS_OFFSET:+.2f} deg, calm band "
      f"[{BMAG_LO:.4f}, {BMAG_HI:.4f}] G, calm-sample "
      f"median |err| "
      f"{np.median(np.abs(cal_resid_calm)):.2f} deg; wheel "
      f"scale {WHEEL_SCALE:.4f}")
print(f"Monitor constants (calibration stretches only, "
      f"v3c-monitor-derivation.py): window {MON_W} fix "
      f"ticks ({MON_W * FIX_DT:.0f} s), net-pull threshold "
      f"{MON_PULL_M:.2f} m, release after {MON_RELEASE_K} "
      f"consecutive agreeing fixes")
_gaps = np.diff(tg_w)
print(f"Receiver gaps in the window: largest "
      f"{_gaps.max():.0f} s with no GPS rows at all "
      f"(at t={tg_w[int(np.argmax(_gaps))]:.0f} s); GPS "
      f"rows end at t={LAST_ROW_T:.0f} s; the end-of-"
      f"window ramp (fix residuals never back under "
      f"10 m) begins at t="
      f"{RAMP_ONSET:.0f} s" if RAMP_ONSET is not None else
      "no sustained late ramp found")

perr_b, herr_b, off_b, acc_b, ref_b, cf_b, rspan_b, \
    rwild_b, reacq_b, ca_b, cr_b, _, _, _ = run_fixed(
        freshness=True, monitor=False)
perr_a, herr_a, off, acc, ref, cf_a, rspan, rwild, reacq, \
    comp_acc, comp_ref, skips, mon_log, held = run_fixed(
        freshness=True, monitor=True)
sb = stats(perr_b, herr_b)
sa = stats(perr_a, herr_a)
REC = (84.29, 15.72, 3.87, 81.94, 22.0)
print(f"\nBEFORE (v3b phase 2: freshness, no monitor, "
      f"re-run here): max {sb[0]:.2f} m, mean {sb[1]:.2f} "
      f"m, median {sb[2]:.2f} m, final {sb[3]:.2f} m, "
      f"heading max {sb[4]:.1f} deg")
print(f"  recorded v3b phase 2: max {REC[0]:.2f}, mean "
      f"{REC[1]:.2f}, median {REC[2]:.2f}, final "
      f"{REC[3]:.2f}, heading {REC[4]:.1f} - "
      f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
print(f"AFTER (+ stream monitor): max {sa[0]:.2f} m, mean "
      f"{sa[1]:.2f} m, median {sa[2]:.2f} m, final "
      f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
print(f"  max error at t="
      f"{grid[int(np.argmax(perr_a))]:.0f} s (before: t="
      f"{grid[int(np.argmax(perr_b))]:.0f} s); final is "
      f"read under v1's frozen-tail convention")
print(f"  fix ticks with no new row (no fix offered): "
      f"{skips}; GPS fixes offered {off}, accepted {acc}, "
      f"refused {ref} (wild among refused: {rwild}), held "
      f"while the stream was distrusted: {held}; CoG "
      f"fires {cf_a} (before: {cf_b}); re-acquisitions: "
      f"{len(reacq)}"
      + (f" at t=" + ", ".join(f"{t:.0f}" for t in reacq)
         + " s" if reacq else ""))
print(f"  compass corrections accepted {comp_acc}, refused "
      f"by the |B| gate {comp_ref}")
declares = [e for e in mon_log if e[0] == "DECLARE"]
if mon_log:
    print(f"  monitor log ({len(mon_log)} events):")
    for kind, t, pull, r in mon_log:
        if kind == "DECLARE":
            print(f"    DECLARE WALKING at t={t:.0f} s - "
                  f"net pull {pull:.2f} m over the last "
                  f"{MON_W} corrections (consistency "
                  f"{r:.2f}, logged not gated)")
        else:
            print(f"    RELEASE at t={t:.0f} s - "
                  f"{MON_RELEASE_K} consecutive fixes back "
                  f"inside the gate")
else:
    print(f"  monitor log: no events - the stream was "
          f"never declared walking")
print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m | "
      f"mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
      f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} -> "
      f"{sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
      f"{sa[4]:.1f} deg")
cut_ok = sa[0] <= 0.75 * sb[0]
land_ok = any(RAMP_ONSET is not None
              and RAMP_ONSET - 30.0 <= t <= LAST_ROW_T + 1.0
              for _, t, _, _ in declares)
print(f"\nRUNG AIM (a), day 2 - the ramp: peak cut "
      f"materially (after <= 75% of before): "
      f"{'PASS' if cut_ok else 'FAIL'} ({sb[0]:.2f} -> "
      f"{sa[0]:.2f} m); a declare lands on the ramp event "
      f"(ramp onset t={RAMP_ONSET:.0f} s, rows end "
      f"t={LAST_ROW_T:.0f} s, 30 s early tolerance for the "
      f"ramp's sub-10 m first steps): "
      f"{'PASS' if land_ok else 'FAIL'}"
      + (f" (declare at t="
         f"{declares[0][1]:.0f} s)" if declares else
         " (no declare)"))
print(f"ACCEPTANCE (unchanged, v3b's test): heading max "
      f"<= 90 deg: {'PASS' if sa[4] <= 90.0 else 'FAIL'} "
      f"({sa[4]:.1f}); the 430 m collapse gone: "
      f"{'PASS' if sa[0] < 100.0 else 'FAIL'} (max "
      f"{sa[0]:.2f} m); median single-digit: "
      f"{'PASS' if sa[2] < 10.0 else 'FAIL'} ({sa[2]:.2f})")


def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 6.5))
    mins = (grid - WINDOW[0]) / 60.0
    ax.plot(mins, perr_b, color="#922b21", lw=1.2,
            label="Before - v3b (freshness, no monitor)")
    ax.plot(mins, perr_a, color="#1a5276", lw=1.2,
            label="After - v3c (+ fix-stream monitor)")
    if RAMP_ONSET is not None:
        ax.axvline((RAMP_ONSET - WINDOW[0]) / 60.0,
                   color="#7d6608", lw=1, linestyle="--")
        ax.annotate("the ramp begins\n(fix residuals pass "
                    "10 m\nand never come back)",
                    ((RAMP_ONSET - WINDOW[0]) / 60.0 - 0.25,
                     62), fontsize=8.5, color="#7d6608",
                    ha="right")
    for kind, t, pull, r in mon_log:
        if kind == "DECLARE":
            ax.axvline((t - WINDOW[0]) / 60.0,
                       color="#1a5276", lw=1.2, linestyle=":")
            ax.annotate(f"monitor declares the\nstream "
                        f"WALKING (t={t:.0f} s)",
                        ((t - WINDOW[0]) / 60.0, 44),
                        fontsize=8.5, color="#1a5276")
    ax.axvline((LAST_ROW_T - WINDOW[0]) / 60.0,
               color="black", lw=1, linestyle="--")
    ax.annotate("GPS rows stop\n(recording ends "
                "mid-walk)", ((LAST_ROW_T - WINDOW[0]) / 60.0
                               - 0.25, 20), fontsize=8.5,
                ha="right")
    ax.set_xlabel("minutes into the window")
    ax.set_ylabel("position error (m)")
    ax.set_title("Localization, real data v3c (day 2): "
                 "the monitor cuts the ramp")
    ax.legend(fontsize=9, loc="upper left")
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE, "real-data-error-v3c.png"))
