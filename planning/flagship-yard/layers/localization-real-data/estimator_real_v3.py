# LOCALIZATION - THE REAL-DATA RUN, v3: THE COMPASS
# HEADING CHANNEL.
#
# v2 fixed position (gate, re-acquisition, CoG baseline,
# wheel scale) and left one wound named in its own record:
# the heading over long timescales. On 2013-04-05 the
# heading max stayed 180 deg after the fixes; on the
# second day (phase 2) the unhealed heading past 90 deg is
# what turned an outage plus a biased stretch into a
# 430 m collapse. The cause is structural, not a tuning
# miss: the core had NO absolute heading witness. Every
# heading belief came from integrating the gyro, so a
# small constant gyro error piles up for thirty minutes
# unchecked, and the only channel that ever re-read heading
# (CoG) is gated silent on winding routes.
#
# The witness was in the recording all along. ms25.csv has
# ten columns - utime, magnetometer xyz, accelerometer xyz,
# gyro xyz - and every build so far read only column 9
# (the yaw rate). The Microstrain unit is an AHRS: heading
# is its middle name. This build reads all ten columns and
# adds the channel v1-v2 never used:
#
#   COMPASS HEADING - tilt-compensated magnetometer
#   heading (the accelerometers supply the tilt), blended
#   into the heading SLOWLY: the gyro stays in charge
#   tick-to-tick; the compass only stops the long drift.
#   One knob: COMPASS_GAIN = 0.05 per accepted correction,
#   corrections offered at the GPS fix cadence (every
#   25 ticks, 2.5 s) whether or not the fix itself was
#   accepted - the compass is exactly the witness that
#   keeps working during a GPS outage.
#
#   THE GATE, SAME DOCTRINE AS THE GPS GATE: a compass
#   lies near steel, so a correction is accepted only
#   while the field's total magnitude |B| sits inside a
#   calm band - the calibration stretch's median |B|
#   +- 10% (the calibration distribution's own p95
#   excursion is ~+10%; the stretch's disturbed tail runs
#   to 0.21-0.78 G against a 0.51 G median, and those are
#   the samples the band exists to refuse). When the field
#   looks disturbed, the correction is refused and the
#   gyro flies alone until the field is clean again.
#
#   HELD-OUT CALIBRATION, SAME RULE AS THE WHEEL SCALE:
#   the constant heading offset (declination + mounting)
#   and the calm band are fit on the calibration stretch -
#   the rest of the session after the graded window, the
#   same stretch, with the same 2 s margin skip, that set
#   the wheel scale. The graded window is never used to
#   fit anything. The offset is fit on the stretch's
#   calm-band samples only, so disturbed samples cannot
#   drag it.
#
# Everything else is v2, unchanged: GATE_M = 25 m,
# REACQ_K = 8 with the correction cap, CoG baseline 30 m /
# turn gate < 5 deg / gain 0.3, fix cadence 25 ticks at
# gain 0.5, and the wheel scale re-measured by v2's
# identical procedure. The before column is v2's fixed
# core re-run in this file and checked against v2's
# recorded numbers. This build grades the core plus the
# compass; it does not displace v5, the yard estimate.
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
GATE_M = 25.0            # outlier rejection gate (m)
REACQ_K = 8              # refused fixes whose implied
                         # corrections must agree before
                         # the gate re-opens
COG_BASELINE_M = 30.0    # CoG minimum baseline (m)
COG_TURN_MAX = 5.0       # v5's turn gate over the CoG leg

# v3's one new knob, and its gate band
COMPASS_GAIN = 0.05      # per accepted compass correction,
                         # offered at the fix cadence (2.5 s):
                         # a ~50 s time constant - slow
                         # against witness noise, fast against
                         # a 30-minute drift
MAG_BAND_FRAC = 0.10     # calm band: calibration median |B|
                         # +- this fraction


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
    """Tilt-compensated magnetic heading, degrees clockwise
    from north, in the truth frame's convention. The gravity
    vector is the negative of the accelerometer reading
    (quasi-static); roll/pitch from it level the magnetic
    vector; heading = atan2(-Yh, Xh) for this unit's
    mounting (x forward, y right, z down) - the variant the
    calibration-stretch wiring check below settles."""
    gx_, gy_, gz_ = -ax, -ay, -az
    roll = np.arctan2(gy_, gz_)
    pitch = np.arctan2(-gx_, np.sqrt(gy_**2 + gz_**2))
    xh = (mx * np.cos(pitch)
          + my * np.sin(pitch) * np.sin(roll)
          + mz * np.sin(pitch) * np.cos(roll))
    yh = my * np.cos(roll) - mz * np.sin(roll)
    return np.degrees(np.arctan2(-yh, xh))


