# Prediction — GPS drift/stale/loss/recovery (registered Dec 20, 2026, before seat run)

the operator study: degraded GPS / loss robustness in sim, FROBI gate→B7 yard.
True pose checker-only; planner receives believed pose only.
One variable: fault schedule on/off. Yard, planner, safety policy,
checker fixed. Baseline nominal arm runs in the same script.

## Schedule
- t0–9 nominal, t10–19 drift south 0.1 m/step to −1.0 m,
  t20–29 stale (frozen fix, age grows), t30–39 loss (no fix),
  t40–44 recovery (offset −0.8→0), t45+ recovered.
- South drift because Dec 20 localization seat run: 0.30 m passes
  all directions, 1.0 m south fails, north most forgiving.

## Policy (fixed both arms)
Drift: drive while sigma ≤1.0 m. Stale: 1 grace step, then hold.
Loss: hold every step. Recovery: hold until sigma ≤0.30 m, resume.

## Bars (all must hold; miss stands, bars do not move)
1. True pose reaches B7.
2. Zero static blocked hits.
3. Holds on every one of the 10 loss steps (never drives blind).
4. Max true-vs-believed error while moving ≤1.5 m
   (1.0 m drift + one stale detection-latency step).
5. Resume error ≤0.30 m (proven-pass localization bar).
6. Step cost ≤ baseline +30 steps (safety bought with time, capped).
7. Independent checker PASS (trace recomputed: adjacency, holds,
   static hits, planner-input = believed pose only).

## Expected trade
Baseline ~54 steps, 0 waits. Fault arm: waits through stale/loss/
recovery, roughly +20–25 steps (~+40%), zero hits. Deterministic:
desk smoke determines numbers; seat run is reproduction receipt.

## Fence
Grid sim, 1 m cells, scripted fault. Studies the problem the operator/
the institute described; not hardware, field, or equivalence evidence.
Next iteration candidate: wheel-speed dead reckoning / EKF through
the outage to buy back waits (feed idea Dec 20), graded same bars.
