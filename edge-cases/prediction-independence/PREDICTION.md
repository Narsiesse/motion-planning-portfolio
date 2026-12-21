# Prediction — independence test, spike parameters fixed (registered Dec 21, 2026, before seat run)

Seat: 3050. Misses stand; bars do not move after the run.

## What is being tested

The residual-spike build chose its parameters (threshold 0.60 cell,
gain 1.2, decay 0.85) at desk on one deterministic scenario, then
reproduced them at seat: turn coverage h=4 0.657 → 0.857. That does
not prove the parameters generalize. This build holds **every
parameter fixed** — tracker α=0.6/β=0.3, σ_obs=0.15, σ_v=0.15, H=4,
threshold/gain/decay, tube rule, warm-up, scoring rule — and changes
only what the parameters were never chosen on:

- **5 new observation-noise seeds:** 20261222–20261226.
- **6 new actor geometries:** straight control x=40; early-east;
  late-west; southbound-west; S-double-turn; eastbound-south.
  None equals the Dec 20/21 straight or turn path.
- 60 arms: 6 geometries × 5 seeds × baseline/spike. Ego gate → B7,
  A* replan every step. True actor pose is checker-only. Coverage is
  pooled from checker counts (covered/scored), never averaged ratios.

## Registered bars

1. All 60 arms reach B7.
2. Zero collisions and zero static-blocked hits in every arm
   (checker-recomputed from trace, swap-crossing counts).
3. Sigma-formula audit with the fixed parameters, every arm.
4. Forecast centres unchanged baseline vs spike in all 30 pairs
   (mean error and scored counts identical). Only σ moves.
5. Spike fires in every turn geometry: max spike_state > 0.5.
6. **Turn pooled spike coverage h=4 ≥ 0.85** — the same bar the
   original scenario met at 0.857 — and greater than pooled baseline.
7. Turn pooled spike coverage ≥ 0.85 at every horizon.
8. Every turn geometry pooled spike coverage h=4 ≥ 0.80, and every
   turn geometry beats its own baseline at h=4. No geometry is
   carried by the pool.
9. Straight control pooled spike coverage h=4 ≥ 0.95.
10. Spike-arm min ego–actor distance ≥ 1.41 m in every arm.
11. Steps cost bounded: turn mean spike ≤ baseline + 10; straight
    mean spike ≤ baseline + 5. Trade reported either way.

## Desk smoke disclosure (grade a, before seat)

Desk smoke ran the identical deterministic code end-to-end. Result:
**bars 6, 7, and 10 miss at desk** — turn pooled coverage h=4
0.6062 baseline → **0.8196 spike** (795/970), below the 0.85 bar;
all-horizon pooled spike 0.9254/0.8853/0.8523/0.8196; worst spike
min distance 1.0 m (S-double-turn). Every turn geometry still
reached ≥ 0.80 and beat its baseline; straight control 1.0; zero
collisions/static hits; all 60 arms reached B7. Bars were **not**
lowered after seeing this. The seat run reproduces this graded
result on the 3050; a miss reproduced is the finding — parameters
generalize partially, not to the original bar. Retuning gain would
be a new build needing fresh seeds/geometries for its own
independence test.

## Fence

Grid simulation, one actor, chosen noise/uncertainty values,
constant-velocity forecast centres. Independence here means fixed
parameters across unseen seeds/geometries inside this simulator
only. Not hardware, field, or equivalence evidence.
