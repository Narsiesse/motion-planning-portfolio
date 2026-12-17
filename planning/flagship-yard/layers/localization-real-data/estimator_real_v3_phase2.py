# LOCALIZATION - REAL DATA, v3 PHASE 2: THE FIXED
# ESTIMATOR PLUS THE COMPASS CHANNEL, GATES UNCHANGED, ON
# THE SECOND RECORDING.
#
# estimator_real_phase2.py ran v2's fixed estimator on
# NCLT 2013-02-23 and the day collected the heading bill:
# a 93 s GPS outage followed by minutes of biased fixes,
# arriving when the unhealed heading had drifted past
# 90 deg - max 430.23 m, heading max 131.9 deg. This build
# runs THE SAME estimator plus v3's one new channel on the
# same day: the tilt-compensated compass heading from the
# IMU columns every earlier build left unread, blended
# slowly (COMPASS_GAIN = 0.05 at the 2.5 s fix cadence,
# offered whatever the GPS outcome) and gated by the
# magnetic calm band, exactly as in estimator_real_v3.py.
#
# Frozen, copied unchanged from v2/phase 2: GATE_M,
# REACQ_K, COG_BASELINE_M, the turn gate, both gains.
# Re-measured on this day by the identical procedures, as
# calibrations are: the frame alignment (plumbing), the
# WHEEL SCALE on the post-window stretch, and - new in v3 -
# the compass OFFSET and calm band on THE SAME stretch
# (the IMU rows for it are fetched by
# data/fetch_v3_data.py). The graded window is used for
# none of them. The before column is phase 2's fixed
# estimator re-run in this file and checked against its
# recorded numbers.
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

# v3's one new knob, and its gate band - copied unchanged
# from estimator_real_v3.py
COMPASS_GAIN = 0.05      # per accepted compass correction
                         # at the fix cadence (2.5 s)
MAG_BAND_FRAC = 0.10     # calm band: calibration median
                         # |B| +- this fraction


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
    """Tilt-compensated magnetic heading, degrees clockwise
    from north - the same function as estimator_real_v3.py,
    verbatim."""
    gx_, gy_, gz_ = -ax, -ay, -az
    roll = np.arctan2(gy_, gz_)
    pitch = np.arctan2(-gx_, np.sqrt(gy_**2 + gz_**2))
    xh = (mx * np.cos(pitch)
          + my * np.sin(pitch) * np.sin(roll)
          + mz * np.sin(pitch) * np.cos(roll))
    yh = my * np.cos(roll) - mz * np.sin(roll)
    return np.degrees(np.arctan2(-yh, xh))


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

# v3: ALL TEN COLUMNS - the compass channel on the tick grid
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

