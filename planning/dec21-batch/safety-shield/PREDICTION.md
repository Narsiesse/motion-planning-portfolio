# Prediction - braking safety shield (3050, Dec 21)

Registered before the seat run. A miss stands as a miss.

Question: does a physics-based braking shield stop in time where a
fixed-distance trigger does not, without braking on a clear road?

Shield rule: brake when gap <= v*latency + v^2/(2*a) + margin,
where a = mu*9.81 (chosen friction), margin = 2.0 m.
Contrast arm: brake only when gap <= 8.0 m, same latency and friction.
Stationary obstacle, ego at cruise speed, dt = 0.01 s.

Scenarios: dry (8 m/s, mu 0.70, latency 0.2 s, gap 30 m),
wet (8, 0.35, 0.2, 30), icy (5, 0.15, 0.3, 30),
fast (12, 0.50, 0.4, 50), clear (8, 0.70, 0.2, gap 200, 12 s cap).

Bars:
1. Shielded: zero collisions in dry/wet/icy/fast.
2. Shielded: final/min gap >= 1.5 m in dry/wet/icy/fast.
3. Contrast arm collides in wet, icy, and fast (fixed 8 m is too late).
4. Contrast arm does not collide in dry (contrast is not rigged to
   fail everywhere).
5. Clear road: shield never triggers (no false brake).
6. Independent checker recounts min gap from each trace and
   recomputes analytic required distance; agreement required.

Fence: synthetic 1-D longitudinal model, chosen mu/latency/margin,
stationary obstacle, no sensor/perception/hardware claim, no
regulatory or standards claim. Adds no study; 36/50 unchanged.
Generic wording only.
