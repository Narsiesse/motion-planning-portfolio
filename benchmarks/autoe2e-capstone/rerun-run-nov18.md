# AutoE2E grading re-run — session record (Nov 18, 2026)

Notebook: autoe2e-grading-rerun.ipynb (fixed-gate edition).
Purpose: regenerate the Nov 17 session's evidence files
and download them (grading_outputs.zip) before the tab
closes; recover the per-path feasibility breakdown.

## Morning, in order

- Upload slow across Chrome and DuckDuckGo; his split
  test (chat + tsn.ca load fine) put the crawl on
  Google's side. Firefox got through.
- First allocation attempts: no GPU backend available
  (free-tier capacity, morning rush). One attempt landed
  on a CPU runtime (fresh Firefox session defaults to
  CPU runtime type — his read, owned). The GPU gate
  stopped that run at cell 3: first with the old cell's
  FileNotFoundError flaw, then — after the master fix —
  with the designed clean AssertionError (photo 09:51;
  traceback line numbers match the fixed master).
- 10:04 photos: back on a real GPU runtime.

## Gates, from his photos (Nov 18, 10:04)

- GPU 0: Tesla T4 (UUID: GPU-9c444f56-692e-a4f5-0752-
  8c0a821293c2) — GPU GATE PASSED. The fixed gate has
  now passed on a real GPU and stopped cleanly on a
  CPU runtime: both branches verified in the real
  environment.
- HEAD: 40a75cf8a26b60f6b094125e3924fe0bdb427b02 —
  PINNED REVISION GATE PASSED (commit subject:
  fix(data): preserve shard digest diagnostics).

## Checkpoints still to come (photo list)

3 SHA-256 kitscenes (cell 11) · 4 SHA-256 nuplan
(cell 13) · 5 partition downloads verified (cell 15) ·
6 BATCH PROBE OK (cell 17) · 7 comparison + nuplan
identity error (cell 20) · 8 capture vs evaluator ADE
(cell 23) · 9 feasibility counts (cell 28) · 10 zip
packing + MISSING check (cell 33), then the download.

## Setup checkpoints, from his photos (Nov 18, 10:07)

- Install: torch 2.7.1+cu126, CUDA available: True —
  same as the Nov 17 gates.
- 3) SHA-256 VERIFIED, kitscenes-epoch-5: expected =
  actual = 120a21639d9767d512eea645be0a83b01476c9e0
  366a8b957ac51b7ead1bd762... — the same artifact hash
  as the Nov 17 record.
- 4) SHA-256 VERIFIED, nuplan-epoch-5: expected =
  actual = ca8b43d7a777d6fd9195bb253d1452f3cd645f7a
  ab3bd0e36b1... — the file is byte-exact again; the
  inconsistency is inside its metrics payload, due to
  fire in section 7.
- 5) Both partitions assembled: part-0328a63a33c52218
  (scene kitscenes-93b7a937..., 270 pool frames) and
  part-04fd06281b35eb62 (scene kitscenes-c73fd01c...,
  810 pool frames) — 110 samples total, downloads
  SHA-256 verified. Same two scenes as Nov 17.
- 6) BATCH PROBE OK — batch of 4 through their loader.
- Section 7 running (10:07): eval script written;
  kitscenes pass under way — "checkpoint identity OK:
  120a21639d9767d5...", stage kitscenes_finetune,
  parameters 79906522 exactly. The nuplan identity
  failure is expected at the end of this same section.
  (His Drive tab title shows "...rerun-2.ipynb" —
  Drive's duplicate naming; the content is the fixed
  notebook, proven by the gate cell and the hashes.)

## Section 7 complete, from his photos (Nov 18, 11:00)

- Eval wall time 3192.5 s (Nov 17: 2998.5 s).
- Kitscenes, n 110: ADE 1s 0.12916692088950765,
  2s 0.23302121406251733, 3s 0.4135657543485815,
  5s 0.9384073073213751; FDE 3s 1.0303516669706865;
  coverage 0.78125; nonfinite 0.
- ADE@3s 0.4135657543485815 is DIGIT-FOR-DIGIT
  identical to the Nov 17 evaluator value — the
  reproduction itself has now been reproduced.
- Nuplan pass: ValueError "Reactive checkpoint
  metrics_sha256 does not match its payload", raised
  at reactive_stage_runner.py line 340 inside
  inspect_reactive_checkpoint_identity — reproduced
  under pinned code. The message says "does not
  match"; the Nov 18 extraction proves the stored
  field is absent (nuplan-hash-extraction-nov18.md).
- Section 8 capture running at 11:00 (parameters
  79906522 confirmed in the capture pass).

