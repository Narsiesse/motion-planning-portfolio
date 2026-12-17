# AutoE2E — the whole day in one place, Nov 17, 2026

Four sessions on Colab T4s, all run by Narsiesse. Detailed
records: smoke-run-nov17.md, adapter-run-nov17.md,
grading-run-nov17.md, overlay-replay-verification-nov17.md.

## 1. Verification — smoke session + artifact check

- Code and checkpoint install on a machine we control;
  torch 2.7.1+cu126, CUDA available.
- Checkpoint SHA-256 VERIFIED against the release sums:
  120a2163… — the same hash their overlay report carries
  as its model_artifact_id.
- Model loads: 79,906,522 parameters (published 79.9 M).
  Re-asserted under pinned code in the grading session.
- Their test suite: 1770 passed, 19 skipped, 0 failed
  (run on the default-branch tree — see the repair note).
- Artifact verification: their overlay-replay report
  matches their model card at every horizon to printed
  precision (ADE@3s 0.7449 over 11,035 samples = the
  card's 0.745 row; the 0.744 headline is the separate
  202-keyframe table). Vendor documents consistent with
  each other — not an independent reproduction.

## 2. Adapter — first reproduction slice (10 samples)

- Their evaluator, their checkpoint, our assembly of
  their published data layout (synthesized per-partition
  manifests), one scene (kitscenes-93b7a937…), 10 samples.
- ADE@3s 0.4128 (1s 0.0836 / 2s 0.1812 / 5s 1.2386);
  FDE@3s 1.2543; coverage 0.78125; nonfinite 0;
  wall 275.7 s. Declared deviations: FP32 not BF16 (T4
  capability 7.5 < 8), stateless not stateful FPN cache,
  subset, counterfactuals off, batch 4.
- CONFIRMED under pinned code by the grading session's
  per-scene table: same scene, same 10 samples, ADE@3s
  0.4128 — digit for digit.

## 3. The repair — pinned checkout

- The morning sessions' checkout of the pinned revision
  (40a75cf…) had silently failed (the commit is not on
  the default branch; a plain clone never fetches it), so
  the smoke and adapter ran default-branch code
  (8a90b373…). Checkpoint and data were hash-anchored
  independently, so their results stood as evaluator
  outputs; "pinned code" phrasing was corrected in both
  records.
- Fix (fetch the commit by SHA, then a hard gate cell
  asserting HEAD) applied to all three notebooks and
  dress-rehearsed end-to-end before the grading session,
  which then ran genuinely pinned code.
- Cross-revision diff: evaluator ADE maths byte-identical;
  rollout, stage config, planner byte-identical;
  requirements additive only; loader and model definition
  differ in code — and the adapter number's pinned-code
  confirmation (section 2) shows the differences do not
  move this result.

## 4. Grading session — pinned code, 110 samples, 2 scenes

Gates passed in session: GPU gate, PINNED REVISION GATE,
both checkpoint SHA-256 gates, batch probe.

- Eval (kitscenes-epoch-5): ADE@3s 0.4136 (1s 0.1292 /
  2s 0.2330 / 5s 0.9384), FDE@3s 1.0304, longitudinal
  0.7837 m, lateral 0.3416 m, coverage 0.78125,
  nonfinite 0, wall 2998.5 s. Their published full-set
  figure is 0.745 on 11,035 — our two scenes read easier
  than their average; a sturdier reproduction, not a beat.
- Second checkpoint (nuplan-epoch-5): NOT EVALUATED —
  it fails their own identity check at the pinned
  revision (metrics_sha256 does not match its payload;
  config fingerprint passed; the file's outer SHA-256
  matches the release sums). The inconsistency is inside
  their published artifact. We did not bypass the check.
- Capture: mirrors their evaluator exactly — ADE@3s
  delta vs section 7 is 1.77e-09 m over 110 samples.
  Per scene: 0.4128 (n 10) and 0.4136 (n 100).
  Wall 3001.8 s.
- Feasibility grading (our staged checker; self-test
  PASS in session): predicted paths feasible 110/110
  with wide margins (worst max curvature ~0.009 /m vs
  the 0.20 limit; max jerk ≤ 0.4 vs 5.0). Ground-truth
  paths feasible 0/110 — the control fired: recorded
  positions (older pose conversion) under a
  finite-difference ruler; read as representation noise,
  not human infeasibility. Per-check detail in
  feasibility_rows.json.
