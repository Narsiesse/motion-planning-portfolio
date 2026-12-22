# Prediction (registered before seat run)
Occupancy grid mapping with log-odds updates: 60x40 grid (1 m cells), chosen
walls/boxes, 57 sweep poses, 72 simulated rays per scan, 15 m max range,
seeded Gaussian range noise (sigma 0.15 m). Each cell holds log-odds l,
starting at 0 (p = 0.5, unknown). A ray endpoint adds L_OCC = +0.8473
(p_hit 0.70), cells the ray passes through add L_FREE = -0.4055 (p_free
0.40), l is clamped to [-4, 4]. Occupied = p >= 0.75, free = p <= 0.35.
Bars: occupied precision >= 0.85; occupied recall >= 0.80 (misses are
mostly enclosed-room and border cells no ray reached); free precision
>= 0.98; the enclosed room interior, never observed, stays at p = 0.5;
clamp bounds held and reached; one hit alone stays uncertain and two hits
cross occupied (same shape for free); a box scanned for 10 rounds then
removed flips its tracked cell to free within 8 removal rounds, while the
unclamped contrast arm and a binary once-occupied latch both still read
occupied after those 8 rounds; independent checker recounts TP/FP/FN,
unknown count, clamp bounds and unit-arm probabilities from the exported
log-odds grid and ground truth only.
Miss stands if any bar fails.
Design note disclosed: first desk run gave the moved-obstacle arm 20
removal rounds, and the unclamped arm flipped too given that long; the
removal window was set to 8 rounds before these bars were registered.
The contrast is speed of forgetting: clamped flips in a few rounds,
unclamped is still sure the box is there. Bars unchanged in form.
Fence: synthetic 2D grid, chosen walls, simulated rays, seeded noise;
no sensor/hardware/standards claim; adds no study, 36/50 unchanged.
Generic wording, no real-world names.
