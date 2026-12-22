"""MPC vs PID lateral control - synthetic, pure stdlib.
One variable: controller. Same plant, same scenarios, same actuator limits.
Plant: lateral error e, heading error psi, steer delta with rate limit + lag,
true wheelbase 4.2 m (MPC model uses 3.8 m - deliberate mismatch).
MPC: receding horizon N=24, dt=0.1 s, linearized bicycle + actuator state,
curvature preview, quadratic cost, exact finite-horizon DP (Riccati) solve
each step, steer clipped to +-0.5 rad. Homemade solver - not a commercial
or open-source NLP solver, no hardware claim.
PID: reactive, kp=0.2 ki=0.005 kd=0.9 on e/psi, no curvature preview
(preview is part of what MPC buys - disclosed, not hidden).
"""
import json, math, time

L_MODEL = 3.8
L_TRUE = 4.2
DT = 0.05
TAU = 0.15
V = 5.0
DIST = 140.0

def kappa(s, scen):
    if scen == 'sine': return 0.02 * math.sin(s * 2 * math.pi / 60.0)
    if scen == 'tight': return 0.06 if 30 < s < 70 else 0.0
    if scen == 'disturb': return 0.015 * math.sin(s * 2 * math.pi / 80.0)
    return 0.0

def disturb(s, scen):
    return 0.06 if scen == 'disturb' and 40 < s < 55 else 0.0

class PID:
    def __init__(self): self.i = 0.0
    def cmd(self, e, psi, s, scen, delta):
        self.i = max(-2.0, min(2.0, self.i + e * DT))
        return max(-0.5, min(0.5, -(0.2 * e + 0.005 * self.i + 0.9 * psi)))

def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
            for i in range(len(A))]
def mv(A, x):
    return [sum(A[i][k] * x[k] for k in range(len(x))) for i in range(len(A))]
def T(A): return list(map(list, zip(*A)))

class MPC:
    """Finite-horizon LQ MPC solved exactly by dynamic programming each step.
    State z=[e, psi, delta, u_prev]; cost sum e^2 + 20 psi^2 + 0.3 u^2
    + 5 (u-u_prev)^2 over N=24 steps of 0.1 s with curvature preview."""
    def __init__(self): self.N = 24; self.dt = 0.1; self.prev = 0.0
    def cmd(self, e, psi, s, scen, delta):
        N, dt = self.N, self.dt
        alpha = dt / (TAU + dt)
        A = [[1, dt*V, 0, 0], [0, 1, dt*V/L_MODEL, 0],
             [0, 0, 1-alpha, 0], [0, 0, 0, 0]]
        B = [[0], [0], [alpha], [1]]
        rd = 5.0
        Q = [[1,0,0,0],[0,20,0,0],[0,0,0,0],[0,0,0,rd]]
        R = 0.3 + rd; S = [0, 0, 0, -rd]
        P = [r[:] for r in Q]; p = [0.0]*4; K = kf = None
        for k in range(N-1, -1, -1):
            d = [0, -dt*V*kappa(s + V*dt*(k+1), scen), 0, 0]
            BtP = mm(T(B), P); denom = R + mm(BtP, B)[0][0]
            AtP = mm(T(A), P); AtPA = mm(AtP, A)
            AtPB = [sum(AtP[i][j]*B[j][0] for j in range(4)) for i in range(4)]
            g = [S[i] + AtPB[i] for i in range(4)]
            kf = (sum(B[i][0]*p[i] for i in range(4))/2 + mv(BtP, d)[0]) / denom
            K = [g[i]/denom for i in range(4)]
            P = [[Q[i][j] + AtPA[i][j] - g[i]*g[j]/denom for j in range(4)]
                 for i in range(4)]
            Atp = mv(T(A), p); AtPd = mv(AtP, d)
            p = [Atp[i] + 2*AtPd[i] - 2*g[i]*kf for i in range(4)]
        z = [e, psi, delta, self.prev]
        u = -sum(K[i]*z[i] for i in range(4)) - kf
        u = max(-0.5, min(0.5, u))
        self.prev = u
        return u

