# Desk grading — twin v2 fullscale + beam thinning (Dec 3, 03:50 EST, Beulah, from his uploads)

Files graded: lidar_detector_fullscale_summary.json, lidar_detector_fullscale_manifest.json,
lidar_beam_thinning_summary.json (copies in this folder). Cross-file checks run programmatically.

## Checkpoint identity — SETTLED
- Fullscale summary: checkpoint whole-file SHA-256 c37fa8eb54f2…f9; member digest 862e2ab8dd44…24d.
- Beam-thinning summary (his PC, C:\content\…\lidar_detector_fullscale_checkpoint.pt): file SHA
  c37fa8eb… and member digest 862e2ab8… — IDENTICAL, and both match the peak-decode run-of-record
  values in the chain record. The pod twin v2's checkpoint IS the run-of-record checkpoint.
  No swap needed; the chain is consistent end to end. Artifact digest 062120661ade… matches the
  Dec 2, 13:35 ARTIFACT GATE. Census 7,481 frames with all three files present.

## Reproduction (VRG rung 2) — PASSED across machines
- All 12 val grade_at_ref rows in the beam-thinning file are digit-identical to the fullscale
  summary's; decoded total 166,551 in both; stack-picks rows identical. The file's own
  reproduction gate: 19/19 rows true. PC (RTX 3050, torch 2.7.1+cu126) reproduced the run exactly.

## Fullscale grades (val @ ref 0.30, IoU 0.5, all)
- Car recall 0.6527 (precision 0.0334); Pedestrian 0.0516; Cyclist 0.0997.
- Test (never trained/tuned): Car 0.6609, Pedestrian 0.0542, Cyclist 0.0959 — test ≈ val.
- Final epoch-40 mean total loss 0.1440 (the 0.1421 seen in the Dec 2 screenshot was not the
  epoch mean; the summary's number governs).
- Predictions S1–S9: held S1, S4, S5, S6, S7 (5); MISSED S2, S3, S8, S9 (4) — misses stand.
- Part B (sequence 00, structural only, no accuracy claimed either side): ours floods
  (record 15,773 vs composed 2,164; arm B tracks 2,895 vs 181) but composed's car tracks are
  longer and stabler (median 5 vs 2; lost 87 vs 1,659). K3 persistence: ours 0.841/0.864/0.858
  vs composed 0.995/0.444/0.000.

## Beam thinning (val, full 64-ring vs thinned, kept fraction 0.4866 of points)
- At picks, IoU 0.5 recall: Car 0.6524 → 0.6227 (−2.96 pts); Pedestrian 0.0516 → 0.0483;
  Cyclist 0.0997 → 0.0966. Precision essentially unchanged (Car 0.0443 → 0.0442).
- Predictions: B1 sensor share HELD; B2 pedestrian falls harder MISSED (by points lost, cars
  fell hardest — the miss stands as the file records it); B3 precision holds HELD.
- Ring census: 1,495/1,496 frames with 64 rings; frame 4839 deviating (recorded in the file).
- Inference 4,357.7 s ≈ 72.6 min on the 3050.
