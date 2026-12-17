# AutoE2E fix-proof notebook — build record (Nov 18, 2026)

The notebook: `autoe2e-fix-proof.ipynb` in this folder. It is the
Colab proof session for the two-part nuplan-checkpoint fix, in the
order called on Nov 18: **Fix B first, then Fix A**. Desk build
only — it has not been run in Colab, and nothing was spent or
published to produce it.

## What the session does

- **§§1–6 (setup):** the grading re-run notebook's proven
  foundation, reused verbatim (GPU gate with the Nov 18
  FileNotFoundError fix, pinned revision fetched by SHA and gated,
  both checkpoints SHA-256 verified, the same two partitions
  assembled — 110 samples, 2 scenes — batch probe).
- **§B1:** writes the patch from an embedded copy, snapshots the
  pristine `reactive_stage_runner.py`, applies the patch to the
  pinned checkout (`git apply --check`, `git apply`, diff stat),
  then runs the patched `inspect_reactive_checkpoint_identity`
  under real torch, imported from their module, on (a) the
  kitscenes checkpoint — expected normal pass, no warning — and
  (b) the original nuplan checkpoint — expected legacy accept WITH
  the printed warning.
- **§B2:** live tamper test — one byte appended at EOF to a copy
  of the nuplan file; the patched inspector must refuse it. The
  cell prints the outcome either way and asserts the refusal (an
  acceptance is a finding about the patch, not a success).
- **§A1:** writes `repair_nuplan_checkpoint.py` from an embedded
  copy and runs it on a fresh copy of the nuplan checkpoint
  (input SHA-256 asserted against the pin in the notebook first;
  the script re-verifies everything itself). Its round-trip MATCH
  lines are the self-grade of the torch seam.
- **§A2:** restores the pristine inspector from the snapshot
  (byte-verified, `git diff` asserted empty) and runs it on the
  repaired file — all three digests must pass, no warning, no
  legacy path. Control included: the same pristine inspector runs
  on the original file first and must still raise the Nov 17
  metrics error, so the repair is the only difference.
- **§A3:** two evals on the same 110 samples with §7's exact
  nuplan configuration — (1) patched code + original file
  ("legacy-path run"), (2) pristine code + repaired file
  ("repaired-artifact run"). The comparison cell prints both ADE
  sets (1s/2s/3s/5s, FDE 3s, coverage), the ADE@3s delta, asserts
  agreement < 1e-6, and diffs the two generated eval scripts,
  asserting they differ only in the checkpoint/output/label lines.
- **§7 (final):** assembles `fix_proof_summary.json` (every
  verdict + both ADE sets + the cross-check delta) and zips it
  with the per-section result files, both metrics files, the
  patch and the repair script into `/content/fix_proof_outputs.zip`,
  using the re-run notebook's MISSING-print pattern, with the
  download instruction. The repaired checkpoint itself (~335 MB)
  is deliberately not in the zip — it is regenerable from §A1 and
  its SHA-256 is recorded in the summary.

## Cell inventory (43 cells)

    0  markdown  §0 title — what this session proves, order, labels
    1  markdown  §1 Environment (reused)
    2  code      shell pre-check (reused)
    3  code      GPU gate, FileNotFoundError-fixed (reused)
    4  code      venv creation (reused)
    5  markdown  §2 Clone at the pinned revision (reused)
    6  code      clone + fetch-by-SHA + checkout (reused)
    7  code      pinned-revision gate (reused)
    8  markdown  §3 Install pinned dependencies (reused)
    9  code      pip install + torch check (reused)
    10 markdown  §4 Checkpoint SHA-256 gate (reused)
    11 code      kitscenes checkpoint download + SHA (reused)
    12 markdown  §4b Second checkpoint (reused)
    13 code      nuplan checkpoint download + SHA (reused)
    14 markdown  §5 Assemble both partitions (reused)
    15 code      partition downloads + assembly (reused)
    16 markdown  §6 Batch probe (reused)
    17 code      probe script writer (reused)
    18 code      probe run (reused)
    19 markdown  §B intro — the desk seam this section closes
    20 code      B1: write patch, snapshot pristine, git apply
    21 code      B1: write inspector test script
    22 code      B1: run inspector test (real torch)
    23 markdown  §B2 tamper test intro
    24 code      B2: write tamper test script
    25 code      B2: run tamper test
    26 markdown  §A intro
    27 code      A1: write repair script, stage pinned input copy
    28 code      A1: run the repair
    29 code      A1: verify repaired file, record its SHA-256
    30 markdown  §A2 intro
    31 code      A2: restore pristine inspector (byte-verified)
    32 code      A2: write pristine-inspector test script
    33 code      A2: run it (control + repaired file)
    34 markdown  §A3 intro — the cross-check design
    35 code      A3: re-apply the patch for eval 1
    36 code      A3: eval template + write run-1 script
    37 code      A3: run eval 1 (legacy-path run)
    38 code      A3: restore pristine + write run-2 script
    39 code      A3: run eval 2 (repaired-artifact run)
    40 code      A3: compare — ADE sets, delta, script diff
    41 markdown  §7 pack the outputs
    42 code      assemble summary JSON + zip (MISSING pattern)

## Verification performed at the desk (this build)

1. **JSON parses; inventory printed** (above; 43 cells, no
   outputs or execution counts anywhere — the notebook is fresh).
