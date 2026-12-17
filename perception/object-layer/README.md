# Object Layer

This notebook builds the object layer for the drive segment between two yards in two levels: a ground-truth layer of surveyed route objects, each with a behaviour rule, and a simulated perception layer that registers objects by channel and range. A checker grades the perceived layer against the truth layer. The route length is 5060 m.

Result: in the main pass, 27 of 27 truth objects appeared in the perceived layer — 2 inferred and 0 missed. In the forced case with the sign channel disabled, 19 were perceived and 8 were missed.

Entry point: `object-layer-level1-2.ipynb`.
