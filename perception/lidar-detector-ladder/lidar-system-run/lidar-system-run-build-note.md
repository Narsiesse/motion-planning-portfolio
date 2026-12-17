# Rungs 6+7 merged — the system run + the regression harness — build note

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

**What this is.** Rungs 6 and 7 of the stacking order, merged into one
build, per the order as adopted Nov 26, 2026. Part 1 is the SYSTEM RUN:
the whole perception stack executed end-to-end as one system — the
rung 4 fullscale detector as the detector of record → the threshold
stage (the sweep's picks) → tracking arms A (plain matcher), B
(ego-compensated world matcher) and C (ego-compensated Kalman matcher —
arm C's first run on the fullscale detector's record) → persistence
accounting (K = 1/2/3 surgery + the delay bill) over BOTH world arms, B
and C. Part 2 is the REGRESSION HARNESS: one artifact that re-reads the
graded builds' recorded summaries, checks their headline numbers
against pins extracted from those files, and reports PASS / DIFF /
MISSING per check — plus one live check, a fresh arm-A run over the
composed run's recorded detections. Part 3 is the TIMING TABLE:
per-stage ms/frame, share of compute, implied Hz, the machine named
beside every number, acquisition kept separate from compute — this
run's fresh row plus the recorded rows harvested from the composed,
Kalman and rung 4 runs.

**Files delivered** (this folder):

- `lidar-system-run-local.ipynb` — 95,745 bytes, 28 cells (3050 edition)
- `lidar-system-run-colab.ipynb` — 94,426 bytes, 27 cells (Colab edition)
- `lidar-system-run-build-note.md` — this note

**Twin rule, verified at build time:** the title cell plus 24 core
cells are byte-identical between the two editions (25 core cells in
all). Only the wrapper cells differ: the local edition carries three
(a setup section, the one-time venv setup cell, and a roots cell
pointing at `C:\content`), the Colab edition two (a setup section and
an environment/roots cell pointing at `/content`). The builder asserts
the twin property on every build; the assertion passed on the final
build.

**Carry-overs (byte-identical transplants from the delivered sibling
notebooks):** the detector spec cell, the Detector + decoder cell, the
poses cell, the sequence-acquisition cell, the tracker cell and the
threshold-stage cell are rung 4's own cells; the track-statistics +
persistence-surgery cell is rung 4's, extended by two calls so the
surgery also prices arm C; the Kalman matcher cell is rung 3's. Two
stated adaptations, and only two: (1) the acquisition cell's
environment names were re-pointed at this build (`SYS_SMOKE`,
`SYS_FS_ROOT`, `SYS_SEQ_FRAMES`, and its work folder at this build's
own base); (2) the detect cell gained a detections-cache branch — if
`system_detections.npz` + its meta file exist in the work folder and
match the checkpoint's sha256 and the frame count, the record is
loaded instead of re-detected (that is the resume seam if a session
dies after the detect stage; delete the two cache files to force a
fresh detection pass). The pillarize + grid-constants cell also
carries rung 4 cell 6's BEV-geometry block (`bev_iou` and its helpers)
verbatim — the decoder's NMS depends on it (see CR1).

## Dependency honesty — rung 4 is still in flight

Rung 4's full runs started on the user's machines Nov 27, ~15:15 and
had not landed when this build was made. This build therefore:

- builds against the rung 4 summary's SCHEMA exactly as delivered in
  its build note and proven by its desk smoke;
- was desk-smoke-verified against the rung 4 SMOKE checkpoint and
  summary (a real detector, 2 epochs, 12 frames) — no rung 4 full-run
  number is stated anywhere in this build, because none exists yet;
- reads the rung 4 summary when present and degrades honestly when it
  is not: the preflight prints a missing list and names the detector
  mode — `rung4_full` (summary present, full_run), `rung4_partial`
  (summary present, not a full run), or `checkpoint_only` (no summary;
  the gate check then grades NOT GRADABLE instead of inventing a
  comparison);
- refuses to run at all when the rung 4 final checkpoint is absent:
  the preflight stops with an assertion naming the missing file and
  the remedy (finish either rung 4 edition first, or point
  `SYS_FS_ROOT` at the folder holding the checkpoint). This build
  trains nothing.

**Fences (inherited, unchanged):** tracking sequence 00 ships without
labels — no precision or recall is computed or claimed for any arm's
stream, here or in the summary the notebook writes. Poses are ground
truth — an oracle; a deployed system would estimate them. All
comparison is structural, as in the composed, Kalman and rung 4
builds.

## Predictions — written before any run that grades them

- **G1 (the gate).** Same checkpoint + same frames ⇒ the record
  totals at 0.30 and the arm A and arm B tables reproduce rung 4
  Part B EXACTLY (every per-class track count, lost count and median
  length). The check compares against whatever rung 4 summary is
  present and states NOT GRADABLE when none is, or when the frame
  counts differ.
- **G2 (arm C behaves).** On the fullscale record, arm C's total
  track count lands within ±10% of arm B's, and arm C's Car lost
  count within ±5 of arm B's — the behaviour the Kalman arm showed on
  the PointPillars record (182 vs 181 tracks; Car lost 88 vs 87).
- **G3 (the harness finds the record).** Run where the sibling
  records live (the desk / the repo), the harness finds at least 6
  pinned builds and every found check PASSes. On the user's machines
  the sibling records are absent, so MISSING lines there are the
  expected, reported state — G3 grades at the desk.
- **G4 (detect dominates).** On a fresh (non-cached) run, the detect
  stage is ≥ 90% of compute ms/frame on this stack, as it was in
  every sibling run. Not gradable on a cache-hit re-run (stated, not
  forced).
- **G5 (the filter prices arm C like arm B).** Arm C's Car K=3
  persistent share lands within 0.02 of arm B's on the same record —
  on the PointPillars record the K=3 filter was a detector property,
  not a matcher property.
- **G6 (preflight honesty reaches the summary).** The summary's
  `detector_of_record` block names the mode, the checkpoint's sha256
  and the preflight missing list. True by construction; verified by
  inspection of the smoke summary and by seam test (a) below.

**Smoke-scale grades (desk smoke, 12 frames — the predictions grade
formally on the full runs; these instances stand as recorded):**

- G1 — HELD at smoke scale: record 2,397 detections (Car 1,137 /
  Pedestrian 782 / Cyclist 478), arm A 528 tracks, arm B 537, arm B
  Car lost 100, Car median length 4 — every figure identical to the
  rung 4 smoke summary's Part B.
- G2 — MISSED at smoke scale: arm C total 528 tracks vs arm B's 537
  (inside ±10%), but arm C Car lost 83 vs arm B's 100 — 17 outside
  the ±5 band, in the opposite direction from the PointPillars
  record: on this 12-frame record the Kalman arm holds Car chains
  BETTER than the plain world matcher (its Car median length is 5
  vs B's 4). Miss stands.
- G3 — HELD at the desk: 27 checks, 27 PASS, 0 DIFF, 0 MISSING —
  including the live arm-A re-run over the composed run's recorded
  detections (262 total tracks / 181 Car tracks / 168 Car lost /
  Car median 1, all reproduced).
- G4 — HELD at smoke scale: detect share of compute 0.9132
  (3,443.66 of 3,770.98 ms/frame, desk VM CPU).
- G5 — MISSED at smoke scale: arm C Car K=3 persistent share 0.9228
  vs arm B's 0.8929 — Δ 0.0299, outside the 0.02 band, the same
  direction as G2's miss (arm C's chains persist slightly better
  here). Miss stands.
- G6 — HELD: the smoke summary's `detector_of_record` block names
  mode `rung4_partial`, the checkpoint sha256
  `6413c63021cdfd2edd2b141eca2c62da069cb254a0786991e20b9846d47802b1`
  (matching the rung 4 smoke summary's recorded sha — the preflight
  identity gate passed), and an empty missing list.

## Triple-check (the Nov 27 standing rule — all three, with evidence)

**1. Desk run — smoke end-to-end, zero error cells.** The Colab
edition, with only its two base-path literals re-pointed (the rung 4
smoke method), ran under nbconvert on the desk VM (torch 2.7.1+cpu)
with `SYS_SMOKE=1` against the rung 4 smoke-base: **zero error
outputs**; record 2,397 detections over 12 frames; arms A/B/C =
528/537/528 tracks; harness 27 PASS / 0 DIFF / 0 MISSING; the timing
table printed fresh + 4 recorded rows; the summary JSON, three track
CSVs, the timing-table CSV and the outputs zip were all written.
Fresh desk-CPU stage times at smoke scale: detect 3,443.66 ms/frame,
match_a 82.83, match_b 90.94, match_c 151.73 (the Kalman arm costs
~1.7× the plain world matcher per frame at this scale), persist 1.59,
score 0.16, threshold 0.07.

**2. Fresh-environment seam test — three parts, all passed.**
(a) Colab edition in an EMPTY directory, no rung 4 inputs anywhere:
the notebook created its own work folder and stopped ONLY at the
preflight assertion — "rung 4 final checkpoint not found at
/content/lidar_detector_fullscale/lidar_detector_fullscale_checkpoint.pt
… Run lidar-detector-fullscale (local or Colab edition) to completion
first, or set SYS_FS_ROOT to the folder holding
lidar_detector_fullscale_checkpoint.pt." No other error.
(b) Same empty-directory setup with `SYS_FS_ROOT` pointed at the
rung 4 smoke-base and `SYS_SMOKE=1`: the notebook fetched all 12
sequence frames itself (23,638,272 bytes), downloaded the poses and
calibration archives, and ran end-to-end — **zero error outputs**,
the same record (2,397) and the same prediction grades as the seeded
smoke. Every file the run needed was created by the notebook itself
or supplied through the named input (the rung 4 work folder).
(c) Local edition in an empty directory (its one-time setup cell
bypassed in the seam copy only — those are Windows venv commands,
already proven on the user's PC by the rung 4 local edition's launch
on Nov 27; running them at the desk would have mutated the shared
desk venv): stopped ONLY at the same preflight assertion, naming
`C:\content\lidar_detector_fullscale\lidar_detector_fullscale_checkpoint.pt`.
No FileNotFound, ModuleNotFound or NameError anywhere in any part.

**3. Instruction audit.** The instruction sets below were written
from, and checked line-by-line against, the notebooks' own setup
sections (local section 1; Colab section 1) after the final build.
Every prerequisite is stated up front: prior rung 4 run, kernel /
server route, runtime type, sidecar files, disk and download volumes,
duration class, and what to bring back.

## Run instructions — LOCAL edition (3050, run of record for Part 1)

Prerequisites, all before opening the notebook:

- The rung 4 LOCAL run has finished: `C:\content\lidar_detector_fullscale`
  holds `lidar_detector_fullscale_checkpoint.pt` and
  `lidar_detector_fullscale_summary.json`. (If only the checkpoint is
  there, the run still works — the preflight names the mode
  `checkpoint_only` and the gate check reports NOT GRADABLE.)
- C: free space: keep ≥ 50 GB free (same floor as rung 4 — the
  acquisition stage can create a large sparse archive file).
- First-pass download: ~0.4 GB (the 200 sequence frames, ≈ 2 MB each
  — measured at the desk: 12 frames = 23.6 MB — plus the small poses
  and calibration archives). Later runs read the frames from disk.
- This notebook: `lidar-system-run-local.ipynb`, placed in
  `C:\content`. No other sidecar files.

Steps:

1. Open the notebook in Jupyter and run section 1's setup cell ONCE
   (it creates the `prep-env` environment if missing and registers
   its kernel — the same cell the rung 4 local edition used; if you
   already ran it for rung 4 it is a quick no-op re-check).
2. Stop the Jupyter server (Ctrl+C in its PowerShell window, then y).
3. Relaunch the server from the environment:
   `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`
4. Reopen `lidar-system-run-local.ipynb`, confirm the kernel is
   **prep-env**, then Run all.
5. Duration class: tens of minutes worst case, dominated by the
   detect stage; progress prints every 10 frames. If the session is
   interrupted after the detect stage, Run all again — the
   detections cache resumes where it stopped.
6. Bring back: attach `lidar_system_run_summary.json` (from
   `C:\content\lidar_system_run`) in chat for the desk diff. The
   harness section will report MISSING for the sibling records on
   this machine — expected; its full PASS run happens at the desk
   against the repo.

## Run instructions — COLAB edition

Prerequisites, all before uploading:

- Runtime type: **T4 GPU** (Runtime → Change runtime type → T4).
  The notebook refuses nothing on CPU, but the detect stage is
  minutes-class on the T4 and far slower on CPU.
- The rung 4 COLAB outputs must be in `/content/lidar_detector_fullscale`:
  `lidar_detector_fullscale_checkpoint.pt` (and
  `lidar_detector_fullscale_summary.json` for the gate check). If the
  rung 4 Colab session has ended, start a fresh session, recreate
  that folder and upload those two files into it before running.
- This notebook: download `lidar-system-run-colab.ipynb` WITHOUT
  opening it, then Colab → File → Open notebook → Upload → Run all
  ("Run anyway" if asked).
- First-pass download inside Colab: ~0.4 GB (sequence frames +
  archives), fetched by the notebook itself.
- When it finishes, download `lidar_system_run_summary.json` from
  `/content/lidar_system_run` PROMPTLY and attach it in chat — Colab
  reclaims idle runtimes and the rung 4 Colab summary was lost to
  exactly that on Nov 27. The harness section will report MISSING
  for the sibling records in Colab — expected, same as local.

## Change records

- **CR1 (build-time, desk smoke catch).** The first desk smoke failed
  with `NameError: bev_iou is not defined` in the detect stage: the
  pillarize extraction had dropped the BEV-geometry block of rung 4
  cell 6 that the decoder's NMS depends on. Fix: the extraction now
  carries that block verbatim as well; both notebooks rebuilt by the
  builder (never hand-edited); the re-run smoke passed with zero
  error cells. Caught by triple-check 1, before delivery — the check
  working as intended.
- **CR2 (build-time, builder only).** An assertion in the notebook
  builder mis-flagged the acquisition cell's own replacement text as
  a leftover; the assertion was corrected. No notebook content was
  affected.

## Verification grade and open seams

**Grade (b)** at delivery: pieces checked and the whole build
smoke-run end-to-end at reduced scale on the desk (12 frames, CPU,
the rung 4 smoke checkpoint), seam-tested in empty directories in
both editions — but the full-scale runs (200 frames, GPU, the rung 4
FULL checkpoint) are unrun; they close to grade (a) per side when the
user's runs land and their summaries diff against this note.

Seams not closed, named:

- Full-scale detect timing/memory on the T4 and the 3050 rests on
  rung 4 Part B having run the identical detect cell at full scale —
  that run is still in flight; if it surfaces a full-scale-only
  fault, this build inherits it.
- The local edition's one-time setup cell is inherited verbatim from
  the rung 4 local edition (proven there on Nov 27); this notebook's
  own copy is unrun.
- The harness's full PASS state exists only where the sibling
  records live (the desk / the repo). On the user's machines it
  reports MISSING by design; G3 is a desk-graded prediction.
- If a rung 4 full run lands with a frame count other than this
  build's (both default to 200), G1 states NOT GRADABLE rather than
  forcing a comparison — by design, but it means the gate then
  grades only when the frame counts are aligned by hand
  (`SYS_SEQ_FRAMES`).