def run(name, scen):
    e = 1.5 if scen == 'step' else 0.0
    psi = s = delta = 0.0
    ctrl = PID() if name == 'pid' else MPC()
    trace = []; t0 = time.time(); steps = 0
    while s < DIST:
        cmd = ctrl.cmd(e, psi, s, scen, delta); steps += 1
        nd = max(delta - 0.6*DT, min(delta + 0.6*DT, cmd))
        nd = delta + (nd - delta) * (DT / TAU)
        trace.append((s, e, psi, cmd, delta, nd))
        delta = nd
        e += DT * V * math.sin(psi)
        psi += DT * (V/L_TRUE * math.tan(delta) - V*kappa(s, scen) + disturb(s, scen))
        s += V * DT
    ms = (time.time() - t0) / steps * 1000.0
    return trace, e, ms

def metrics(trace, final_e, ms):
    es = [r[1] for r in trace]
    return {
        'max_crosstrack_m': round(max(abs(x) for x in es), 3),
        'rms_crosstrack_m': round(math.sqrt(sum(x*x for x in es)/len(es)), 3),
        'final_e_m': round(final_e, 3),
        'sat_events': sum(1 for r in trace if abs(r[3]) >= 0.499),
        'max_cmd_rad': round(max(abs(r[3]) for r in trace), 3),
        'max_steer_rate': round(max(abs(r[5]-r[4])/DT for r in trace), 3),
        'smoothness_total_rad': round(sum(abs(trace[i][5]-trace[i-1][5])
                                          for i in range(1, len(trace))), 3),
        'compute_ms_per_step': round(ms, 3),
    }

def checker(trace, m):
    """Independent recount from trace rows."""
    es = [r[1] for r in trace]
    return (abs(max(abs(x) for x in es) - m['max_crosstrack_m']) < 0.001 and
            abs(math.sqrt(sum(x*x for x in es)/len(es)) - m['rms_crosstrack_m']) < 0.001 and
            sum(1 for r in trace if abs(r[3]) >= 0.499) == m['sat_events'] and
            max(abs(r[3]) for r in trace) <= 0.5 + 1e-9)

def main():
    print('MPC vs PID lateral control - 3050')
    results = {}; traces = {}
    for scen in ['sine', 'tight', 'step', 'disturb']:
        for name in ['pid', 'mpc']:
            trace, final_e, ms = run(name, scen)
            m = metrics(trace, final_e, ms)
            results[f'{scen}_{name}'] = m; traces[f'{scen}_{name}'] = trace
            print(f'[LAP] {scen}_{name}', m)
    r = results
    bars = {
        'both_final_e_lt_0p6_sine_tight_disturb': all(
            abs(r[f'{sc}_{c}']['final_e_m']) < 0.6
            for sc in ['sine','tight','disturb'] for c in ['pid','mpc']),
        'both_step_final_e_lt_0p1': all(
            abs(r[f'step_{c}']['final_e_m']) < 0.1 for c in ['pid','mpc']),
        'mpc_rms_lt_pid_rms_all': all(
            r[f'{sc}_mpc']['rms_crosstrack_m'] < r[f'{sc}_pid']['rms_crosstrack_m']
            for sc in ['sine','tight','step','disturb']),
        'mpc_maxct_lt_pid_tight_disturb': all(
            r[f'{sc}_mpc']['max_crosstrack_m'] < r[f'{sc}_pid']['max_crosstrack_m']
            for sc in ['tight','disturb']),
        'cmd_within_0p5_all': all(m['max_cmd_rad'] <= 0.5 for m in r.values()),
        'steer_rate_within_0p6_all': all(m['max_steer_rate'] <= 0.601 for m in r.values()),
        'mpc_compute_lt_25ms_step': all(
            r[f'{sc}_mpc']['compute_ms_per_step'] < 25.0
            for sc in ['sine','tight','step','disturb']),
        'checker_recount_ok': all(checker(traces[k], r[k]) for k in r),
    }
    out = {'status': 'OK' if all(bars.values()) else 'BAR_MISS',
           'arms': results, 'bars': bars,
           'checker_pass': bars['checker_recount_ok'],
           'prediction_pass': all(bars.values()),
           'fence': 'synthetic lateral model, chosen gains/weights, homemade DP solver, '
                    'curvature preview is part of MPC arm, no hardware/solver-library claim'}
    print(json.dumps(out, indent=1))
    with open('mpc-pid-results-dec21.json', 'w') as f:
        json.dump(out, f, indent=1)
    print('Wrote mpc-pid-results-dec21.json - send this file back.')

if __name__ == '__main__':
    main()
