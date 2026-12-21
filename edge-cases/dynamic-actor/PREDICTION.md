# Build 2 — Dynamic moving actor (3060 seat)
Registered Dec 18, 2026, before the 3060 run.
Plain words: a forklift crosses your path; planner re-plans every
step around it, truck waits if the ring reaches it.
Prediction: goal B7 reached, 0 collisions, 0 static-blocked hits,
min ego-actor distance >= 1.0 m, waits > 0 (actor actually
interacts). Fail bar: collision, no reach in 400 steps, or
min distance < 1.0 m = missed, reported as missed.
Fence: 1-cell actor, perfect knowledge, 1 m grid, replan every
step — not prediction, not real perception, not vehicle dynamics.
Desk smoke (deterministic, same on any seat): reached, 57 steps,
54 replans, 3 waits, min distance 1.0 m, 0 collisions.
Grade: (a) desk smoke ran here; seat run is the receipt.
Audit revision Dec 18: corner-cutting banned, swap/step-into collisions counted, min distance includes actor next cell, results beside script. Desk re-run: reached, 57 steps, 54 replans, 3 waits, min 1.0 m, 0 collisions. HONEST LABEL: deterministic (no randomness, seed N/A) — desk smoke already determines the seat result; seat run is a reproduction receipt, not a falsification test. Min distance 1.0 m = exactly adjacent, zero margin beyond the ring.
