# Build 3 — Localization offset injection (Mac/VM seat)
Registered Dec 18, 2026, before the Mac run.
Plain words: GPS/localization is off by a fixed amount; truck
drives the planned line shifted; checker on the true map counts
blocked-cell hits. His measured numbers anchor it: mean 0.30 m,
worst 1.42 m.
Prediction: 0.30 m offsets pass all directions (0 hits); 1.42 m
fails in at least one direction; north (+y) most forgiving.
Fail bar: any 0.30 m hit, or 1.42 m passing everywhere = missed.
Fence: constant offset, cell-centre points, grid model — not
drift over time, not footprint/articulation, not real GPS.
Desk smoke (deterministic): 0.30 m all pass; 1.42 m hits E/W/S,
passes N. Grade: (a) desk smoke ran here; seat run is receipt.
Audit revision Dec 18: corner-cutting banned, driven segment sampled every 0.05 m (not just cell centres), results beside script. Desk re-run: 0.30 m all pass; 1.42 m hits E/W/S, passes N (segment hits now counted per segment). HONEST LABEL: deterministic, seed N/A — seat run is reproduction receipt, not falsification.