# ---------- the window streams - v2's loading, verbatim logic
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

# v3: ALL TEN COLUMNS - the compass channel on the tick grid
# (components interpolated onto the grid, heading computed
# per tick; the interpolation is the only smoothing)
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

# ---------- the wheel scale, measured off-window (v2's
# procedure, verbatim)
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

# ---------- v3's calibration, on THE SAME stretch (truth +
# IMU from the calibration files; fetched by
# data/fetch_v3_data.py). Nothing here touches the window.
cms = load("ms25.csv", CAL)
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
# wiring check, v1's shape: 10 s chunks of compass heading
# change against truth heading change - axis, sign and
# sense settled by held-out data before the channel is
# trusted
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


def run_v2():
    """v2's fixed core, verbatim: calibrated steps, the
    outlier gate with re-acquisition, CoG on a >=30 m
    baseline of accepted fixes. The before column."""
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


def run_v3():
    """v2's fixed core + the compass heading channel: at
    every fix-cadence tick, whatever the GPS outcome, a
    compass correction is offered; it is accepted only
    while |B| sits inside the calm band, and blended at
    COMPASS_GAIN."""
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
        comp_acc, comp_ref


def stats(perr, herr):
    return (max(perr), sum(perr) / len(perr),
            float(np.median(perr)), perr[-1], max(herr))


truth_len = float(np.sum(np.hypot(np.diff(gx), np.diff(gy))))
print(f"Real-data v3 - the compass heading channel: NCLT "
      f"2013-04-05, window {WINDOW[0]:.0f}-{WINDOW[1]:.0f} s, "
      f"{N} ticks; truth path {truth_len:.0f} m")
print(f"\nCompass wiring check (calibration stretch only - "
      f"the graded window is never used to fit or check):")
print(f"  |B| on the stretch: median {BMAG_MED:.4f} G; calm "
      f"band [{BMAG_LO:.4f}, {BMAG_HI:.4f}] G (median "
      f"+-{100 * MAG_BAND_FRAC:.0f}%), holding "
      f"{100 * cal_calm.mean():.0f}% of stretch samples")
print(f"  constant offset fit on calm samples: "
      f"{COMPASS_OFFSET:+.2f} deg (declination + mounting, "
      f"one number)")
print(f"  compass vs truth heading, calm samples: median "
      f"|err| {np.median(np.abs(cal_resid_calm)):.2f} deg, "
      f"p90 {np.percentile(np.abs(cal_resid_calm), 90):.2f} "
      f"deg - a typical ~5 deg witness against a gyro that "
      f"drifts to 180")
print(f"  10 s heading-change chunks vs truth: corr "
      f"{COMPASS_CORR:+.3f}, slope {COMPASS_SLOPE:.3f} - "
      f"{'WIRED RIGHT' if COMPASS_WIRED else 'CHECK - DO NOT BLEND'}")
print(f"Wheel scale (v2's procedure, same stretch): truth "
      f"{CAL_TRUTH_M:.0f} m, wheels {CAL_WHEEL_M:.0f} m, "
      f"scale {WHEEL_SCALE:.4f}")

if not COMPASS_WIRED:
    print("\nThe compass channel did not check out on "
          "held-out data. It is not blended; no graded v3 "
          "run follows. (The before column is v2's, for "
          "the record.)")
    est_b, perr_b, herr_b, *_ = run_v2()
    sb = stats(perr_b, herr_b)
    print(f"BEFORE (v2's fixed core): max {sb[0]:.2f} m, "
          f"mean {sb[1]:.2f} m, median {sb[2]:.2f} m, "
          f"final {sb[3]:.2f} m, heading max {sb[4]:.1f} deg")
