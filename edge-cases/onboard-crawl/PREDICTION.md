# Prediction — onboard-autonomy crawl in cellular loss (registered Dec 20, 2026, before seat run)

One variable: cellular-loss policy, hold vs crawl. Same yard,
gate→B7 route, planner, fault schedule, sensor-blank policy,
resume hysteresis, checker. Nominal and hold arms run in-script;
hold arm reproduces the earlier cellular/sensor build (81 steps,
27 waits, 0 hits/illegal).

## Schedule (unchanged)
- t0–9 nominal; t10–17 heartbeat delay ages 1,2,3,3,2,3,2,1
- t18–27 cellular loss, no heartbeat, sensor fresh
- t28–32 recovery ages 2,1,0,0,0
- t33–42 sensor blank, one flicker frame t38
- t43–47 sensor recovery; t48+ recovered

## Crawl policy (the one change)
During cellular loss only, with a fresh sensor frame, onboard
autonomy may move 1 cell every 3 steps, at most 4 crawl moves in
the 10-step block. Sensor blank still holds, planner not called.
Heartbeat age >2 still holds. Normal resume needs 2 consecutive
good steps. Question: how many waits does bounded onboard
autonomy buy back at the same zero-hit / zero-illegal bar?

## Bars (all must hold; miss stands, bars do not move)
1. Crawl arm reaches B7 true pose.
2. Zero static blocked hits. 3. Zero illegal moves (checker-audited:
   blank-sensor moves, stale-heartbeat moves, non-crawl moves with
   no heartbeat, crawl outside loss, cadence/budget violations,
   resume without hysteresis, planner called during hold).
4. Crawl moves within budget/cadence (≤4, ≥3 steps apart).
5. Holds every sensor-blank step (10, flicker included).
6. Waits strictly fewer than hold arm. 7. Steps strictly fewer.
8. Independent checker PASS all arms.

## Expected trade
4 crawl moves inside the loss block, plus the recovery-hysteresis
waits they displace, buy back about 7 waits/steps vs hold
(81→~74 steps, 27→~20 waits), zero hits/illegal kept.
Deterministic: desk smoke determines numbers; seat is receipt.

## Fence
Grid sim, 1 m cells, scripted faults, stated crawl policy.
Process evidence only; no hardware, field, or equivalence claim.
Crawl legality here is a policy choice being priced, not a
safety approval for unsupervised operation.
