# LOCALIZATION - THE REAL-DATA RUN, v3c: THE FIX-STREAM
# INTEGRITY MONITOR.
#
# WHAT v3b LEFT OPEN. The acceptance test passed on
# both days, but day 2's biggest remaining number -
# 84.29 m - comes from a receiver that RAMPS: in the
# session's last minutes its reported position walks
# away slowly (residuals 6 -> 91 m over ~30 s), each
# single fix small enough to pass the 25 m gate while
# the stream itself migrates, and the recording ends
# mid-walk. A gate that tests each fix alone cannot
# see a stream that walks: baby steps beat it, because
# no single step is big enough to refuse. This rung
# judges the STREAM, not the fix.
#
# THE MONITOR, IN PLAIN WORDS. Every accepted fix
# moves ("corrects") the estimate a little. The monitor
# remembers the last MON_W = 10 corrections (25 s of
# fixes) and adds them up as arrows: if they mostly
# cancel, the fixes were nudging a wandering estimate
# back and forth - honest work. If they add up to one
# big arrow - a NET PULL of MON_PULL_M = 42.93 m or
# more - the stream has been dragging the estimate in
# one direction, fix after fix, harder than honest
# fixes on held-out data ever did. The monitor then
# declares the stream WALKING: GPS fixes stop being
# blended (the estimator dead-reckons on wheels, gyro
# and the compass, which keeps working throughout),
# until MON_RELEASE_K = 8 offered fixes in a row land
# within the ordinary 25 m gate of the dead-reckoned
# estimate - the stream has come back and stayed back.
# Only then is it trusted again. Every declare and
# release is logged with its time.
#
# WHERE THE CONSTANTS COME FROM (the derivation is
# v3c-monitor-derivation.py; it touches ONLY the two
# held-out calibration stretches, never these graded
# windows):
# - MON_W = 10 fix ticks: of the candidate windows
#   {4, 6, 8, 10, 12, 16, 20}, the one whose worst
#   honest net pull on the pooled stretches was the
#   lowest (21.46 m) - the tightest honest bound, so
#   the lowest defensible threshold.
# - MON_PULL_M = 42.93 m: twice that worst honest
#   pull. ("Honest" on held-out data = the fix was
#   actually within 25 m of the truth; windows mixing
#   in a dishonest fix do not count.)
# - MON_RELEASE_K = 8: REACQ_K's count - the number of
#   consistent witnesses the re-acquisition rule
#   already demands before trusting a stream again.
#   Checked on the stretches: after every refusal
#   episode on day 1's stretch, 8 consecutive
#   agreements completed within 8 ticks.
# - One planned test was REFUTED by the derivation and
#   is not used: consistency (do the corrections point
#   one way?) reaches 0.92-1.00 on honest held-out
#   data, because this vehicle's dead reckoning drifts
#   systematically and honest fixes keep correcting
#   the same way for minutes. One-directional
#   corrections are honest operation here, not a
#   walk's signature - so consistency gates nothing
#   and is only logged at declare time. The
#   derivation also found the stretches carry
#   bad-stream episodes of their own, up to full
#   CAPTURE of the estimate (see the derivation
#   header); the constants are therefore fit to the
#   stretches' honest-class corrections only.
#
# THIS RUNG'S AIM (the acceptance test already passed
# under v3b and is not redefined): (a) on day 2
# (estimator_real_v3c_phase2.py), cut the ramp peak
# materially, with the declare landing on the ramp
# event; (b) HERE on day 1, NO regression - the
# monitor must not false-fire on honest stretches,
# and must not mistake the wild burst (sudden jumps,
# already refused by the gate, so they never become
# corrections) for a walk.
#
# Everything else is v3b, unchanged: the freshness
# rule, the compass channel (gain 0.05 at the fix
# cadence, |B| calm band, offset and band fit on the
# held-out calibration stretch), GATE_M = 25 m,
# REACQ_K = 8 with the correction cap, CoG baseline
# 30 m / turn gate / gain 0.3, fix gain 0.5, and the
# wheel scale by v2's procedure. The before column is
# v3b re-run in this file (freshness on, monitor off)
# and checked against v3b's recorded numbers. Two
# monitor bookkeeping rules, stated once: a
# re-acquisition jump is not a correction (the stream
# was just re-vetted by the cluster test), and it
# clears the monitor's window; a fix held while
# WALKING is neither accepted nor refused in the
# counts - it is counted as held. This build does not
# displace v5.
import math
import os
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# v5's gain structure, unchanged
GPS_EVERY = 25        # ticks between fixes
GPS_GAIN = 0.5
COG_GAIN = 0.3
DT = 0.1              # s per tick (10 Hz grid)
WINDOW = (120.0, 1920.0)   # s, v1's convention, unchanged

