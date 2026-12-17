# LOCALIZATION - THE REAL-DATA RUN, v3b: THE FRESHNESS
# RULE (rung 2 of the v3 ladder).
#
# Rung 1 (estimator_real_v3.py) added the compass heading
# channel and closed the heading wound on both days
# (180 -> 16.6 deg here; 131.9 -> 22.0 deg on day 2). But
# day 2 still failed the acceptance test: max 156.31 m.
# The diagnosis was run before this rung was chosen, and
# it cleared the heading: at the peak tick the heading
# error was 5.8 deg. The evidenced mechanism is in the
# GPS loop itself:
#
#   When the receiver's rows stop arriving, the loop's
#   row pointer stops advancing - and the loop goes on
#   OFFERING THE SAME ROW at every fix tick. On day 2 the
#   receiver's position stepped ~57 m and its rows then
#   paused for ~93 s; the stale row, still within the
#   25 m gate of the estimate, was blended at gain 0.5
#   roughly 37 times. One measurement consumed 37 times
#   is not 37 witnesses - it is an anchor. The estimate
#   sat parked on the stale position while the vehicle
#   drove ~100 m away (error 71 -> 125 m across the gap,
#   disagreements a placid ~6 m). When fresh, honest
#   fixes resumed, they disagreed with the parked
#   estimate by ~140-157 m, the gate refused the truth,
#   and the re-acquisition cap throttled the rescue for
#   another ~110 s. The peak, 156.31 m, is the moment
#   just before that rescue landed (it landed at 1.2 m).
#
# RUNG 2 IS ONE CHANGE - THE FRESHNESS RULE: a GPS row is
# a witness once. At a fix tick, if the newest row is the
# same row that was offered at the previous fix tick,
# there is no fix this tick: no blend, no gate test, no
# streak entry. (The compass correction at that tick is
# unaffected - it is a live channel.) During a row gap
# the estimator then dead-reckons, heading held by the
# compass, instead of anchoring to a measurement that
# stopped being true when the rows stopped.
#
# Everything else is v3, unchanged: the compass channel
# (gain 0.05 at the fix cadence, |B| calm band, offset and
# band fit on the same held-out calibration stretch),
# GATE_M = 25 m, REACQ_K = 8 with the correction cap, CoG
# baseline 30 m / turn gate / gain 0.3, fix gain 0.5, and
# the wheel scale by v2's procedure. The before column is
# v3 re-run in this file and checked against v3's recorded
# numbers. This build does not displace v5.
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

# v2's fixes - frozen constants, unchanged
GATE_M = 25.0
REACQ_K = 8
COG_BASELINE_M = 30.0
COG_TURN_MAX = 5.0

# v3's knob and band - unchanged
COMPASS_GAIN = 0.05
MAG_BAND_FRAC = 0.10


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


def run_core(freshness=False):
    """v3's estimator (v2's armour + the compass channel).
    freshness=True adds rung 2's one change: a fix tick
    whose newest GPS row is the row already offered at the
    previous fix tick offers no fix at all."""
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
                eh = apply_compass(eh, i + 1)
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
            eh = apply_compass(eh, i + 1)
        est.append((ex, ey))
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return est, perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times, \
        comp_acc, comp_ref, stale_skips


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v3b - rung 2, the freshness rule: NCLT "
      f"2013-04-05, window {WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, "
      f"{N} ticks; truth path {truth_len:.0f} m")
print(f"Compass calibration (held-out stretch, as v3): "
      f"offset {COMPASS_OFFSET:+.2f} deg, calm band "
      f"[{BMAG_LO:.4f}, {BMAG_HI:.4f}] G, calm-sample "
      f"median |err| "
      f"{np.median(np.abs(cal_resid_calm)):.2f} deg; wheel "
      f"scale {WHEEL_SCALE:.4f}")

est_b, perr_b, herr_b, off_b, acc_b, ref_b, cf_b, rspan_b, \
    rwild_b, reacq_b, ca_b, cr_b, _ = run_core(freshness=False)
est_a, perr_a, herr_a, off, acc, ref, cf_a, rspan, rwild, \
    reacq, comp_acc, comp_ref, skips = run_core(freshness=True)
sb = stats(perr_b, herr_b)
sa = stats(perr_a, herr_a)
REC = (21.84, 4.76, 3.46, 9.55, 16.6)
print(f"\nBEFORE (v3: compass, no freshness, re-run here): "
      f"max {sb[0]:.2f} m, mean {sb[1]:.2f} m, median "
      f"{sb[2]:.2f} m, final {sb[3]:.2f} m, heading max "
      f"{sb[4]:.1f} deg")
print(f"  recorded v3: max {REC[0]:.2f}, mean {REC[1]:.2f}, "
      f"median {REC[2]:.2f}, final {REC[3]:.2f}, heading "
      f"{REC[4]:.1f} - "
      f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
print(f"AFTER (+ freshness rule): max {sa[0]:.2f} m, mean "
      f"{sa[1]:.2f} m, median {sa[2]:.2f} m, final "
      f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
print(f"  fix ticks with no new row (no fix offered): "
      f"{skips}; GPS fixes offered {off}, accepted {acc}, "
      f"refused {ref} (wild among refused: {rwild}); CoG "
      f"fires {cf_a} (before: {cf_b}); re-acquisitions: "
      f"{len(reacq)}")
print(f"  compass corrections accepted {comp_acc}, refused "
      f"by the |B| gate {comp_ref}")
print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m | "
      f"mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
      f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} -> "
      f"{sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
      f"{sa[4]:.1f} deg")
print(f"\nACCEPTANCE (day 1): heading max <= 90 deg: "
      f"{'PASS' if sa[4] <= 90.0 else 'FAIL'} ({sa[4]:.1f}); "
      f"position max <= ~58 m: "
      f"{'PASS' if sa[0] <= 58.0 else 'FAIL'} ({sa[0]:.2f}); "
      f"median single-digit: "
      f"{'PASS' if sa[2] < 10.0 else 'FAIL'} ({sa[2]:.2f})")
