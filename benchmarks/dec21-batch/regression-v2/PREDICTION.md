# Prediction - registered before seat run
26 cases: 14 Dec-20 edge cases + 12 Dec-21 cases (dynamics traction,
SITL transfer, HAL synthetic SocketCAN, log replay, latency jitter,
degraded combined, prediction spike/multi/tubecap/independence/retune,
Rule of Nines 36/50 writeup recompute).
Prediction: every case reproduces its registered status - 23 pass,
3 expected-miss standing (prediction tubecap tuning arm, independence,
retune tuning arm; fresh-seed passes inside those cases do not erase
the tuning misses). Suite PASS = 26/26 status matches, recount agrees.
A case flipping either way is a finding, not a silent update.
Fence: synthetic/sim cases, chosen parameters; no hardware claim.
Count 36/50 unchanged; this suite adds no study.

v2: same prediction/bars; encoding fix only (see README).
