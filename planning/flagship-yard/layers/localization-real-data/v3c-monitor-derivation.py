# LOCALIZATION - REAL DATA, v3c: THE MONITOR-CONSTANT
# DERIVATION. This is the derivation record for the
# fix-stream integrity monitor's constants - it is not an
# estimator and grades nothing.
#
# The monitor watches the corrections the accepted GPS
# fixes apply to the estimate. On honest data those
# corrections are small and point every which way - dead
# reckoning wanders a little, a fix nudges it back. A
# stream that is WALKING (day 2's ramping receiver) pulls
# the same way at fix after fix, so the corrections add
# up in one direction instead of cancelling. The monitor
# therefore keeps the last W corrections and asks two
# questions of their vector sum S: is the NET PULL |S|
# large, and is it CONSISTENT (r = |S| / sum of the
# individual correction sizes near 1 means every pull
# pointed the same way; near 0 means they cancelled)?
#
# The constants - W (window, in fix ticks), PULL_M (net
# pull threshold), R_MIN (consistency threshold) and
# RELEASE_K (agreeing fixes in a row before a distrusted
# stream is trusted again) - are derived HERE, from the
# two held-out CALIBRATION stretches only (each session's
# post-window remainder, 1920 s to the end - the same
# stretches the wheel scale and compass offset are fit
# on). The graded windows are never touched by this
# script.
#
# THE DERIVATION RULE, AND THE CORRECTION IT NEEDED:
# the first-pass rule took the worst window over ALL
# corrections the stretches produce. The honesty check
# below killed that rule: the stretches themselves
# carry bad-stream episodes - on day 1's stretch a
# ~50 s episode with fix residuals (against truth)
# running 75-125 m, on day 2's a ~55 s episode at
# 100-160 m, each long enough for the gate and the
# re-acquisition rule to CAPTURE the estimate onto the
# bad stream, after which the corrections are ~10 m a
# tick, one-directional, for as long as the capture
# lasts. The worst all-corrections windows sit inside
# those episodes (net pulls 123 m and 151 m at W = 20,
# consistency ~1.0): thresholds set from them would be
# set by the disease, not by honest data, and no
# threshold separates anything there - the capture
# corrections and a walk's corrections are the same
# shape because a capture IS a walk that already won.
#
# So the constants are derived from the stretches'
# HONEST-CLASS corrections only: a correction counts
# as honest-class if the fix that produced it was, on
# this held-out data, actually within GATE_M (25 m) of
# the truth - the same truth-residual labelling every
# build in this folder uses to count wild fixes. A
# window counts only if every correction in it is
# honest-class. The graded windows play no part: their
# truth is used for grading, never for constants.
#
# THE SECOND FINDING: consistency does not separate.
# Even among honest-class corrections, the worst
# consistency is 0.92-1.00 at every candidate window:
# dead reckoning on this vehicle drifts systematically
# (a small heading or scale bias), so honest fixes
# keep correcting the same way for minutes at a time -
# one-directional corrections are what honest operation
# looks like here, not a walk's signature. What DOES
# separate is the net pull's size: the worst honest
# window pulls 21-39 m depending on W, while a walk
# pulls ~7 m a tick in one direction for as long as it
# lasts. So the monitor declares on NET PULL ALONE;
# consistency is still computed and logged at declare
# time, for the record, but it gates nothing. (The
# r-based rule this derivation started with - smallest
# W whose worst honest r stays <= 0.60 - qualified no
# window, and is kept in this file's output as the
# refuted first pass.)
#
#   - W = the candidate in {4, 6, 8, 10, 12, 16, 20}
#     fix ticks with the LOWEST worst honest-class net
#     pull on the pooled stretches - the tightest
#     honest bound, hence the lowest defensible
#     threshold and the earliest possible declare;
#   - PULL_M = 2 x that worst honest net pull (a
#     factor of two over the worst honest window in
#     ~85 minutes of held-out driving);
#   - RELEASE_K = 8, the same count the re-acquisition
#     rule already demands before trusting refused
#     fixes again (REACQ_K), checked below against how
#     quickly the stretches re-agree after refusal
#     episodes.
import math
import os
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