# v2's fixes - frozen constants, unchanged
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


def load(name, folder=DATA):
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


# ---------- the window streams - v2/v3 loading, verbatim
gt = load("groundtruth_2013-04-05.csv")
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

gps = load("gps.csv")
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

# ---------- the wheel scale, off-window (v2's procedure)
CAL = os.path.join(DATA, "calib_2013-04-05")
cgt = load("groundtruth_2013-04-05.csv", CAL)
CT0 = cgt[0, 0]
ct = (cgt[:, 0] - CT0) / 1e6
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

# ---------- v3's compass calibration, same stretch
cms = load("ms25.csv", CAL)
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


def run_core(freshness=True, monitor=False):
    """v3b's estimator (v2's armour + the compass
    channel + the freshness rule). monitor=True adds
    v3c's one change: the fix-stream integrity monitor.
    With monitor=False this is v3b, and the main block
    checks it against v3b's recorded numbers."""
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    est = [(ex, ey)]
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
                # no new measurement since the last offer:
                # a row is a witness once
                stale_skips += 1
                eh = apply_compass(eh, i + 1)
                est.append((ex, ey))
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
                    est.append((ex, ey))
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
                est.append((ex, ey))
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
        est.append((ex, ey))
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return est, perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times, \
        comp_acc, comp_ref, stale_skips, mon_log, held


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v3c - the fix-stream monitor: NCLT "
      f"2013-04-05, window {WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, "
      f"{N} ticks; truth path {truth_len:.0f} m")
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

est_b, perr_b, herr_b, off_b, acc_b, ref_b, cf_b, rspan_b, \
    rwild_b, reacq_b, ca_b, cr_b, _, _, _ = run_core(
        freshness=True, monitor=False)
est_a, perr_a, herr_a, off, acc, ref, cf_a, rspan, rwild, \
    reacq, comp_acc, comp_ref, skips, mon_log, held = \
    run_core(freshness=True, monitor=True)
sb = stats(perr_b, herr_b)
sa = stats(perr_a, herr_a)
REC = (21.84, 4.75, 3.46, 9.30, 16.6)
print(f"\nBEFORE (v3b: freshness, no monitor, re-run "
      f"here): max {sb[0]:.2f} m, mean {sb[1]:.2f} m, "
      f"median {sb[2]:.2f} m, final {sb[3]:.2f} m, heading "
      f"max {sb[4]:.1f} deg")
print(f"  recorded v3b: max {REC[0]:.2f}, mean {REC[1]:.2f}, "
      f"median {REC[2]:.2f}, final {REC[3]:.2f}, heading "
      f"{REC[4]:.1f} - "
      f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
print(f"AFTER (+ stream monitor): max {sa[0]:.2f} m, mean "
      f"{sa[1]:.2f} m, median {sa[2]:.2f} m, final "
      f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
print(f"  fix ticks with no new row (no fix offered): "
      f"{skips}; GPS fixes offered {off}, accepted {acc}, "
      f"refused {ref} (wild among refused: {rwild}), held "
      f"while the stream was distrusted: {held}; CoG fires "
      f"{cf_a} (before: {cf_b}); re-acquisitions: "
      f"{len(reacq)}")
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
near = (abs(sa[0] - sb[0]) <= 0.5
        and abs(sa[2] - sb[2]) <= 0.5
        and abs(sa[4] - sb[4]) <= 0.5)
print(f"\nRUNG AIM (b), day 1 - no regression: monitor "
      f"false-fires: {len(declares)} "
      f"({'NONE - PASS' if not declares else 'FAIL - the monitor fired on day 1'}); "
      f"max/median/heading at or near v3b (within 0.5): "
      f"{'PASS' if near else 'FAIL'} (max "
      f"{sa[0]:.2f} vs {sb[0]:.2f}, median {sa[2]:.2f} vs "
      f"{sb[2]:.2f}, heading {sa[4]:.1f} vs {sb[4]:.1f})")
print(f"ACCEPTANCE (unchanged, v3b's test): heading max "
      f"<= 90 deg: {'PASS' if sa[4] <= 90.0 else 'FAIL'} "
      f"({sa[4]:.1f}); position max <= ~58 m: "
      f"{'PASS' if sa[0] <= 58.0 else 'FAIL'} ({sa[0]:.2f}); "
      f"median single-digit: "
      f"{'PASS' if sa[2] < 10.0 else 'FAIL'} ({sa[2]:.2f})")