PHOTO POINT 8 BANKED (11:56): capture DONE, wall
3203.8 s, 110 files. Capture ADE 3s 0.4135657561186588
— DIGIT-FOR-DIGIT identical to Nov 17's capture.
Delta vs evaluator: 1.7700773069506681e-09, identical
to Nov 17. Per-scene: 93b7a937 n 10, 0.4128;
c73fd01c n 100, 0.4136.
PHOTO POINT 9 BANKED: checker written 9354 chars,
SMOKE TEST PASS. Predicted feasible 110/110,
ground truth feasible 0/110 — same as Nov 17.
Worst-8 list matches Nov 17's worst-5 exactly.
The per-check GT breakdown is in feasibility_rows.json
— packed in the zip this time.
SECTION 10 DONE: 5 gallery plots; driver_verdict.csv
written for 5 samples, measured filled, driver blank.
PHOTO POINT 10 BANKED: ZIP READY,
/content/grading_outputs.zip, 336089 bytes. Packed:
metrics_kitscenes.json, capture csv + npz,
feasibility_summary.json, feasibility_rows.json,
driver_verdict.csv, 5 gallery PNGs. NO MISSING LINES.
Download pending his click (instructions given 11:56).

DOWNLOAD RECEIVED AND UNPACKED (12:00): all 11 files,
matching the packed list. metrics_kitscenes.json
confirms the photo values from the file itself (ADE
3s 0.4135657543485815, coverage 0.78125, nonfinite 0,
FP32 declared in-file).

THE GT BREAKDOWN — RECOVERED (Nov 18, 12:0x):
Honest catch: feasibility_rows.json holds only the
PREDICTED rows — the re-run notebook (Beulah's build)
computed the GT verdicts but never persisted them
per-path. Notebook gap, owned. Recovery: the capture
npz came home in the same zip, so cell 28's exact
computation was re-run here with the staged checker.
Replication validated first: predicted verdicts
recomputed match the saved rows on all 110 samples,
0 mismatches — the GT numbers below are the same
computation the notebook ran. GT rows saved as
rerun-outputs-nov18/feasibility_rows_ground_truth.json.
RESULT: GT feasible 0/110, and every one of the 110
fails on JERK ONLY (failed_checks = ('jerk',) x110).
No curvature, speed, accel, decel or lateral-accel
failures. GT max jerk vs limit 5.0 m/s^3: worst 31.9,
median 23.1, smallest 15.82 (3.2x the limit even at
its smoothest). GT curvature worst 0.028 vs limit
0.2 — nowhere near.
FINAL LABEL for the S9 control: the control fired on
the jerk channel alone, uniformly, at 3-6x the limit,
while every check a recorded path could genuinely
violate passes with margin. That is the signature of
finite-difference noise on recorded positions at
10 Hz (jerk is the third derivative; differencing
amplifies recording noise most there), not of human
infeasibility — real violent driving would also show
in curvature and lateral accel, and it does not. The
predictions' grade stands (110/110, all checks). The
GT control's lesson: jerk computed from recorded
positions grades the recording chain, not the driver;
a recording-aware treatment (smoothing before
differencing, or a stated recording-noise allowance)
is the named fix before jerk can grade humans.
RE-RUN FORMALLY CLOSED: all ten photo points banked,
downloads saved, breakdown recovered.

FIX-PROOF RUN ATTEMPT (Nov 18, 12:21): he opened the
fix-proof notebook the same morning; Colab refused a
GPU — "cannot currently connect to a GPU due to usage
limits" (his ACCOUNT cap after today's ~2 h of GPU,
not the morning's empty pool), with the Pay As You Go
upsell attached. Advice given: Close; do NOT connect
without GPU (the gate would stop it by design, and we
do not bypass our own gate); no purchase — the fix
proof is free-runnable once the rolling limit eases,
and the programme's one paid step stays reserved for
what free cannot do (BF16 / the AWS capstone), on his
word. The notebook waits, staged, for his next desk
sitting. Nothing lost.

LIMIT VERIFIED (Nov 18, 12:31, at his ask): Google
publishes no free-tier quota and NO reset schedule —
its FAQ says the limits vary and are deliberately
dynamic. The condition is temporary by design (the
dialog's own wording: usage limits; CPU still works).
Reported waits run ONE TO FIVE DAYS (Fastero's Nov 6
guide to Google's published position + user reports).
"Renews tomorrow" is NOT verifiable — possible, but
the optimistic end, and two heavy days back-to-back
argue longer. Beulah's 12:22 "rolls off" framing
tightened on the record: renewal is real, its timing
is unpublished. Consequence: waiting is free but
unscheduled; the CA$13.99 PAYG buys the schedule
back for the rest of the sprint. Decision is his.
