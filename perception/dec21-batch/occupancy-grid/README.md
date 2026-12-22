# Occupancy grid mapping, log-odds (3050)
Each grid cell keeps a log-odds score: ray endpoints push it toward
occupied, cells a ray passes through push it toward free, and the score
is clamped so old certainty can still be forgotten when an obstacle
moves. Pure stdlib, no installs. Prints an ASCII map (# occupied,
. free, ? unknown) and writes occupancy-grid-results-dec21.json.
