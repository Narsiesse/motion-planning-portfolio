# Particle filter localization (3050)
Odometry drifts under a scale error and yaw bias; a cloud of pose guesses
(particles) is weighted by how well each guess predicts the landmark
ranges, resampled when the cloud degenerates, and propagated with the
noisy odometry. 50 vs 500 particles shows what cloud size buys, and the
2000-particle global arm starts with no idea where it is on the map and
must converge from ranges alone. Pure stdlib, no installs, ~15 s.
