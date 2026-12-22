# Prediction (registered before seat run)
Costmap inflation tradeoff: A* on a 70x44 grid (1 m cells), Chebyshev obstacle
inflation radius r = 0..4 cells, two scenarios (clutter, offset narrow gap).
Bars: r0-r3 reach in both; r4 blocks the narrow gap (contrast arm, declared);
min clearance r3 > r0 in both and monotonic r0-r3; length r3 >= r0 in both;
independent checker recounts length/clearance/collision from exported paths.
Miss stands if any bar fails.
Design note disclosed: first desk run had the narrow gap centred on the
start-goal line, so clearance was already 4 m at r0 and the clearance bar
failed; the gap was offset before bars were registered here. Bars unchanged
in form.
Fence: synthetic 2D grid, chosen rectangles, homemade A*; no sensor/hardware/
standards claim; adds no study, 36/50 unchanged.
