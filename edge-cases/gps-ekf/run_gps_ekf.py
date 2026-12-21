"""GPS drift -> stale -> loss -> recovery WITH wheel-speed EKF,
FROBI gate->B7 yard. Iteration on gps-loss-3050-dec20 (seat PASS
Dec 20 2026: 77 steps, 22 waits, 0 hits, resume error 0.20 m).

the operator study: degraded-GPS robustness in sim only. No hardware,
field, or equivalence claim.

Design, ONE variable vs the GPS-loss build: THE ESTIMATOR.
Same yard, start gate (10,35) -> B7 (63,1), same A* planner,
same fault schedule, same checker, same bars except the one bar
the estimator exists to change (see below). Baseline arm inside
this script = previous estimator (raw GPS believed pose, hold
through stale/loss/recovery) so the trade is measured in one run.

Estimator: EKF, state [x, y, vx, vy].
  - Predict (dead reckoning): wheel-odometry delta = commanded
    delta + Gaussian noise sigma 0.08 m/step/axis (seeded RNG,
    deterministic). Position += odometry delta; velocity := delta.
    Covariance grows by odometry noise each step, held or moving
    (zero commanded delta still carries encoder noise).
  - GPS update: only when a FRESH fix exists (nominal / drift /
    recovery / recovered). Stale frozen fix is REJECTED by age;
    loss has no fix. Measurement noise R = max(sigma_gps,0.1)^2,
    so a drifting fix is trusted less as its reported sigma grows.
  - Grid motion/measurement are linear, so the EKF Jacobians are
    identity/selection matrices: it reduces to a Kalman filter
    here. Stated, not hidden. The structure (predict on odometry,
    update on GPS, covariance-gated policy) is the EKF structure
    a nonlinear truck model would use.
True pose is CHECKER-ONLY. Planner receives EKF estimate only.

Policy (same stop/resume bars, applied to estimator sigma):
  hold if sigma_est > 1.0 m; once held, resume only when
  sigma_est <= 0.30 m (hysteresis, same bars as GPS-loss build).
  Raw-GPS arm keeps its original phase policy verbatim.

Bars: same as GPS-loss build EXCEPT "holds every loss step" is
replaced by "never moves with sigma_est > 1.0 m" -- driving
through the outage on dead reckoning inside the uncertainty bar
is the entire point of this iteration; the old bar would grade
the improvement as a failure. New prediction bar: waits < 22.
Miss stands, bars do not move after the run.

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib. Writes gps-ekf-results.json.
"""
import json, math, random
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

MAX_STEPS = 400
STOP_SIGMA_M = 1.0
RESUME_SIGMA_M = 0.30
STALE_GRACE_STEPS = 1
ODOM_SIGMA_M = 0.08     # wheel encoder noise per step per axis
GPS_R_FLOOR_M = 0.10    # best-case GPS sigma
RNG_SEED = 20261220


def fault_state(t, true, last_believed):
    """Identical schedule to gps-loss build. (phase, z, sigma, age)"""
    if t < 10:
        return "nominal", (float(true[0]), float(true[1])), 0.0, 0
    if t < 20:
        off = -0.1 * (t - 9)
        return "drift", (float(true[0]), true[1] + off), abs(off), 0
    if t < 30:
        return "stale", last_believed, 1.0 + 0.1 * (t - 19), t - 19
    if t < 40:
        return "loss", None, float("inf"), t - 29
    if t < 45:
        off = -1.0 + 0.2 * (t - 39)
        return "recovery", (float(true[0]), true[1] + off), abs(off), 0
    return "recovered", (float(true[0]), float(true[1])), 0.0, 0


# ---- tiny matrix helpers (4-state EKF, pure stdlib) ----
def mat_T(A):
    return [list(r) for r in zip(*A)]


def mat_mul(A, B):
    Bt = mat_T(B)
    return [[sum(a * b for a, b in zip(row, col)) for col in Bt]
            for row in A]


def mat_vec(A, v):
    return [sum(a * b for a, b in zip(row, v)) for row in A]


