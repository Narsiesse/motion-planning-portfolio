# Probabilistic prediction — Gaussian + Monte Carlo multimodal vs CV rule
Closes the "prediction is behaviour rules, not probabilistic modelling" gap at
instrument scale: three predictors graded on identical synthetic trials —
(A) deterministic constant-velocity, (B) Gaussian CV with horizon-growing
covariance (NLL + 90% ellipse coverage), (C) Monte Carlo multimodal intent
sampling (continue/stop/turn-left/turn-right, 300 samples).

Metrics: ADE/FDE, best-of-K minADE/minFDE (standard multimodal metric — note
best-of-K is optimistic by construction; the MC mean trajectory is also
reported and is worse than CV, because the mean of modes is not a mode),
coverage calibration, conflict-zone occupancy Brier score, and an ego yield
decision with a threshold sweep (near-misses vs false yields).

Desk results (grade a, fresh-unzip smoke): CV FDE 4.254 m vs MC minFDE
0.121 m; maneuver CV FDE 9.135 m; MC coverage90 0.892 (stated 90%, measured
89.2% — calibrated); Gaussian coverage90 only 0.625 (unimodal, under-covers
maneuvers — the honest contrast); Brier rule 0.240 / Gaussian 0.427 / MC
0.116; yield operating point at p>0.25: near-miss 13 = rule 13, false yields
81 < rule 83 (thin margin, stated plainly).

Fence: synthetic agents, desk-chosen intent probabilities/noise/geometry;
world and predictor share the intent distribution by design. No learned
model, no real dataset, no hardware claim. Interview sentence: "I graded a
probabilistic predictor the same way as the planner — calibration and Brier
score against a deterministic baseline, misses standing; the unimodal
Gaussian under-covered maneuvers at 62.5% for a stated 90% region, which is
why the multimodal sampler earns its place."
