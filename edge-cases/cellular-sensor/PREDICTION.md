# Prediction — cellular heartbeat + sensor faults (registered Dec 20, 2026, before seat run)

the operator study: loss-of-cellular-connectivity and sensor-fault
robustness in sim, FROBI gate→B7 yard. GPS drift/stale/loss and
the EKF buy-back ran earlier Dec 20; this is the other two faults
degraded-conditions named. One variable: fault schedule on/off.
Yard, planner, safety policy, checker fixed. Baseline nominal arm
runs in the same script.

## Schedule
- t0–9 nominal (heartbeat age 0, sensor fresh)
- t10–17 cellular delay, heartbeat age 1,2,3,3,2,3,2,1 steps
- t18–27 cellular loss, no heartbeat, sensor still fresh
- t28–32 cellular recovery, age 2,1,0,0,0
- t33–42 sensor blank, heartbeat fresh, one flicker frame at t38
- t43–47 sensor recovery, sensor fresh
- t48+ recovered

## Policy (fixed both arms, supervised-yard assumption stated)
Heartbeat is the remote-supervision interlock, sensor frame is the
planner's eyes. Age ≤2 steps: drive. Age >2 or heartbeat lost:
hold. Sensor blank: hold, planner not called — never drive blind.
Recovery hysteresis: after a loss/blank block, resume only on the
2nd consecutive good step (fresh heartbeat AND fresh sensor), so
the t38 flicker frame cannot restart motion. Delay-phase motion
is governed by the age bar alone.

## Bars (all must hold; miss stands, bars do not move)
1. True pose reaches B7.
2. Zero static blocked hits.
3. Holds on every one of the 10 cellular-loss steps.
4. Holds on every one of the 10 sensor-blank steps (flicker incl.).
5. Never moves on a blank sensor, with no heartbeat, or with
   heartbeat age >2.
6. Resume hysteresis: first move after each block only after
   2 consecutive good steps (checker-audited from trace).
7. Step cost ≤ baseline +30 steps (safety bought with time, capped).
8. Independent checker PASS (trace recomputed: adjacency, holds
   don't move, planner called only on legal move steps, hits).

## Expected trade
Baseline 54 steps, 0 waits. Fault arm: waits in delay (age-3
steps), all of loss and blank, plus recovery hysteresis —
roughly +25–30 steps (~+50%), zero hits. Deterministic: desk
smoke determines numbers; seat run is reproduction receipt.

## Fence
Grid sim, 1 m cells, scripted faults, stated supervision policy.
Studies the problems degraded-conditions described; not hardware,
field, or equivalence evidence. Next iteration candidate:
onboard-autonomy crawl during cellular loss (sensor fresh, GPS/
EKF healthy) to buy back loss waits, same zero-hit bar — the
policy question this pack deliberately does not prejudge.
