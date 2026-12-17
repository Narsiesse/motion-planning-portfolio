# LOCALIZATION - REAL DATA, v3b PHASE 2: RUNG 2 (THE
# FRESHNESS RULE) ON THE SECOND RECORDING.
#
# estimator_real_v3_phase2.py added the compass channel to
# this day and closed its heading wound (131.9 -> 22.0 deg)
# but the run still peaked at 156.31 m. The diagnosis
# (recorded in estimator_real_v3b.py's header) found the
# mechanism in the GPS loop: during this day's ~93 s row
# gap the loop kept offering - and blending, at gain 0.5 -
# the same stale row, parking the estimate on a position
# the receiver had reported before the gap while the
# vehicle drove ~100 m on. Fresh honest fixes then
# disagreed by ~140-157 m, were refused as liars, and the
# re-acquisition cap throttled the rescue for ~110 s.
#
# This build adds rung 2's one change - THE FRESHNESS
# RULE: a fix tick whose newest GPS row is the row already
# offered at the previous fix tick offers no fix at all
# (no blend, no gate test, no streak entry). Everything
# else is copied unchanged: v2's gates (GATE_M 25 m,
# REACQ_K 8 with the correction cap, CoG baseline 30 m /
# turn gate / gain 0.3, fix gain 0.5), v3's compass
# channel (gain 0.05 at the fix cadence, |B| calm band,
# offset and band fit on this day's held-out calibration
# stretch, fetched by data/fetch_v3_data.py), and the
# wheel scale by v2's identical procedure on the same
# stretch. The before column is v3 phase 2's run re-run
# in this file and checked against its recorded numbers.
import math
import os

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


def run_fixed(freshness=False):
    """Phase 2's fixed core + v3's compass channel;
    freshness=True adds rung 2's one change (a row is a
    witness once). The only difference between the two
    runs in this file."""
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
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times, \
        comp_acc, comp_ref, stale_skips


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v3b phase 2 - rung 2 (freshness) on the "
      f"second recording: NCLT {SESSION}, window "
      f"{WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, {N} ticks; truth "
      f"path {truth_len:.0f} m")
print(f"Compass calibration (held-out stretch, as v3): "
      f"offset {COMPASS_OFFSET:+.2f} deg, calm band "
      f"[{BMAG_LO:.4f}, {BMAG_HI:.4f}] G, calm-sample "
      f"median |err| "
      f"{np.median(np.abs(cal_resid_calm)):.2f} deg; wheel "
      f"scale {WHEEL_SCALE:.4f}")
_gaps = np.diff(tg_w)
print(f"Receiver gaps in the window: largest "
      f"{_gaps.max():.0f} s with no GPS rows at all "
      f"(at t={tg_w[int(np.argmax(_gaps))]:.0f} s)")

perr_b, herr_b, off_b, acc_b, ref_b, cf_b, rspan_b, \
    rwild_b, reacq_b, ca_b, cr_b, _ = run_fixed(False)
perr_a, herr_a, off, acc, ref, cf_a, rspan, rwild, reacq, \
    comp_acc, comp_ref, skips = run_fixed(True)
sb = stats(perr_b, herr_b)
sa = stats(perr_a, herr_a)
REC = (156.31, 26.06, 4.04, 72.20, 22.0)
print(f"\nBEFORE (v3 phase 2: compass, no freshness, "
      f"re-run here): max {sb[0]:.2f} m, mean {sb[1]:.2f} "
      f"m, median {sb[2]:.2f} m, final {sb[3]:.2f} m, "
      f"heading max {sb[4]:.1f} deg")
print(f"  recorded v3 phase 2: max {REC[0]:.2f}, mean "
      f"{REC[1]:.2f}, median {REC[2]:.2f}, final "
      f"{REC[3]:.2f}, heading {REC[4]:.1f} - "
      f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
print(f"AFTER (+ freshness rule): max {sa[0]:.2f} m, mean "
      f"{sa[1]:.2f} m, median {sa[2]:.2f} m, final "
      f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
print(f"  max error at t="
      f"{grid[int(np.argmax(perr_a))]:.0f} s; final is read "
      f"under v1's frozen-tail convention")
print(f"  fix ticks with no new row (no fix offered): "
      f"{skips}; GPS fixes offered {off}, accepted {acc}, "
      f"refused {ref} (wild among refused: {rwild}); CoG "
      f"fires {cf_a} (before: {cf_b}); re-acquisitions: "
      f"{len(reacq)}"
      + (f" at t=" + ", ".join(f"{t:.0f}" for t in reacq)
         + " s" if reacq else ""))
print(f"  compass corrections accepted {comp_acc}, refused "
      f"by the |B| gate {comp_ref}")
print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m | "
      f"mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
      f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} -> "
      f"{sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
      f"{sa[4]:.1f} deg")
print(f"\nACCEPTANCE (day 2): heading max <= 90 deg: "
      f"{'PASS' if sa[4] <= 90.0 else 'FAIL'} ({sa[4]:.1f}); "
      f"the 430 m collapse gone: "
      f"{'PASS' if sa[0] < 100.0 else 'FAIL'} (max "
      f"{sa[0]:.2f} m); median single-digit: "
      f"{'PASS' if sa[2] < 10.0 else 'FAIL'} ({sa[2]:.2f})")
