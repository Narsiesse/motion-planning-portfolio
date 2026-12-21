# Prediction — full-loop stage export (registered Dec 20, 2026, before seat run)

One variable: stage export + handoff checker + first-query latency added
to the existing yard planner. Yard, planner, checker bars unchanged.

## Bars

1. Chain lengths sum to 9,987.4 m within 0.05 m (787.4 + 4,600 + 4,600).
2. Handoffs chain closed: each stage end node = next stage start node,
   final end = first start. Zero handoff breaks.
3. Claim gate stays BLOCKED: no new loop total claimed (overlap unknown,
   boundaries unpinned, 0.1 km leg displays vs 0.1 m total).
4. Every yard query path passes the independent checker (endpoints,
   adjacency, no blocked cell, recomputed cost).
5. First-query (cold, no warmup) latency reported separately per query
   and < 50 ms each on the 3050.
6. Steady-state median latency < 10 ms per query (registered bar from
   the Dec 20 latency build; medians were 0.281 / 3.483 / 1.036 ms).
7. First-query / steady-median ratio reported, whatever it is; a ratio
   over 10x is a finding (warm-up cost), not a bar move.

Miss stands, bars unchanged. Fence: grid yard queries + model chain
arithmetic; road legs are model estimates, not driven/simulated here;
no hardware or field claim.