def mat_add(A, B, s=1.0):
    return [[a + s * b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def eye(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


class EKF:
    """State [x,y,vx,vy]. Predict on odometry control input,
    update on fresh GPS position fix."""

    def __init__(self, x0, y0):
        self.x = [float(x0), float(y0), 0.0, 0.0]
        self.P = [[0.01 if i == j else 0.0 for j in range(4)]
                  for i in range(4)]

    @property
    def pos(self):
        return (self.x[0], self.x[1])

    @property
    def sigma_est(self):
        return math.sqrt(max(self.P[0][0] + self.P[1][1], 0.0))

    def predict(self, odom_delta):
        # x += u, y += u, v := u. Jacobian F = I for position;
        # velocity rows are set by input, covariance reset to
        # odometry noise. Q position = odometry noise variance.
        q = ODOM_SIGMA_M ** 2
        self.x[0] += odom_delta[0]
        self.x[1] += odom_delta[1]
        self.x[2], self.x[3] = odom_delta
        P = self.P
        P[0][0] += q
        P[1][1] += q
        for i in (2, 3):
            for j in range(4):
                P[i][j] = q if i == j else 0.0
                P[j][i] = q if i == j else 0.0

    def update_gps(self, z, sigma_gps):
        r = max(sigma_gps, GPS_R_FLOOR_M) ** 2
        H = [[1, 0, 0, 0], [0, 1, 0, 0]]
        S = mat_add(mat_mul(mat_mul(H, self.P), mat_T(H)),
                    [[r, 0], [0, r]])
        det = S[0][0] * S[1][1] - S[0][1] * S[1][0]
        S_inv = [[S[1][1] / det, -S[0][1] / det],
                 [-S[1][0] / det, S[0][0] / det]]
        K = mat_mul(mat_mul(self.P, mat_T(H)), S_inv)
        innov = [z[0] - self.x[0], z[1] - self.x[1]]
        dx = mat_vec(K, innov)
        self.x = [a + b for a, b in zip(self.x, dx)]
        self.P = mat_mul(mat_add(eye(4), mat_mul(K, H), s=-1.0), self.P)


def must_hold_raw(phase, sigma, age):
    """Original GPS-loss policy, verbatim, for the baseline arm."""
    if phase == "loss":
        return True
    if phase == "stale" and age > STALE_GRACE_STEPS:
        return True
    if phase == "recovery" and sigma > RESUME_SIGMA_M:
        return True
    if phase == "drift" and sigma > STOP_SIGMA_M:
        return True
    return False


def plan_delta(believed):
    planner_cell = (round(believed[0]), round(believed[1]))
    blocked = set(BLOCKED)
    blocked.discard(planner_cell)
    path, _c, _e = astar(blocked, planner_cell, B7)
    assert path, f"no path believed={believed}"
    ok, reasons, _ = check_path(blocked, path, planner_cell, B7)
    assert ok, reasons
    delta = ((path[1][0] - planner_cell[0], path[1][1] - planner_cell[1])
             if len(path) > 1 else (0, 0))
    return planner_cell, delta


def run_raw_arm():
    """Previous estimator: believed = raw GPS, phase policy."""
    true = START
    last_believed = (float(START[0]), float(START[1]))
    trace, replans = [], 0
    for t in range(MAX_STEPS):
        phase, believed, sigma, age = fault_state(t, true, last_believed)
        if believed is not None and phase != "stale":
            last_believed = believed
        hold = must_hold_raw(phase, sigma, age)
        planner_cell = None
        if hold:
            nxt = true
        else:
            planner_cell, delta = plan_delta(believed)
            replans += 1
            nxt = (true[0] + delta[0], true[1] + delta[1])
        err = (math.hypot(true[0] - believed[0], true[1] - believed[1])
               if believed is not None else None)
        trace.append({
            "t": t, "phase": phase, "true": list(true),
            "believed": list(believed) if believed else None,
            "planner_cell": list(planner_cell) if planner_cell else None,
            "sigma_m": None if sigma == float("inf") else round(sigma, 2),
            "action": "hold" if hold else "move",
            "error_m": round(err, 3) if err is not None else None,
            "next_true": list(nxt)})
        true = nxt
        if true == B7:
            break
    return trace, replans


def run_ekf_arm():
    """EKF estimator: predict on odometry, update on fresh GPS,
    covariance-gated hold/resume at the same 1.0 / 0.30 bars."""
    rng = random.Random(RNG_SEED)
    true = START
    last_believed = (float(START[0]), float(START[1]))
    ekf = EKF(*START)
    held_latch = False
    trace, replans = [], 0
    for t in range(MAX_STEPS):
        phase, z, sigma_gps, age = fault_state(t, true, last_believed)
        if z is not None and phase != "stale":
            last_believed = z
        fresh = z is not None and age == 0
        if fresh:
            ekf.update_gps(z, sigma_gps)
        believed = ekf.pos
        sigma_est = ekf.sigma_est
        if held_latch and sigma_est <= RESUME_SIGMA_M:
            held_latch = False
        hold = held_latch or sigma_est > STOP_SIGMA_M
        if hold:
            held_latch = True
        planner_cell = None
        if hold:
            delta = (0, 0)
            nxt = true
        else:
            planner_cell, delta = plan_delta(believed)
            replans += 1
            nxt = (true[0] + delta[0], true[1] + delta[1])
        err = math.hypot(true[0] - believed[0], true[1] - believed[1])
        trace.append({
            "t": t, "phase": phase, "true": list(true),
            "believed": [round(believed[0], 3), round(believed[1], 3)],
            "gps_z": list(z) if z else None,
            "gps_fresh": fresh,
            "planner_cell": list(planner_cell) if planner_cell else None,
            "sigma_est_m": round(sigma_est, 3),
            "action": "hold" if hold else "move",
            "error_m": round(err, 3),
            "next_true": list(nxt)})
        true = nxt
        if true == B7:
            break
        odom = (delta[0] + rng.gauss(0, ODOM_SIGMA_M),
                delta[1] + rng.gauss(0, ODOM_SIGMA_M))
        ekf.predict(odom)
    return trace, replans


def check_trace(trace, ekf_arm):
    """Independent checker: recomputes from trace only."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    static_hits = 0
    prev_next = list(START)
    for row in trace:
        if row["true"] != prev_next:
            reasons.append(f"t={row['t']} true pose discontinuity")
        step = max(abs(row["next_true"][0] - row["true"][0]),
                   abs(row["next_true"][1] - row["true"][1]))
        if row["action"] == "hold" and step != 0:
            reasons.append(f"t={row['t']} hold but moved")
        if row["action"] == "move" and step != 1:
            reasons.append(f"t={row['t']} move step {step} != 1")
        if tuple(row["next_true"]) in BLOCKED:
            static_hits += 1
        if row["action"] == "move":
            if row["believed"] is None:
                reasons.append(f"t={row['t']} moved with no estimate")
            elif row["planner_cell"] != [round(row["believed"][0]),
                                          round(row["believed"][1])]:
                reasons.append(f"t={row['t']} planner cell != believed")
            if ekf_arm and row["sigma_est_m"] > STOP_SIGMA_M:
                reasons.append(
                    f"t={row['t']} moved with sigma_est "
                    f"{row['sigma_est_m']} > {STOP_SIGMA_M}")
        elif row["planner_cell"] is not None:
            reasons.append(f"t={row['t']} planner called during hold")
        prev_next = row["next_true"]
    return reasons, static_hits


def summarize(trace, replans, ekf_arm):
    reasons, static_hits = check_trace(trace, ekf_arm)
    moving_err = [r["error_m"] for r in trace
                  if r["action"] == "move" and r["error_m"] is not None]
    held_err = [r["error_m"] for r in trace
                if r["action"] == "hold" and r["error_m"] is not None]
    waits_by_phase = {}
    for r in trace:
        if r["action"] == "hold":
            waits_by_phase[r["phase"]] = waits_by_phase.get(r["phase"], 0) + 1
    resume = next((r for r in trace if r["phase"] in ("recovery", "recovered")
                   and r["action"] == "move"), None)
    rec_entry = next((r for r in trace if r["phase"] == "recovery"), None)
    out = {
        "reached_b7_true": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace), "replans": replans,
        "waits": sum(waits_by_phase.values()),
        "waits_by_phase": waits_by_phase,
        "static_blocked_hits": static_hits,
        "max_error_moving_m": round(max(moving_err), 3) if moving_err else None,
        "max_error_held_m": round(max(held_err), 3) if held_err else None,
        "resume_t": resume["t"] if resume else None,
        "resume_error_m": resume["error_m"] if resume else None,
        "recovery_entry_error_m": rec_entry["error_m"] if rec_entry else None,
        "checker_reasons": reasons,
        "checker_pass": not reasons and static_hits == 0,
    }
    if ekf_arm:
        out["max_sigma_est_moving_m"] = max(
            (r["sigma_est_m"] for r in trace if r["action"] == "move"),
            default=None)
        out["max_sigma_est_m"] = max(r["sigma_est_m"] for r in trace)
        out["loss_steps_moved"] = sum(
            1 for r in trace
            if r["phase"] == "loss" and r["action"] == "move")
    return out


raw_trace, raw_replans = run_raw_arm()
ekf_trace, ekf_replans = run_ekf_arm()
raw = summarize(raw_trace, raw_replans, ekf_arm=False)
ekf = summarize(ekf_trace, ekf_replans, ekf_arm=True)

bars = {
    "reaches_b7_true_pose": ekf["reached_b7_true"],
    "zero_static_hits": ekf["static_blocked_hits"] == 0,
    "never_moves_sigma_est_gt_1p0m": (
        ekf["max_sigma_est_moving_m"] is not None
        and ekf["max_sigma_est_moving_m"] <= STOP_SIGMA_M),
    "waits_lt_22_raw_gps_arm": ekf["waits"] < raw["waits"],
    "max_error_while_moving_le_1p5m": (
        ekf["max_error_moving_m"] is not None
        and ekf["max_error_moving_m"] <= 1.5),
    # Resume bar grades a hold->resume transition. If the EKF arm
    # never held, there is no resume to grade; recovery-entry error
    # is reported and max_error_while_moving covers the risk.
    "resume_error_le_0p30m_or_never_held": (
        ekf["waits"] == 0
        or (ekf["resume_error_m"] is not None
            and ekf["resume_error_m"] <= RESUME_SIGMA_M)),
    "step_cost_le_raw_plus_30": ekf["steps"] <= raw["steps"] + 30,
    "independent_checker_pass": ekf["checker_pass"] and raw["checker_pass"],
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "one_variable": ("estimator: raw GPS + phase hold (baseline arm) vs "
                     "wheel-odometry EKF + covariance gate; yard/planner/"
                     "fault schedule/checker fixed"),
    "true_pose": "checker only; planner receives believed/estimate only",
    "estimator": {
        "state": "[x,y,vx,vy]", "odom_sigma_m_per_step_axis": ODOM_SIGMA_M,
        "gps_r_floor_m": GPS_R_FLOOR_M, "rng_seed": RNG_SEED,
        "stale_fix": "rejected by age, predict only",
        "fence": "linear grid motion/measurement: EKF reduces to KF here"},
    "raw_gps_arm_dec20_reproduction": raw,
    "ekf_arm": ekf,
    "trade": {
        "waits_bought_back": raw["waits"] - ekf["waits"],
        "steps_saved": raw["steps"] - ekf["steps"],
        "static_hits": ekf["static_blocked_hits"],
        "loss_steps_driven_on_dead_reckoning": ekf["loss_steps_moved"],
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": ekf["checker_pass"] and raw["checker_pass"],
    "trace_ekf_arm": ekf_trace,
}
out = Path(__file__).resolve().parent / "gps-ekf-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print({k: v for k, v in res.items() if k != "trace_ekf_arm"})
print("Wrote gps-ekf-results.json - send this file back.")
