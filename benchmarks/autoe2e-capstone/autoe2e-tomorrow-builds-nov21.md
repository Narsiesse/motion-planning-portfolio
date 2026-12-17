# AutoE2E tomorrow builds — build record (Nov 21, 2026)

Two Colab notebooks for the Sun Nov 22 GPU sessions, built at
the desk from the Nov 18 harvest plan
(`autoe2e-harvest-plan-nov18.md`), the Nov 18 code checks
(`harvest-code-checks-nov18.md`), and the proven machinery of
the fix-proof notebook (which ran end-to-end in Colab today):

1. `autoe2e-pinned-suite-counterfactuals.ipynb` (25 cells) —
   harvest items 1 + 3: their test suite re-run under the
   pinned revision, plus the counterfactuals-ON eval at 110.
2. `autoe2e-stateful-batch5.ipynb` (25 cells) — harvest items
   4 + 5: the stateful rollout + batch 5, their official val
   protocol at 110 samples.

**Approval on record.** The first build attempt (earlier today)
halted when an automated execution-risk check flagged two
source notebooks (`autoe2e-grading-rerun.ipynb`,
`autoe2e-smoke-session.ipynb`) and required the user's explicit
go-ahead before their contents could be reused in new
notebooks. The user gave it in chat, Nov 21, 13:58 EST,
verbatim: "Go ahead — build both notebooks from my existing
ones". These are his own project notebooks from his own
earlier sessions; this build proceeded under that approval.
(The flag fired once more during this build, on a read of the
smoke-session extract; the same approval covers it.)

**Pinned source at the desk.** The stateful design was checked
against a local copy of the pinned tree
(`~/workspace/autoe2e-codecheck`, HEAD verified =
40a75cf8a26b60f6b094125e3924fe0bdb427b02) — the same tree the
Nov 18 code checks read. Nothing was executed from it; it was
read only.

## Notebook 1 — pinned suite + counterfactuals