else:
    est_b, perr_b, herr_b, off_b, acc_b, ref_b, cf_b, \
        rspan_b, rwild_b, reacq_b = run_v2()
    est_a, perr_a, herr_a, off, acc, ref, cf_a, rspan, \
        rwild, reacq, comp_acc, comp_ref = run_v3()
    sb = stats(perr_b, herr_b)
    sa = stats(perr_a, herr_a)
    REC = (57.87, 8.97, 7.51, 9.55, 180.0)
    print(f"\nBEFORE (v2's fixed core, re-run here): max "
          f"{sb[0]:.2f} m, mean {sb[1]:.2f} m, median "
          f"{sb[2]:.2f} m, final {sb[3]:.2f} m, heading max "
          f"{sb[4]:.1f} deg")
    print(f"  recorded v2: max {REC[0]:.2f}, mean {REC[1]:.2f}"
          f", median {REC[2]:.2f}, final {REC[3]:.2f}, "
          f"heading {REC[4]:.1f} - "
          f"{'REPRODUCED' if abs(sb[0] - REC[0]) < 0.05 and abs(sb[2] - REC[2]) < 0.05 else 'MISMATCH - INVESTIGATE'}")
    print(f"AFTER (+ compass channel): max {sa[0]:.2f} m, "
          f"mean {sa[1]:.2f} m, median {sa[2]:.2f} m, final "
          f"{sa[3]:.2f} m, heading max {sa[4]:.1f} deg")
    print(f"  GPS fixes offered {off}, accepted {acc}, "
          f"refused {ref} (wild among refused: {rwild}); "
          f"CoG fires {cf_a} (before: {cf_b}); "
          f"re-acquisitions: {len(reacq)}"
          + (f" at t=" + ", ".join(f"{t:.0f}" for t in reacq)
             + " s" if reacq else ""))
    print(f"  compass corrections offered "
          f"{comp_acc + comp_ref}, accepted {comp_acc}, "
          f"refused by the |B| gate {comp_ref} "
          f"({100 * comp_ref / max(1, comp_acc + comp_ref):.0f}"
          f"% - the disturbed-field stretches)")
    print(f"\nBEFORE/AFTER - max {sb[0]:.2f} -> {sa[0]:.2f} m"
          f" | mean {sb[1]:.2f} -> {sa[1]:.2f} m | median "
          f"{sb[2]:.2f} -> {sa[2]:.2f} m | final {sb[3]:.2f} "
          f"-> {sa[3]:.2f} m | heading max {sb[4]:.1f} -> "
          f"{sa[4]:.1f} deg")
    print(f"\nACCEPTANCE (day 1): heading max <= 90 deg: "
          f"{'PASS' if sa[4] <= 90.0 else 'FAIL'} "
          f"({sa[4]:.1f}); position max <= ~58 m: "
          f"{'PASS' if sa[0] <= 58.0 else 'FAIL'} "
          f"({sa[0]:.2f}); median single-digit: "
          f"{'PASS' if sa[2] < 10.0 else 'FAIL'} "
          f"({sa[2]:.2f})")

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
                label="estimated path (v3: + compass "
                      "heading)")
        ax.set_xlabel("East (m) - dataset ground-truth "
                      "frame")
        ax.set_ylabel("North (m)")
        ax.set_aspect("equal")
        ax.legend(loc="best", fontsize=9)
        ax.set_title("Localization, real data v3: truth vs "
                     "estimate")
        mins = (grid - WINDOW[0]) / 60.0
        ax2.plot(mins, perr_b, color="#922b21", lw=1.2,
                 label="Before - v2 (three fixes, no "
                       "compass)")
        ax2.plot(mins, perr_a, color="#1a5276", lw=1.2,
                 label="After - v3 (+ compass heading "
                       "channel)")
        ax2.axhline(1.0, color="black", lw=1, linestyle=":")
        ax2.annotate("the 1.0 m yard bar", (0.5, 1.6),
                     fontsize=9)
        ax2.set_xlabel("minutes into the window")
        ax2.set_ylabel("position error (m)")
        ax2.set_title("Error before / after the compass "
                      "channel")
        ax2.legend(fontsize=9)
        fig.savefig(path_png, dpi=110, bbox_inches="tight")
        print(f"saved {path_png}")

    render(os.path.join(HERE, "real-data-error-v3.png"))
