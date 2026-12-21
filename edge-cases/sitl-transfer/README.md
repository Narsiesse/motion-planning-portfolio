# SITL transfer (synthetic)
Same pure-pursuit controller on a 140 m sine lane, six arms: ideal direct,
SITL nominal, SITL degraded unmitigated/mitigated, SITL link-loss
unmitigated/mitigated. SITL interface = command delay queue, steering rate
limit 0.6 rad/s + actuator lag, jerk-limited accel, 10 Hz noisy pose
feedback, dropout/link-loss windows. Mitigation = predict state forward by
delay+feedback age, steering gain derate, longer lookahead, cruise cap,
watchdog stop when feedback is stale >0.45 s, resume on recovery.
Interview sentence (labelled synthetic): "I transferred the same controller
from an ideal interface to a SITL interface with delay, rate limits, noisy
feedback and link loss, measured where it broke, and graded the mitigation
and watchdog recovery against registered bars."
Fence: synthetic SITL only; chosen impairments; no hardware, HIL, or
vehicle claim. Pure stdlib, deterministic seed.
