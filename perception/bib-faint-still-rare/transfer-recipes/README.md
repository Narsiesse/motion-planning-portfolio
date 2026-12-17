# Arm 8 — Transfer: a pretrained base and its tuning runs

This folder holds the transfer study: a nuScenes-trained PointPillars-MultiHead detector (OpenPCDet `cbgs_pp_multihead`) evaluated zero-shot on CADC winter data, then put through a sequence of single-variable tuning runs (freeze depth, learning rate, data mix, re-anchoring), each with predictions recorded before it ran.

Result \u2014 Run 0, the zero-shot control, on the frozen test partition (1,353 frames): Car recall 0.4545 (IoU 0.5, n = 10,950) against the Arm 1 baseline of 0.4679; Pedestrian recall 0.1752 (IoU 0.5, n = 3,458) against 0.0813; Truck any-class distance recall 0.6246 (n = 706) against 0.4816; Bus any-class distance recall 0.7333 (n = 120) against 0.0167. The folder also records the supporting studies behind the runs: published recipes, a first-principles candidate pass, a prior-art audit, a photon census, and the statistics of nines claims.

Entry point: `edge-case-transfer-build-note.md` (run log). Supporting records: `edge-case-transfer-published-recipes-nov28.md`, `edge-case-transfer-first-principles-nov28.md`, `edge-case-prior-art-audit-nov28.md`, `edge-case-photon-census-nov28.md`, `edge-case-nines-statistics-nov28.md`.
