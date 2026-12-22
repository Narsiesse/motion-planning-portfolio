# Prediction - one-loop integration (3050) - registered before seat run

One run, five scenarios, the whole loop in one place:
sensor observation (with dropout hold) -> Monte Carlo probabilistic
prediction of a crossing actor -> A* planner reference -> pure-pursuit
controller with yield and dropout speed cap -> independent checker
recounting endpoint / crosstrack / clearance / actor distance from the
saved trajectories only.

Scenarios: nominal; crossing actor; crossing + 2 s sensor dropout;
localization drift with 10 s correction; same drift uncorrected
(contrast arm, excluded from the all-scenario bars).

## Bars (miss stands, no retune after seat run)
- endpoint < 1.0 m, all core scenarios
- min obstacle clearance > 0.4 m, all core scenarios
- min actor distance > 1.5 m, crossing scenario
- max crosstrack < 2.5 m, all core scenarios
- drive time < 180 s, all core scenarios
- yield time > 0.5 s, crossing scenario
- dropout speed capped (<= 1.6 m/s once settled in dropout)
- drift correction helps: corrected crosstrack < uncorrected crosstrack
- independent checker recount agrees within 0.01 m

## Fence
Synthetic world, chosen parameters, homemade A* / Monte Carlo /
pure pursuit. No hardware, real sensor, learned model, or real-world
claim. This integrates separately graded pieces into one loop story;
it adds no study. Count stays 36/50.