GPS_EVERY = 25
GPS_GAIN = 0.5
COG_GAIN = 0.3
DT = 0.1
GATE_M = 25.0
REACQ_K = 8
COG_BASELINE_M = 30.0
COG_TURN_MAX = 5.0
COMPASS_GAIN = 0.05
MAG_BAND_FRAC = 0.10
FIX_DT = GPS_EVERY * DT          # 2.5 s between fix ticks
CANDIDATE_W = (4, 6, 8, 10, 12, 16, 20)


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
    gx_, gy_, gz_ = -ax, -ay, -az
    roll = np.arctan2(gy_, gz_)
    pitch = np.arctan2(-gx_, np.sqrt(gy_**2 + gz_**2))
    xh = (mx * np.cos(pitch)
          + my * np.sin(pitch) * np.sin(roll)
          + mz * np.sin(pitch) * np.cos(roll))
    yh = my * np.cos(roll) - mz * np.sin(roll)
    return np.degrees(np.arctan2(-yh, xh))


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


def stretch_run(session, cal_dir, truth_name):
    """The v3b estimator (freshness on) run over one
    calibration stretch. Returns the correction record
    (list of (t, cx, cy, fix_residual) with None marking
    a re-acquisition clear), the offered-fix agreement
    record (list of (t, agreed)), stretch GPS honesty
    stats, and the run's own error stats."""
    cgt = load(truth_name, cal_dir)
    CT0 = cgt[0, 0]
    ct = (cgt[:, 0] - CT0) / 1e6
    ckeep = ct >= 2.0
    CX, CY = cgt[ckeep, 1], cgt[ckeep, 2]

    # wheel scale - the identical procedure the graded
    # scripts apply to this same stretch
    CAL_TRUTH_M = float(np.sum(np.hypot(np.diff(CX),
                                        np.diff(CY))))
    cwh = load("wheels.csv", cal_dir)
    ctw = (cwh[:, 0] - CT0) / 1e6
    cvm = 0.5 * (cwh[:, 1] + cwh[:, 2])
    ccum = np.concatenate(
        ([0.0], np.cumsum(0.5 * (cvm[1:] + cvm[:-1])
                          * np.diff(ctw))))
    CAL_WHEEL_M = float(
        np.interp(ct[ckeep][-1], ctw, ccum)
        - np.interp(ct[ckeep][0], ctw, ccum))
    WHEEL_SCALE = CAL_TRUTH_M / CAL_WHEEL_M

    # compass calibration - identical procedure
    cms = load("ms25.csv", cal_dir)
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

    # run grid over the stretch
    grid = np.arange(2.0, ct[-1] + 1e-9, DT)
    gx = np.interp(grid, ct, cgt[:, 1])
    gy = np.interp(grid, ct, cgt[:, 2])
    gyaw = np.degrees(np.interp(
        grid, ct, np.unwrap(cgt[:, 6])))
    N = len(grid)

    wh = load("wheels.csv", cal_dir)
    tw = (wh[:, 0] - CT0) / 1e6
    vmean = 0.5 * (wh[:, 1] + wh[:, 2])
    cum_w = np.concatenate(
        ([0.0], np.cumsum(0.5 * (vmean[1:] + vmean[:-1])
                          * np.diff(tw))))
    dist_at = np.interp(grid, tw, cum_w)
    STEP_D = np.diff(dist_at)

    ms = load("ms25.csv", cal_dir)
    tm = (ms[:, 0] - CT0) / 1e6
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

    gps = load("gps.csv", cal_dir)
    tg = (gps[:, 0] - CT0) / 1e6
    lat, lon = gps[:, 3], gps[:, 4]
    R_EARTH = 6400000.0
    raw_e = R_EARTH * np.cos(lat[0]) * np.sin(lon - lon[0])
    raw_n = R_EARTH * np.sin(lat - lat[0])
    in_s = (tg >= 2.0) & (tg <= ct[-1])
    tg_w = tg[in_s]
    P = np.column_stack([raw_n[in_s], raw_e[in_s]])
    Q = np.column_stack([np.interp(tg_w, ct, cgt[:, 1]),
                         np.interp(tg_w, ct, cgt[:, 2])])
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

    # ---- the v3b core (freshness on), instrumented
    ex, ey = gx[0], gy[0]
    eh = gyaw[0]
    perr = [0.0]
    cog_ref = None
    turn_since_ref = 0.0
    streak = []
    dist_since_acc = 0.0
    corrections = []      # (t, cx, cy, res); None = clear
    agreements = []       # (t, agreed) per offered fix
    last_gi = -1
    gi = 0

    def apply_compass(eh, tick):
        if BMAG_LO <= BMAG_G[tick] <= BMAG_HI:
            return eh + COMPASS_GAIN * wrap(
                COMPASS_RAW[tick] + COMPASS_OFFSET - eh)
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
            if gi == last_gi:
                eh = apply_compass(eh, i + 1)
                perr.append(math.hypot(ex - gx[i + 1],
                                       ey - gy[i + 1]))
                continue
            last_gi = gi
            fx, fy = GPS_XY[gi]
            d_fix = math.hypot(fx - ex, fy - ey)
            agreements.append((t_now, d_fix <= GATE_M))
            if d_fix > GATE_M:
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
                        streak = []
                        dist_since_acc = 0.0
                        cog_ref = (fx, fy)
                        turn_since_ref = 0.0
                        corrections.append(None)
                eh = apply_compass(eh, i + 1)
                perr.append(math.hypot(ex - gx[i + 1],
                                       ey - gy[i + 1]))
                continue
            streak = []
            dist_since_acc = 0.0
            corrections.append(
                (t_now, GPS_GAIN * (fx - ex),
                 GPS_GAIN * (fy - ey), float(GPS_RES[gi])))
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
                cog_ref = (fx, fy)
                turn_since_ref = 0.0
            eh = apply_compass(eh, i + 1)
        perr.append(math.hypot(ex - gx[i + 1],
                               ey - gy[i + 1]))
    honesty = {
        "rows": len(GPS_RES),
        "median": float(np.median(GPS_RES)),
        "p90": float(np.percentile(GPS_RES, 90)),
        "p99": float(np.percentile(GPS_RES, 99)),
        "max": float(GPS_RES.max()),
        "over25": int((GPS_RES > 25.0).sum()),
        "over50": int((GPS_RES > 50.0).sum()),
    }
    return corrections, agreements, honesty, \
        (max(perr), float(np.median(perr))), WHEEL_SCALE


