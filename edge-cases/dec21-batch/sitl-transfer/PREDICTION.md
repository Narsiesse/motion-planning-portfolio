# Prediction (registered before seat run)
Same controller transferred ideal-direct -> SITL interface. One variable per
arm pair: interface impairments (command delay, actuator rate limit + lag,
10 Hz noisy feedback, dropouts, link loss) / mitigation (state prediction
forward by delay+age, gain derate, longer lookahead, speed cap, watchdog
stop on stale feedback >0.45 s).
Bars: ideal reaches/stops crosstrack<1 m; SITL nominal (0.12 s delay)
reaches/stops crosstrack<1.5 m; measured mean command delay matches set
delay (interface really in loop); steering rate limit respected in SITL
arms; degraded (0.36 s delay, noise, dropouts) unmitigated crosstrack
>3x nominal; degraded mitigated crosstrack < unmitigated and <1.5 m,
reaches/stops; link loss (3 s) mitigated blind distance < unmitigated,
watchdog fires, stops then resumes and reaches/stops; checker recounts
crosstrack/blind/steer-rate from traces. Miss stands.
Fence: synthetic SITL, chosen impairments, no hardware/HIL/vehicle claim.
Desk-chosen parameters; seat run is reproduction, not independent sample.
