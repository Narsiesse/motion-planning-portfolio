# Patch13 instrument — endpoint vs crosstrack
Separates the two Patch 12 misses (PN-2 endpoint, PN-4 crosstrack)
into one-variable arms before Patch13 touches the real stack:
lookahead (corner cutting), goal tolerance (terminal stop), frame
offset, and speed. Reading and bars are in PREDICTION.md; results in
patch13-instrument-results-dec21.json.
Interview sentence: "Patch 12 missed endpoint and crosstrack; instead
of tuning blind I built an instrument that changed one knob at a time
and showed the two misses are separable — lookahead drives crosstrack,
terminal tolerance drives endpoint, and slowing down fixes neither."
