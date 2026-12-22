# Prediction (registered before seat run)
Particle filter localization: 2D square loop, 160 steps at 2 Hz (80 s),
odometry 2% fast with an unmodelled +0.006 rad/s yaw bias, 8 known
asymmetric landmarks, range-only measurements (sigma 0.25 m), filter
likelihood sigma inflated to 0.5 m, systematic resampling when effective
sample size drops below N/2. Four arms on shared noise streams per seed,
5 seeds paired: dead reckoning, PF 50 particles tracked init, PF 500
tracked init, PF 2000 global init (particles spread over the whole
40x40 m map, no starting pose; roughening jitter + 5% uniform injection
on resample). Global arm judged late (steps >= 60, after convergence).
Bars: dead reckoning mean RMS > 2 m (drift is real); PF500 mean RMS
< 0.3 m and below dead reckoning / 10; PF50 mean RMS above PF500
(contrast arm - fewer particles, coarser cloud) yet still < 0.4 m;
global PF2000 every-seed late RMS < 0.4 m, mean late RMS < 0.25 m,
every-seed final error < 0.5 m; PF500 resampling fires every seed
(ESS min < 250); independent checker recounts RMS/late/final/max from
exported rounded traces.
Miss stands if any bar fails.
Design notes disclosed: first desk runs used symmetric landmarks - range
sets were mirror-identical, so the global cloud locked onto wrong modes
(3 of 5 seeds lost, late RMS up to 37 m); landmarks were made asymmetric
before bars were registered. Filter likelihood sigma 0.35 m also starved
the global cloud (ESS collapsed to ~1, wrong-mode lock); inflated to
0.5 m plus jitter/injection before registration. Bars unchanged in form.
Fence: synthetic 2D, known landmark map, range-only, chosen
noise/bias/seeds, homemade particle filter; no sensor/hardware/
standards claim; adds no study, 36/50 unchanged.