2. **Reused cells byte-compared:** cells 1–18 of the new notebook
   vs cells 1–18 of `autoe2e-grading-rerun.ipynb` — all 18
   byte-identical in type and source, including the GPU gate cell
   with the Nov 18 FileNotFoundError fix. Intentional differences
   vs the re-run notebook, all outside the machinery: cell 0 (its
   title cell) is replaced by the fix-proof §0; its §7 two-checkpoint
   loop becomes the nuplan-only eval template (see 4); its §§8–11
   (capture / checker / gallery / reading) are not carried over —
   this session has no capture or grading to do; its §12 zip cell
   is re-created for this session's file list with the same
   MISSING-print pattern, minus the gallery block (no gallery is
   produced here).
3. **Embedded copies byte-compared:** the PATCH literal in cell 20
   and the REPAIR_SCRIPT literal in cell 27 were extracted with
   `ast` from the built notebook and compared against the staged
   files — both **byte-identical** to
   `fix-b-inspector-legacy-path.patch` and
   `repair_nuplan_checkpoint.py` respectively.
4. **Nuplan eval configuration vs §7, side by side.** §7's
   `eval_both.py` runner, nuplan pass (build then run_eval):

       identity = inspect_reactive_checkpoint_identity(ckpt)
       payload = torch.load(ckpt, map_location="cpu", weights_only=False)
       config = payload["config"]
       stage = ReactiveTrainingStage(config["training_stage"])
       model = AutoE2E(backbone=str(config["backbone"]),
                       embed_dim=int(config["embed_dim"]),
                       is_pretrained=False,
                       **reactive_model_kwargs(stage, num_views=int(config["num_views"])))
       model.load_state_dict(payload["model_state_dict"])
       assert isinstance(model.Reactive_E2E.TrajectoryPlanner, GRUPlanner)
       loader = make_multi_dataset_loader(SHARD_DIRS, batch_size=4,
           num_workers=2, split="all", val_fraction=0.0, shuffle=0,
           pin_memory=True, prefetch_factor=1, max_active_loaders=1,
           decode_future_frames=False, decode_front_camera_fpn=False)
       metrics = evaluate_reactive_multitask(
           model, loader, stage=stage, device=device,
           include_counterfactuals=False,
           include_route_swap_counterfactual=False,
           reuse_precomputed_image_bev=False,
           include_route_gradient=False,
           camera_fpn_cache=None,
           inference_autocast_dtype=None)

   The A3 template (cell 36) performs the same operations in the
   same order with the same arguments — verified mechanically:
   the loader argument block and the
   `evaluate_reactive_multitask` argument block are identical
   after whitespace normalisation, and all five build steps above
   are present verbatim. Structural differences, none of which
   touch the configuration: §7's `build()`/`run_eval()` functions
   are inlined; §7 looped over both checkpoints (this runs nuplan
   only); §7's parameter/stage asserts were gated on
   `name == "kitscenes"` and never applied to the nuplan pass —
   the template prints stage and parameter count without asserting
   them, exactly as the nuplan pass behaved.
5. **Compile checks:** every new code cell compiles (shell `!`
   lines stripped for the check), and every embedded script —
   B1 inspector test, B2 tamper test, A2 pristine-inspector test,
   the A3 eval template after placeholder substitution, and the
   embedded repair script — compiles.
6. **Cross-check mechanism simulated:** the template's
   `write_eval` was executed at the desk for both runs; the two
   generated scripts have equal line counts (89) and differ in
   exactly 3 lines — `CKPT =`, `OUT =`, `RUN_LABEL =` — which is
   what cell 40 asserts in-session. Both generated scripts compile.

## Design decisions

- **Pristine handling:** a snapshot copy of
  `reactive_stage_runner.py` is taken in §B1 before patching;
  §A2 and §A3 restore from it and prove the restore by SHA-256
  equality plus an asserted-empty `git diff`. The inspector that
  runs in §A2 and eval 2 is therefore their unmodified code,
  byte-for-byte the pinned checkout.
- **One eval template, two generated scripts:** both A3 runs are
  generated from a single template in cell 36, so the
  configuration cannot drift between the runs; cell 38 reuses the
  `write_eval` defined in cell 36 (noted in the cell — re-run
  cell 36 first if cell 38 is run in a fresh kernel).
- **Fragments then summary:** each proof cell writes a small
  result JSON; the final cell assembles `fix_proof_summary.json`
  from the fragments and the two metrics files, so a failed or
  skipped proof shows up as a null in the summary and a MISSING
  line in the zip rather than being silently absent.

## Problems hit while building

- The first draft of the builder script embedded the patch via
  nested triple-quote escaping that did not parse cleanly; it was
  replaced with a placeholder-token substitution before any
  notebook was produced. No defect reached the deliverable: the
  embedded copies in the final notebook are ast-extracted and
  byte-compared (check 3).
- The first verification pass failed to parse cell 20 because
  `ast` cannot parse IPython `!` shell lines; the verifier (not
  the notebook) was fixed to strip shell lines before parsing.
  All checks then passed.

## Honest grade: (b)

Pieces verified, seam untested. The machinery is byte-identical
to the grading re-run notebook that ran end-to-end on Nov 18; the
embedded patch and repair script are byte-identical to the
desk-tested deliverables; every new script compiles and the
cross-check mechanism was simulated at the desk. What no desk
work can prove is the session itself: the patched module imported
under real torch, the repair's torch round-trip, and the two
~50-minute evals. Those are precisely what the notebook exists to
run — it becomes grade (a) only when it has run end-to-end in
Colab and the zip comes home.
