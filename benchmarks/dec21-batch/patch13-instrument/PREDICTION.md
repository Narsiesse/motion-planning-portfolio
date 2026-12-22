# Prediction (registered before seat run)
Patch 12 graded 3 of 5, bars unchanged: PN-2 endpoint 0.598 m (bar 0.5)
MISSED, PN-4 max crosstrack 1.309 m (bar 1.0) MISSED, PN-5 time 152.2 s
(bar 180) HELD. Question for Patch13: one cause or two?
Instrument: pure-pursuit vehicle, 67.15 m bent path (plan-length scale
only), baseline lookahead 4.0 m / goal tolerance 0.6 m / vmax 0.5 m/s.
One variable per arm: lookahead 1.5 only; goal tolerance 0.25 only; both;
frame offset (+0.36,+0.995) only; vmax 0.35 only. Plus lookahead and
goal-tolerance sweeps. Independent checker recounts crosstrack/travel
from traces.
Prediction: baseline misses both PN-2 and PN-4 in instrument scale;
lookahead-only fixes crosstrack not endpoint; goal-tolerance-only fixes
endpoint not crosstrack; both together pass PN-2/PN-4 and stay under
the PN-5 180 s bar (time is the price); frame offset worsens endpoint
with crosstrack unchanged; slowing alone does not fix crosstrack.
Miss stands; bars do not move.
Fence: synthetic instrument, desk-chosen path/parameters, not a
reproduction of the Patch 12 run, no claim about its actual cause.
Seat run is reproduction of this instrument, not an independent sample.
