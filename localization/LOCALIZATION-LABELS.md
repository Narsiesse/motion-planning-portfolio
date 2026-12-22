# Localization labels (LOC-A to LOC-E) - Dec 22, 2026

Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt - Faint, Still, Rare: night, winter, small animals. 36/50 unchanged. Graded loop 9,987.4 m unchanged. No retune. Misses stand. No hardware claim.


No bare localization numbers. Every number carries label, build,
bar, source, verdict. Five tests, five questions; combining them
is the named error this table prevents.

| Label | Test | Numbers | Bar | Verdict |
|---|---|---|---|---|
| LOC-A yard estimator v5 | Yard estimate vs taped/surveyed witnesses | max 1.42 m, mean 0.30 m, final 0.07 m | max <= 1.0 m stretch bar | MISS on max, stands |
| LOC-B offset injection | Fixed shift injected into believed position | 0.30 m passes all directions; 1.42 m north pass, east/west/south fail | registered prediction | PASS; injected offset, not estimator error |
| LOC-C GPS-outage EKF | Odometry EKF + gate vs raw GPS, scripted drift/stale/loss | 0 waits vs 22 raw, max moving error 0.62 m | max moving error <= 1.5 m, all 8 bars | PASS |
| LOC-D synthetic EKF | EKF vs dead reckoning/GPS-only, synthetic unicycle | nominal RMS 0.212 m, dropout endpoint 0.171 m, gated outlier RMS 0.207 m | RMS < 0.5 m, dropout endpoint < 1.0 m | PASS |
| LOC-E particle filter | Particle filter, synthetic landmark map | PF500 RMS 0.133 m, global PF2000 late RMS 0.111 m | registered RMS bars | PASS |

Fences: LOC-A is measured yard geometry; LOC-B/C/D/E are
simulation/model tests. No hardware claim. LOC-A miss does not
contaminate LOC-C/D/E passes; they do not erase it. Count 36/50
and graded loop 9,987.4 m unchanged. LOC-A/D source JSONs not
yet filed: record-verified grade (b). LOC-B/C/E grade (a).
Full record: `localization/LOCALIZATION-LABELS.md`.

Interview sentence: LOC-A mean 0.30 m, final 0.07 m, worst 1.42 m vs 1.0 m stretch bar, miss standing; LOC-B/C/D/E are separate synthetic tests with separate bars.
