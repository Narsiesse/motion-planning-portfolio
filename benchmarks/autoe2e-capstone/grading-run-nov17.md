# AutoE2E grading session — run record, Nov 17, 2026

Colab T4, fresh upload of the fixed grading notebook (32
cells), Run all, zero edits. Pinned revision gate passed in
session (HEAD 40a75cf…). Both checkpoint SHA-256 gates
verified (kitscenes 120a2163…, nuplan ca8b43d7…). Data:
part-0328 (10 samples, scene kitscenes-93b7a937…) +
part-04fd (100 samples, scene kitscenes-c73fd01c…) = 110
samples, 2 scenes, assembled exactly as rehearsed.

## Section 7 — two-checkpoint eval (kitscenes pass only)

- kitscenes-epoch-5: wall 2998.5 s, n 110. ADE 1s 0.1292 /
  2s 0.2330 / 3s 0.4136 / 5s 0.9384; FDE 3s 1.0304;
  longitudinal 0.7837 m; lateral 0.3416 m; coverage
  0.78125; nonfinite 0. metrics_kitscenes.json saved.
- nuplan-epoch-5: NOT EVALUATED. The build stopped at
  their own identity check: ValueError — Reactive
  checkpoint metrics_sha256 does not match its payload.
  Source read at the pinned revision: the check recomputes
  config / metrics / state hashes from the payload and
  compares them to the stored values in that order —
  config passed, metrics failed, state never reached. The
  file's outer SHA-256 matches the release sums, so the
  inconsistency is inside the published artifact; the
  kitscenes sibling passes all three at the same revision.
  We did not bypass their check to force a number.

## Section 8 — capture (kitscenes)

- Wall 3001.8 s; 110 samples captured; files written.
- Faithfulness: capture ADE@3s 0.4135657561186588 vs the
  section-7 evaluator's 0.4135657543485815 — delta
  1.77e-09 m. The mirror is the evaluator's maths.
- Per scene: kitscenes-93b7a937 n 10, ADE@3s 0.4128 —
  identical at printed precision to the Nov 17 adapter
  run's result on default-branch code (the cross-revision
  repair question, closed by measurement);
  kitscenes-c73fd01c n 100, ADE@3s 0.4136.

## Section 9 — feasibility grading (our staged checker)

Checker self-test in session: PASS (straight feasible,
hairpin fails on curvature). Limits as staged (max
curvature 0.20 /m, max jerk 5.0 m/s^3, etc.).

- Predicted paths: feasible 110/110. Margins are wide:
  the worst-ADE samples show max_curv 0.007–0.009 /m
  (limit 0.20) and max_jerk 0.18–0.4 m/s^3 (limit 5.0).
- Ground-truth paths (valid steps only): feasible 0/110.
  THE CONTROL FIRED. Read honestly: this is not evidence
  that humans drove infeasibly. The predictions are
  outputs of a smooth control integrator; the ground
  truth is recorded positions (an older coordinate
  conversion of poses, upstream issue #210) — finite
  differencing recorded positions at 10 Hz amplifies
  representation noise, above all in jerk, the third
  derivative. Which checks failed per path is in
  feasibility_rows.json (downloaded with the session
  outputs) and decides the label: jerk-dominated failure
  = differentiation noise on the recorded representation.
- Claim language: on this slice, the model's predicted
  paths are comfortably inside the stated vehicle limits;
  the same ruler cannot grade raw recorded ground truth —
  a documented limitation of the grading rung, found by
  its own control, with the next step named (grade GT
  after smoothing, or not at all — the predictions are
  the object of the grade).

## Section 10 — gallery + driver verdict

- gallery/: 5 plots (worst-5 by ADE@3s; no infeasible
  predictions existed to add). Worst: f000092 ADE3
  0.9971, f000091 0.9616, f000120 0.8866, f000118
  0.8647, f000137 0.8587 — all scene c73fd01c, all
  feasible.
- driver_verdict.csv: 5 rows, measured columns filled,
  driver columns blank — the operator's read is given
  later, by hand, never blended into measured columns.

## Session downloads — NOT SAVED (confirmed Nov 17)

The output files (metrics_kitscenes.json,
capture_kitscenes.csv/.npz, feasibility_summary.json,
feasibility_rows.json, driver_verdict.csv, gallery/)
were never downloaded from the Colab runtime; he
confirmed Nov 17, 16:07 they are not on his Mac. They
existed only in that runtime and are gone with it.
Every figure in this record stands from his session
photos, which he sent in full. Regenerating the files
takes one full re-run of the grading notebook with
downloads done at the end — owed before packaging.
metrics_nuplan.json never existed (see section 7).

## Status

Part 2 (grading build) and the three-part order of
Nov 17, 10:43 are complete: grading done on the frontier
checkpoint, 110-sample reproduction, second checkpoint
attempted and replaced by a documented vendor-artifact
finding. Owed: his explain-back of this session; the
driver-verdict rows by his hand; joint review.

## Reference added Nov 17, 2026 (his request)

references-issue-210-gt-conversion.md — upstream issue
#210 read in full (body + comments). The maintainer
confirms the v3.5 trajectory_xy_m ground truth was
built by an older conversion path (UTM-grid yaw applied
to true-north deltas) and never regenerated; it stands
as a labelled legacy reproducibility track, which is
the definition our reproduction correctly used.