- Gallery + verdict: 5 plots of the worst-ADE samples
  (0.9971, 0.9616, 0.8866, 0.8647, 0.8587 — all
  feasible); driver_verdict.csv with 5 rows, measured
  columns filled, driver columns blank for his hand.

## 5. What the piece can claim

- Verified: the artifact and code install, hash-verify,
  load and pass their tests on a machine we control.
- Reproduced at small scale: their ADE under their
  evaluator on 110 samples / 2 scenes, protocol
  differences declared (subset, FP32, stateless,
  synthesized manifests).
- Graded: the frontier checkpoint's predicted paths are
  comfortably inside stated vehicle limits on this slice;
  the ground-truth control documents where the ruler
  stops applying.
- Found: one of the eight published checkpoints fails
  the vendor's own payload-identity check.

## 6. Still owed

His explain-back of the grading session; the five
driver-verdict rows by his hand; joint review of the
piece; the pinned-revision test-suite count (bolt-on,
~6 min, before packaging) to replace the default-branch
1770. The session's output files were NOT downloaded
(confirmed by him Nov 17, 16:07 — not on his Mac; gone
with the runtime): one full grading-notebook re-run
with downloads at the end is owed before packaging to
regenerate metrics_kitscenes.json, capture_kitscenes
.csv/.npz, feasibility_summary.json,
feasibility_rows.json, driver_verdict.csv, gallery/.
All figures in this summary stand from his photos.

## Amendment — Nov 18, 2026 (his ruling)

He widened the AutoE2E scope: harvest everything the
repo offers with what is available now (Colab), and the
AWS official evaluation (Flyte/S3, their way, in full)
is back on — sequenced LAST, after all the other
exhibits and the Yard A roundtrip are done. The point
of the order, his framing: the record shows everything
was done with what was available at the time, first.
This supersedes the Nov 17 "leave the S3 stuff" ruling
in one respect only: the AWS route is sequenced, not
closed. No spend authorised; the phase opens on his
word. Full list: autoe2e-harvest-plan-nov18.md.

## Fix note — Nov 18, 2026 (the GPU gate's failure mode)

The morning re-run attempt landed on a CPU-only runtime
(no GPU backend available at the morning rush). The
gate did its job — the run stopped at cell 3 before any
real work — but it stopped ugly: subprocess.run raised
FileNotFoundError (nvidia-smi does not exist on a CPU
machine) before the gate's own assert could print its
message. Found by him from his session photos; he
ordered a full double check. Audit results: every cell
of the grading notebook is present in the re-run
notebook in order, byte-identical (the re-run adds only
the section-12 markdown and the zip cell); the shell
pre-check behaved as designed; the smoke and adapter
notebooks carry no Python GPU gate (shell warning only)
and were not affected. Fix applied to both grading-line
masters (grading-session and grading-rerun, cell 3):
the subprocess call is wrapped so a missing nvidia-smi
becomes the designed clean stop. Proven here in both
modes — no nvidia-smi on PATH: AssertionError with the
gate's own message, exit 1; stub nvidia-smi on PATH:
GPU line printed, GPU GATE PASSED, exit 0. Colab's
Gemini helper diagnosed the error correctly; its
in-session cell edit was NOT accepted (it only made
the gate fail prettier, and the verified file is not
edited by a helper mid-session — the fix belongs in
the master, and now is).
In-situ confirmation, Nov 18, 09:51: his photo of the
fixed cell running on the CPU runtime shows the
AssertionError with the gate's own message, and the
traceback line numbers (10 gpu_ok = False, 11
print(gpu_list), 12 assert) match the fixed master
exactly — the CPU branch of the fix is verified in the
real environment, not just in the sandbox. A full
failure-mode scan of all 34 cells followed (his order:
double check, slower): every stop point in the
notebook is either a designed clean stop (both gates,
the SHA-256 asserts, the identity asserts, the zip
cell's MISSING list) or a loud stop at the step that
failed (download and eval script cells). No other
unguarded crash-before-message path found. The body
remains byte-identical to the Nov 17 proven run.


CORRECTION (Nov 18): the per-path GT breakdown,
recorded above as gone with the Nov 17 session, was
recovered by the Nov 18 re-run — recomputed from the
returned capture with cell 28's exact method,
validated 110/110 against the saved predicted rows.
All 110 GT paths fail on jerk only (median max jerk
23.1 vs the 5.0 limit; curvature worst 0.028 vs 0.2).
Final label: recording-chain noise in the jerk
channel, not human infeasibility. Full record in
rerun-run-nov18.md.