def window_stats(records, W, honest_only=False):
    """Worst net pull |S| and worst consistency r over
    all full windows of the last W corrections (entries
    older than 3 window-lengths expire; a clear marker
    empties the window). With honest_only, a correction
    whose fix was more than GATE_M from the truth
    breaks the window like a clear - only all-honest
    windows are measured."""
    dq = deque()
    worst_pull = 0.0
    worst_r = 0.0
    for rec in records:
        if rec is None:
            dq.clear()
            continue
        t, cx, cy, res = rec
        if honest_only and res > GATE_M:
            dq.clear()
            continue
        dq.append((t, cx, cy))
        while dq and dq[0][0] < t - 3 * W * FIX_DT:
            dq.popleft()
        while len(dq) > W:
            dq.popleft()
        if len(dq) == W:
            sx = sum(c[1] for c in dq)
            sy = sum(c[2] for c in dq)
            m = sum(math.hypot(c[1], c[2]) for c in dq)
            pull = math.hypot(sx, sy)
            r = pull / m if m > 0 else 0.0
            worst_pull = max(worst_pull, pull)
            worst_r = max(worst_r, r)
    return worst_pull, worst_r


def release_basis(agreements, K=8):
    """After each refusal episode (a run of >= 2 offered
    fixes that disagreed), how many fix ticks until K
    consecutive agreements complete? Also the longest
    refusal run and the longest agreement run."""
    seq = [a for _, a in agreements]
    longest_ref = 0
    longest_agr = 0
    cur = 0
    curval = None
    for a in seq:
        if a == curval:
            cur += 1
        else:
            curval = a
            cur = 1
        if a:
            longest_agr = max(longest_agr, cur)
        else:
            longest_ref = max(longest_ref, cur)
    worst_wait = 0
    i = 0
    while i < len(seq):
        if not seq[i]:
            j = i
            while j < len(seq) and not seq[j]:
                j += 1
            if j - i >= 2:      # a refusal episode
                run = 0
                k = j
                waited = None
                while k < len(seq):
                    run = run + 1 if seq[k] else 0
                    if run >= K:
                        waited = k - j + 1
                        break
                    k += 1
                if waited is not None:
                    worst_wait = max(worst_wait, waited)
                else:
                    worst_wait = float("inf")
            i = j
        else:
            i += 1
    return longest_ref, longest_agr, worst_wait