# ---------- v3's calibration, on THE SAME stretch (truth +
# IMU from the calibration files). Nothing here touches
# the window.
cms = load("ms25.csv", CAL_DIR)
ctm = (cms[:, 0] - CT0) / 1e6
cmkeep = (ctm >= 2.0) & (ctm <= ct[ckeep][-1])
cms, ctm = cms[cmkeep], ctm[cmkeep]
_dec = np.arange(0, len(cms), 5)      # ~10 Hz, as graded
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
_hu = np.unwrap(np.radians(cal_compass + COMPASS_OFFSET))
_tu = np.unwrap(np.radians(cal_truth_yaw))
_step = int(round(10.0 / np.median(np.diff(ctm))))
_ch_c = np.degrees(np.diff(_hu[::_step]))[:len(_hu) // _step]
_ch_t = np.degrees(np.diff(_tu[::_step]))[:len(_tu) // _step]
_k = min(len(_ch_c), len(_ch_t))
COMPASS_CORR = float(np.corrcoef(_ch_c[:_k], _ch_t[:_k])[0, 1])
COMPASS_SLOPE = float(np.polyfit(_ch_t[:_k], _ch_c[:_k], 1)[0])
COMPASS_WIRED = (COMPASS_CORR > 0.9
                 and abs(COMPASS_SLOPE - 1.0) < 0.25
                 and np.median(np.abs(cal_resid_calm)) < 15.0)


def run_fixed(compass=False):
    """Phase 2's fixed core, unchanged (v2's gates verbatim);
    with compass=True, v3's channel added - the only
    difference between the two runs in this file."""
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
                if compass:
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
            if compass:
                eh = apply_compass(eh, i + 1)
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
        herr.append(abs(wrap(eh - gyaw[i + 1])))
    return perr, herr, offered, accepted, refused, \
        cog_fires, refused_span, refused_wild, reacq_times, \
        comp_acc, comp_ref


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
wheel_len = float(dist_at[-1] - dist_at[0])
print(f"Real-data v3 phase 2 - the compass channel on the "
      f"second recording: NCLT {SESSION}, window "
      f"{WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, {N} ticks; truth "
      f"path {truth_len:.0f} m; wheels read {wheel_len:.0f} "
      f"m raw in the window "
      f"({100 * (wheel_len / truth_len - 1):+.1f}%)")
print(f"Fix-error distribution in this window (after "
      f"alignment): median {np.median(GPS_RES):.2f} m, p90 "
      f"{np.percentile(GPS_RES, 90):.2f} m, p95 "
      f"{np.percentile(GPS_RES, 95):.2f} m")
print(f"\nCompass wiring check (calibration stretch only):")
print(f"  |B| median {BMAG_MED:.4f} G; calm band "
      f"[{BMAG_LO:.4f}, {BMAG_HI:.4f}] G, holding "
      f"{100 * cal_calm.mean():.0f}% of stretch samples")
print(f"  offset fit on calm samples: "
      f"{COMPASS_OFFSET:+.2f} deg; compass vs truth on calm "
      f"samples: median |err| "
      f"{np.median(np.abs(cal_resid_calm)):.2f} deg, p90 "
      f"{np.percentile(np.abs(cal_resid_calm), 90):.2f} deg")
print(f"  10 s heading-change chunks vs truth: corr "
      f"{COMPASS_CORR:+.3f}, slope {COMPASS_SLOPE:.3f} - "
      f"{'WIRED RIGHT' if COMPASS_WIRED else 'CHECK - DO NOT BLEND'}")
print(f"Wheel scale by v2's procedure (stretch after the "
      f"window; window never used): truth {CAL_TRUTH_M:.0f} "
      f"m, wheels {CAL_WHEEL_M:.0f} m, scale "
      f"{WHEEL_SCALE:.4f}")
print(f"Gates frozen from v2: GATE {GATE_M:.0f} m, "
      f"REACQ_K {REACQ_K}, CoG baseline {COG_BASELINE_M:.0f} "
      f"m, turn gate {COG_TURN_MAX:.0f} deg, gains "
      f"{GPS_GAIN}/{COG_GAIN}; compass gain {COMPASS_GAIN} "
      f"at the fix cadence")

if not COMPASS_WIRED:
    print("\nThe compass channel did not check out on this "
          "day's held-out data. It is not blended; no graded "
          "v3 run follows.")
else:
    perr_b, herr_b, off_b, acc_b, ref_b, cf_b, rspan_b, \
        rwild_b, reacq_b, _, _ = run_fixed(compass=False)
    perr_a, herr_a, off, acc, ref, cf, rspan, rwild, \
        reacq, comp_acc, comp_ref = run_fixed(compass=True)
    sb = stats(perr_b, herr_b)
    sa = stats(perr_a, herr_a)
    REC = (430.23, 68.07, 8.77, 72.20, 131.9)
    _gaps = np.diff(tg_w)
    print(f"Receiver gaps in the window: largest "
          f"{_gaps.max():.0f} s with no GPS rows at all "
          f"(at t={tg_w[int(np.argmax(_gaps))]:.0f} s)")
    print(f"\nBEFORE (phase 2's fixed core, re-run here): "
          f"max {sb[0]:.2f} m, mean {sb[1]:.2f} m, median "
          f"{sb[2]:.2f} m, final {sb[3]:.2f} m, heading max "
          f"{sb[4]:.1f} deg")
    print(f"  recorded phase 2: max {REC[0]:.2f}, mean "
          f"{REC[1]:.2f}, median {REC[2]:.2f}, final "
          f"{REC[3]:.2f}, heading {REC[4]:.1f} - "
          f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
    print(f"AFTER (+ compass channel): max {sa[0]:.2f} m, "
          f"mean {sa[1]:.2f} m, median {sa[2]:.2f} m, final "
          f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
    print(f"  max error at t="
          f"{grid[int(np.argmax(perr_a))]:.0f} s; final is "
          f"read under v1's frozen-tail convention")
    print(f"  GPS fixes offered {off}, accepted {acc}, "
          f"refused {ref} (wild among refused: {rwild}); "
          f"CoG fires {cf} (before: {cf_b}); "
          f"re-acquisitions: {len(reacq)}"
          + (f" at t=" + ", ".join(f"{t:.0f}" for t in reacq)
             + " s" if reacq else ""))
    print(f"  compass corrections offered "
          f"{comp_acc + comp_ref}, accepted {comp_acc}, "
          f"refused by the |B| gate {comp_ref} "
          f"({100 * comp_ref / max(1, comp_acc + comp_ref):.0f}%)")
    print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m"
          f" | mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
          f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} "
          f"-> {sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
          f"{sa[4]:.1f} deg")
    print(f"\nACCEPTANCE (day 2): heading max <= 90 deg: "
          f"{'PASS' if sa[4] <= 90.0 else 'FAIL'} "
          f"({sa[4]:.1f}); the 430 m collapse gone: "
          f"{'PASS' if sa[0] < 100.0 else 'FAIL'} "
          f"(max {sa[0]:.2f} m, same class as day 1's "
          f"position story); median single-digit: "
          f"{'PASS' if sa[2] < 10.0 else 'FAIL'} "
          f"({sa[2]:.2f})")