- **§§1–3 (setup):** the fix-proof notebook's proven cells,
  byte-identical (GPU gate with the FileNotFoundError fix,
  venv, clone + fetch-by-SHA + pinned-revision gate, the
  Makefile's install line, torch check).
- **§4 (new):** the pinned test suite. Runs the smoke
  session's invocation verbatim — `python -m pytest
  Model/tests Platform/tests -v -s`, cwd `/content/auto_e2e`,
  venv python — via subprocess, streaming to
  `/content/pytest_pinned.log`; prints the tail and the
  summary line; records exit code + summary into
  `/content/pinned_suite_result.json`. A nonzero exit prints
  a loud FINDING banner and is carried into the session
  summary; it does **not** stop the session (the eval is
  separate machinery, and a suite failure under the pinned
  revision is a result to report, not a gate to hide behind).
  No pass count is asserted — learning the pinned count is
  the point of the run.
- **§§5–7:** checkpoint SHA gate (kitscenes only — see
  decisions), partition assembly, batch probe: byte-identical
  code cells from the fix-proof notebook; the three markdown
  headers were renumbered (§4→§5, §5→§6, §6→§7) to fit the
  inserted suite section. Bodies unchanged.
- **§8 (new):** the counterfactuals-ON eval. The script is
  generated from one template in the writer cell, following
  the fix-proof pattern. Configuration = grading notebook §7's
  kitscenes pass with exactly one argument flipped (verified
  mechanically, below): `include_counterfactuals=True`;
  route swap False, route gradient False, reuse BEV False,
  cache None, no autocast; loader identical to §7 (batch 4,
  stateless, FPN decode off). §7's kitscenes asserts are kept
  (stage is KITSCENES_FINETUNE, parameters == 79,906,522).
  The script also prints the metrics' `route` section (where
  the counterfactual content lands) and writes a run-info
  JSON. After the run, a comparison cell prints the CF-on ADE
  set beside the CF-off baseline literals (taken from the
  verified artifact `rerun-outputs-nov18/metrics_kitscenes.json`:
  ADE 3s 0.4135657543485815, coverage 0.78125), asserts only
  that both runs covered 110 samples, and reports the delta
  without gating on it.
- **§9 (new):** summary JSON + zip
  (`pinned_suite_counterfactuals_outputs.zip`) in the
  fix-proof MISSING pattern: summary, suite result, full
  pytest log, metrics, run info, eval script. Download
  instruction in the markdown.

## Notebook 2 — stateful + batch 5

- **§§1–3 (setup):** byte-identical to the fix-proof cells.
- **BF16 gate (new, after §3):** asserts CUDA present,
  compute capability ≥ 8.0, and `torch.cuda.is_bf16_supported()`,
  with a stop message naming the fix (reconnect with an L4).
  Placed before the checkpoint download so the wrong GPU
  costs minutes, not a session. Their runner raises the same
  condition at eval time (`reactive_stage_runner.py`,
  capability check on the autocast dtype); this gate only
  moves the failure earlier.
- **§§4–5:** kitscenes SHA gate + partition assembly,
  byte-identical.
- **§6 (new): the stateful batch probe.** The stateless probe
  cannot see the stateful contract, so this probe builds the
  loader exactly as §7 will (batch 5, num_workers=0,
  `decode_front_camera_fpn=True`) and checks the first batch
  against the contract their runner asserts per batch
  (`reactive_stage_runner.py`, stateful branch): one
  `split_group_uid` per batch; `source_frame_index`
  consecutive; a single `source_frame_interval_us` dividing
  the T8 grid (500,000 µs, `reactive_training_contracts.py:8`);
  batch size ≤ lane stride (grid ÷ cadence — at a 100,000 µs
  cadence the stride is exactly 5, which is why their batch
  is 5); `front_camera_fpn_tile` present and
  `front_camera_fpn_available` all true.
- **§7 (new): the stateful eval.** Construction mirrors their
  evaluation task (`Platform/pipelines/distributed_training.py`,
  the `evaluate_reactive_kitscenes_checkpoint` body) line for
  line where it touches model and data: identity check;
  model from the payload's config; GRU assert; parameter
  assert 79,906,522; `model.to(device).eval()`; **then**
  `cache = model.create_stateful_camera_fpn_cache()` (their
  order — the task creates the cache from the device-resident
  model; the method takes no arguments,
  `Model/model_components/auto_e2e.py`, delegating to
  `reactive_e2e.py`); loader batch 5, `decode_front_camera_fpn=True`,
  otherwise §7's arguments; `evaluate_reactive_multitask` with
  their val policy: `include_counterfactuals=True`,
  `include_route_swap_counterfactual=False`,
  `reuse_precomputed_image_bev=True` (their runner raises if
  cache + counterfactuals combine without it),
  `include_route_gradient=False` (mutually exclusive with
  the cache — their runner raises), `camera_fpn_cache=cache`,
  `inference_autocast_dtype=torch.bfloat16`.
- **Comparison cell:** the stateful ADE set beside the FP32
  stateless baseline literals, labelled REFERENCE ONLY in
  the cell, the §0, and the summary — precision and rollout
  mode both differ, so the delta is context, not a verdict.
  Only the 110-sample count is asserted.
- **§8 (new):** summary JSON + zip
  (`stateful_batch5_outputs.zip`): summary, metrics, run
  info, eval script, probe script. MISSING pattern.

## Design decisions (flagged, not silent)

1. **Stateful run carries counterfactuals ON.** The handed-
   down design decision specified batch 5 + FPN cache + BF16
   + route gradient off for this notebook but did not dictate
   the counterfactual switch. I mirrored their official val
   policy in full (counterfactuals ON, reuse BEV ON, route
   swap OFF) because harvest item 4's framing is "their
   official val workflow runs stateful", and the Nov 18 AWS
   plan confirmed the official config as one package (batch
   5, stateful, BF16, counterfactuals ON, route gradient
   OFF). The alternative — counterfactuals OFF to isolate the
   stateful variable against the §7 baseline — was not taken;
   the ADE is reference-only either way, and protocol
   fidelity is the session's stated purpose. If he wants the
   isolated-variable version instead, it is a one-argument
   change in the §7 writer cell (and `reuse_precomputed_image_bev`
   back to False).
2. **Counterfactuals run is kitscenes-only.** The deviation
   the Nov 18 code check identified lives in their KITScenes
   val policy; the nuplan checkpoint was already measured
   twice at 110 in today's fix-proof session under the §7
   switches, and no published-policy deviation attaches to a
   nuplan counterfactuals run. Scoping to kitscenes keeps
   the session at one ~50-minute eval. Consequence, stated
   plainly: there is no nuplan counterfactuals number after
   tomorrow, and none was promised by the plan.
3. **The nuplan SHA-256 gate (§4b of the earlier notebooks)
   is not carried into either notebook.** Neither session
   touches that artifact; the gate choreography is unchanged
   for the checkpoint each session does use. The nuplan
   checkpoint's gates ran in today's fix-proof session.
4. **Suite failure is loud but non-fatal in notebook 1**
   (see §4 above). Every other gate in both notebooks —
   GPU, pinned revision, SHA-256, BF16 capability, batch
   probes, stage/parameter asserts — stops the run, per the
   established pattern.
5. **Loader worker counts** follow the proven sessions, not
   their Flyte task: eval loaders use num_workers=2 (§7's
   value; their task uses 4 — a throughput knob that does
   not touch the metrics), probes use 0 (the §6 pattern).

## Spec gaps / untested seams (honest list)

- **Stateful data contract beyond batch 1.** Whether all
  110 samples satisfy the stateful contract (consecutive
  source frames in every batch of 5, exact front FPN
  companions for every sample, uniform cadence) is a
  property of the release data that the desk cannot check.
  The §6 probe verifies batch 1; their runner asserts per
  batch during the eval, so a violation at a later batch
  surfaces mid-eval as a raised error — a finding about the
  data assembly, reported as such, not a silent wrong
  number. This is the session's main untested seam.
  (Batch purity across scenes is not a risk: the merged
  loader forms batches inside each child loader, so a batch
  never mixes partitions; both partitions' sample counts,
  10 and 100, are exact multiples of 5.)
- **BF16 numerics.** The stateful ADE will differ from the
  FP32 stateless baseline by an amount nobody can predict
  at the desk; that is why it is labelled reference-only
  in three places.
- **Pinned suite count.** Unknown until it runs — that is
  the item's purpose. The ~6-minute estimate is the plan's,
  from the default-branch run's scale.
- No conflict was found between the harvest plan, the code
  checks, and the pinned source. The code checks' one
  correction (route gradient OFF is *not* a deviation from
  their KITScenes protocol) is reflected in both notebooks'
  wording.

## Verification performed at the desk (this build)

1. **JSON parses; inventories printed** (25 cells each, no
   outputs or execution counts anywhere — both notebooks
   are fresh). Cell ids unique within each notebook.
2. **Reused cells byte-compared:** 13 positions in each
   notebook are byte-identical in type and source to the
   fix-proof notebook's cells (which are themselves
   byte-identical to the grading re-run's setup, per that
   build's record — and the fix-proof notebook ran
   end-to-end in Colab today). The only reused-cell edits
   are the three markdown header renumbers in notebook 1,
   disclosed above.
3. **Writer mechanism simulated:** both eval-writer cells
   and the probe-writer cell were executed at the desk
   (with `hf_hub_download` stubbed); the generated scripts
   — `eval_kitscenes_cf.py` (115 lines),
   `eval_kitscenes_stateful.py` (118 lines),
   `probe_stateful_batch.py` (68 lines) — all compile.
4. **Configuration diffs vs grading §7, mechanical:**
   whitespace-normalised argument blocks compared against
   §7's runner. Notebook 1: loader block **identical**;
   evaluate block differs in **exactly one argument**
   (`include_counterfactuals=False` → `True`). Notebook 2:
   loader block identical except `batch_size` 4→5 and
   `decode_front_camera_fpn` False→True; evaluate block
   differs in exactly the four intended arguments
   (counterfactuals True, reuse BEV True, cache,
   BF16 autocast) — route swap and route gradient remain
   False in both, as in §7 and in their policy.
5. **Compile checks:** every code cell in both notebooks
   compiles (shell `!` lines stripped for the check), and
   every embedded script compiles after placeholder
   substitution.
6. **Baseline literals** were taken from the verified
   artifact `rerun-outputs-nov18/metrics_kitscenes.json`
   itself, not from prose: ADE 1s/2s/3s/5s
   0.12916692088950765 / 0.23302121406251733 /
   0.4135657543485815 / 0.9384073073213751, FDE 3s
   1.0303516669706865, coverage 0.78125, 110 samples.

## Honest grades: (b) and (b)

Both notebooks are grade **(b)** — pieces checked, seam
untested. The setup machinery is byte-identical to a
notebook that ran end-to-end today; the new configurations
are verified argument-by-argument against §7 and against
their own task code at the pinned revision; every script
compiles and the generation mechanism was simulated. What
no desk work can prove is the sessions themselves: the
pinned suite's actual count, the counterfactuals metrics
under real torch, and the stateful path meeting real data
past batch 1. Each becomes grade (a) only when it has run
end-to-end in Colab and its zip has come home.

## Completion addendum — Nov 22, 2026 (pinned-suite + counterfactuals notebook)

Ran in Colab across two sessions (T4). Session 1 completed the pinned suite — 32 failed, 1,569 passed, 14 skipped in 379.30 s, FINDING banner fired as designed; every FAILED line visible in the session photo is a test_reasoning_* test (full log lost when the runtime was reclaimed before the zip downloaded — the count stands on the photo record). Session 1's counterfactuals eval died with the runtime. A recovered session re-ran setup (a venv/ensurepip failure was diagnosed and repaired en route), skipped the suite by plan, and completed the counterfactuals-ON eval: wall 6,477.2 s, trajectory metrics digit-for-digit identical to the Nov 18 CF-OFF baseline (ADE @ 3s 0.4135657543485815; delta 0.0), with the counterfactual content as the deliverable — route IoU 0.9998225886845373, destination localization error 1.69701284495267 m, route-zero trajectory delta 1.065485481782393 m over 110 samples. Zip (13,253 bytes) verified at the desk Nov 22: 40 shared numeric fields vs the CF-OFF baseline, exactly one differing (route_zero_sample_count 0 -> 110). Grade: counterfactuals half (a); suite half photo-record grade, log unrecovered.