def main():
    sessions = [
        ("2013-04-05", os.path.join(DATA, "calib_2013-04-05"),
         "groundtruth_2013-04-05.csv"),
        ("2013-02-23",
         os.path.join(DATA, "session_2013-02-23", "calib"),
         "groundtruth_2013-02-23.csv"),
    ]
    pooled = []
    for session, cal_dir, truth_name in sessions:
        corr, agree, hon, run_stats, scale = stretch_run(
            session, cal_dir, truth_name)
        pooled.extend(corr)
        n_corr = sum(1 for c in corr if c is not None)
        n_clear = sum(1 for c in corr if c is None)
        n_hon = sum(1 for c in corr
                    if c is not None and c[3] <= GATE_M)
        print(f"{session} calibration stretch: wheel scale "
              f"{scale:.4f}; estimator run over the stretch: "
              f"max err {run_stats[0]:.2f} m, median "
              f"{run_stats[1]:.2f} m; {n_corr} ordinary "
              f"corrections recorded ({n_hon} honest-class, "
              f"fix within {GATE_M:.0f} m of truth), "
              f"{n_clear} re-acquisition clears")
        print(f"  stretch GPS honesty (residual vs truth, "
              f"{hon['rows']} rows): median {hon['median']:.2f}"
              f" m, p90 {hon['p90']:.2f} m, p99 "
              f"{hon['p99']:.2f} m, max {hon['max']:.2f} m; "
              f"rows > 25 m: {hon['over25']}, > 50 m: "
              f"{hon['over50']} - the stretches carry bad-"
              f"stream episodes of their own (see header)")
        lr, la, ww = release_basis(agree)
        print(f"  offered-fix agreement: longest refusal "
              f"run {lr} ticks, longest agreement run {la} "
              f"ticks, worst wait for 8 consecutive "
              f"agreements after a refusal episode: "
              f"{ww if ww != float('inf') else 'never completed'}"
              f" ticks")
        for W in CANDIDATE_W:
            pa, ra = window_stats(corr, W)
            ph, rh = window_stats(corr, W, honest_only=True)
            print(f"    W = {W:2d} ticks ({W * FIX_DT:4.1f} "
                  f"s): all corrections - worst pull "
                  f"{pa:6.2f} m, worst r {ra:.3f} | honest-"
                  f"class only - worst pull {ph:6.2f} m, "
                  f"worst r {rh:.3f}")
    print("\nPooled honest-class (both stretches):")
    table = {}
    for W in CANDIDATE_W:
        p, r = window_stats(pooled, W, honest_only=True)
        table[W] = (p, r)
        print(f"  W = {W:2d} ticks ({W * FIX_DT:4.1f} s): "
              f"worst honest net pull {p:6.2f} m, worst "
              f"consistency {r:.3f}")
    chosen = min(CANDIDATE_W, key=lambda W: table[W][0])
    p, r = table[chosen]
    pull_m = 2.0 * p
    print(f"\nDERIVED CONSTANTS (frozen for the graded "
          f"runs):")
    print(f"  MON_W       = {chosen} fix ticks "
          f"({chosen * FIX_DT:.1f} s) - the candidate "
          f"with the lowest worst honest-class net pull")
    print(f"  MON_PULL_M  = {pull_m:.2f} m - 2 x the worst "
          f"honest-class net pull at that window "
          f"(measured {p:.2f} m)")
    print(f"  consistency at that window: worst honest "
          f"{r:.3f} - does not separate, NOT used as a "
          f"gate (logged at declare time only)")
    print(f"  MON_RELEASE_K = 8 consecutive agreeing fix "
          f"ticks - REACQ_K's count, checked above")


if __name__ == "__main__":
    main()
