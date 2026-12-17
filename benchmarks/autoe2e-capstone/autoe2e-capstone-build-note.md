Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# AutoE2E CAPSTONE notebook — build note (Nov 26, 2026)

The notebook: `autoe2e-capstone.ipynb` in this folder.
Desk machinery-check outputs: `capstone-desk-check/` in this
folder (census table, aggregator module, check script, check
summary).

**Verification grade: (a) for the machinery, at the desk; the
capstone run itself is UNRUN.** The desk check (below) ran the
aggregation and resumability code end to end on real and
synthetic data and verified every embedded constant against
the release and the pinned source. What no desk work can prove
is the GPU seam: the two full evaluations happen first on
Colab (his PAYG credits), then on a rented A100 as the
reproduction run — the sequence he decided Nov 26. This note's
predictions for those runs are written below, before either
run exists; misses stand.

## What the capstone is

The full official protocol, end to end, on the public release:

- **Both published checkpoints**: `kitscenes-epoch-5` (the
  fine-tuned checkpoint, run as published) and
  `nuplan-epoch-5` (the zero-shot checkpoint, run on the
  Fix A repaired artifact — see below).
- **All 11,035 samples**: the 117 official val partitions of
  the KITScenes val v3.5 release — every frame of the 117
  validation scenes, not the 202-keyframe subset and not the
  110-sample scoped subset of the earlier sessions.
- **Their evaluation task in evaluator terms**: the pinned
  revision's `wf_evaluate_reactive_kitscenes_val` calls
  `evaluate_reactive_kitscenes_checkpoint` with batch size 5,
  the stateful camera FPN cache, BF16 autocast, and the val
  route-usage policy (counterfactuals ON, route swap OFF,
  route gradient OFF, precomputed image BEV reused) over one
  loader spanning every partition. This notebook reproduces
  that evaluator configuration exactly; the decomposition
  into per-partition runs (below) is ours, for resumability,
  and is fenced as such wherever the numbers are stated.

## Claim fences (also stated in the notebook itself)

- The vendor's published full-set figures — kitscenes
  ADE @ 3 s **0.744916487594762** (its report.json validation
  table, 11,035 samples) and nuplan ADE @ 3 s **0.915**
  (11,035 samples) — are the like-for-like references for
  this run and live in their own fields in every summary.
  They are the vendor's numbers from the vendor's run; the
  capstone's numbers are ours, measured here, and the delta
  between the two is the result.
- The scoped numbers on record are **different
  measurements**, never quoted against the capstone:
  0.4136 (kitscenes, 110 samples, FP32 stateless),
  0.41204 (kitscenes, 110 samples, stateful BF16),
  0.7634 (nuplan, 110 samples, FP32 stateless). Same
  checkpoints, same first two partitions — a subset, under
  partly different protocols.
- The Flyte/S3 orchestration and the MLflow
  publish/registration step do **not** run here (his
  Nov 18 ruling: COLAB FOR ALL — AWS dropped). The claim is
  the number under their exact evaluator protocol; the
  orchestrator is their internal plumbing and produces no
  part of the number. As published, their own pipeline
  cannot complete the nuplan arm at all (its inspector
  rejects the file); this route can, via Fix A.
- Ground-truth caveat, inherited from the source: the
  shards' ground truth is the `trajectory_xy_m` field from
  an older coordinate conversion; upstream issue #210
  tracks rescoring against the official KITScenes
  `poses.txt`. A reproduction inherits the caveat.
- Open-loop only. Nothing here measures driving.

## The nuplan arm and Fix A

The published nuplan file carries no embedded
`metrics_sha256`; their evaluation inspector rejects it
(the Nov 17 finding). The capstone runs the nuplan arm on
the **Fix A repaired artifact**: the notebook embeds
`repair_nuplan_checkpoint.py` verbatim (byte-compared at the
desk against the staged file), runs it on a fresh copy of
the pinned download (input SHA-256 asserted
`ca8b43d7…f29b` before and inside the script), and asserts
the repaired file's SHA-256 equals the value on record
from the Nov 21 proof run, `485d4b88…a574d`. The repaired
file is then accepted by their **unmodified** inspector —
the notebook re-proves this in-session (pristine inspector
on the original must still raise the Nov 17 error; on the
repaired file it must pass with no warning). No vendor code
is patched anywhere in the capstone; Fix B (the inspector
legacy path) is not used — it stands on record as the
110-sample cross-check that both routes give the identical
number (ADE delta 0.0, Nov 21).

One construction difference, stated plainly: their official
val task refuses any checkpoint whose config stage is not
KITSCENES_FINETUNE, so it cannot run the nuplan arm in
principle. The capstone's nuplan template follows the
fix-proof §7 construction instead — model built from the
payload's own config, stage taken from the config — under
the same stateful val protocol (batch 5, BF16, cache,
counterfactual policy) as the kitscenes arm.

## The census (desk result, Nov 26)

The release's global manifest lists **140 partitions /
13,525 samples** — more than the official val set. The
official set is defined by the pinned KITScenes SDK val
split (117 scene IDs in the vendored
`pinned_splits/default_geo_split_v1_0/validation.txt`,
SHA-pinned in their code). The desk mapped every partition
to its scene by reading the first tar member name of each
shard over HTTP range requests (16 KB per shard; sample
UIDs embed the scene UUID), then selected the partitions
whose scene is in the SDK val split:

- **117 partitions, 11,035 samples — exact.** Both scoped
  partitions are in the set. The selected scenes' UID
  digest (sha256 of the sorted `kitscenes-<id>` list,
  joined by newlines) equals the vendor's pinned constant
  `KITSCENES_STANDARD_VAL_SCENE_UID_SHA256`
  (`421858c6…9a`), and the selection has zero overlap with
  the pinned train split — the two conditions their own
  official-val gate checks.
- The 23 excluded partitions (2,490 samples) are scenes in
  neither vendored split file (the test/overlap split files
  are not vendored in the repo; the vendor's val gate does
  not consult them).
- Every partition's shard and frame-pool SHA-256 was taken
  from the hub's own LFS metadata; for the two scoped
  partitions these equal the hard pins the earlier
  notebooks verified byte-for-byte at download. Checkpoint
  LFS hashes likewise match the record (kitscenes
  `120a2163…d762`, nuplan `ca8b43d7…f29b`).
- The full table is `capstone-desk-check/capstone_census.json`
  and is embedded in the notebook; at runtime the notebook
  re-verifies it against the live global manifest (sample
  counts), the vendored split files' pinned SHAs, and each
  downloaded shard's own scene probe before any eval runs.

## Resumability — the design as built

- Work is decomposed **per partition per checkpoint**
  (234 units). Each unit is one generated eval script run
  (the vendor evaluator over that partition's single shard
  directory, full stop) that writes two files into
  `/content/capstone_results/<arm>/`: the vendor metrics
  JSON verbatim, and an inventory fragment (sample count,
  the vendor inventory digest, the partition's sample UID
  list, checkpoint identity, GPU/torch, wall time). Both
  files are written to a temporary name and renamed —
  a unit killed mid-write never looks finished.
- Inside each unit, before anything is kept, the script
  cross-checks the data side against the measurement side
  with the vendor's own inventory function
  (`discover_split_inventory`): inventory sample count and
  sample-UID digest must equal the metrics' own values.
  This is the same cross-check their official task performs
  monolithically, decomposed.
- The driver loop validates every existing unit before
  skipping it (files parse; counts match the census; the
  metrics' UID digest equals the fragment's; the fragment's
  checkpoint identity matches the arm's). It prints a SKIP
  line for each finished unit — a restart **says so**, unit
  by unit — and runs only what is missing. A failed unit
  stops the loop loudly; nothing is silently skipped.
- Cross-session resume: Colab wipes `/content` between
  sessions, so the pack cell (§9) zips the whole results
  tree into one small file, `capstone_outputs.zip`. The
  restore cell (§1) unpacks it at the start of the next
  session and the driver skips everything it contains.
  Download the zip at the end of every session; upload it
  before Run all in the next. Session knobs in the driver
  cell (arms to run, max partitions, time budget) let a
  session take a bounded bite and stop cleanly between
  units.
- A stateful batch probe (§6, their batch contract, from
  the stateful notebook) runs once per session on the
  first pending partition before the first eval spends
  real time.

## Aggregation — what is exact and what is labelled

Their evaluator pools raw sums internally (per-horizon
error sums over sample counts, timestep counts, route
cell counts) and divides at the end. The per-partition
metrics therefore recombine **exactly** for everything
whose sums the metrics file carries or implies:

- sample count (sum), sample-UID identity (sha256 over
  the sorted union of the per-partition UID lists — the
  vendor's formula), the full trajectory block (ADE/FDE
  per horizon pooled by their sample counts; longitudinal
  /lateral errors pooled by valid-timestep count; coverage
  from the summed timestep counts; nonfinite counts),
  destination localization error and route-zero delta
  (pooled by their valid counts), channel valid counts.
- **One labelled exception**: route IoU / dice / precision
  / recall pool raw corridor **cell** counts inside the
  vendor function, and the metrics file does not carry
  those counts. The capstone summary pools them as
  corridor-valid-sample-weighted means of the per-partition
  values and labels them, in the summary itself, as
  weighted means — an approximation to the monolithic
  pooled-cell aggregate, which only the single monolithic
  call produces exactly. Per-partition values are exact
  vendor outputs; the range across partitions is reported
  beside the weighted mean. The headline trajectory
  numbers are not affected.
- BEV segmentation is unavailable under this protocol
  (every scoped run: `available: false`). The aggregator
  refuses to pool if any partition reports BEV available
  — that would be a protocol surprise, reported as a
  finding, not averaged over.
- A summary over a partial set labels itself PARTIAL with
  the finished counts (k of 117 partitions, n of 11,035
  samples) and never presents pooled figures as the
  capstone result. COMPLETE requires all 117 units per
  arm, the sample total 11,035, and the union UID digest
  computed over the full set.
- Decomposition fence: batches never mix scenes under
  their stateful contract, and within a scene the loader
  order is deterministic, so per-partition runs measure
  the same samples in the same order as the monolithic
  call. Bit-level identity with a hypothetical monolithic
  run is **not** claimed — BF16 kernel rounding at scene
  boundaries could differ in principle. The claim is:
  same set (UID-proven), same protocol, exact pooled
  arithmetic over vendor metrics.

## Predictions — written before any capstone run (Nov 26)

For the desk machinery check (components not yet run when
these were written):

- D1: The aggregator, fed the real 110-sample stateful
  metrics as a single partition, returns the identical
  ADE set (identity test).
- D2: A synthetic two-partition split with hand-computed
  pooled values reproduces those values to float64
  rounding (< 1e-9).
- D3: The resumability simulation (one valid unit, one
  corrupt, one count-mismatched, one missing) validates
  exactly the valid one and reports reasons for the rest;
  a PARTIAL aggregation over a subset labels itself
  PARTIAL with correct counts.

For the Colab run (the run of record) and the A100
reproduction:

- C1: Kitscenes arm completes all 117 partitions; pooled
  ADE @ 3 s lands within 0.70–0.79 of the published
  0.744916487594762 (agreement expected: same protocol;
  the band is BF16/batch-decomposition humility, not a
  hedge on the method). Coverage reproduces 0.78125.
- C2: Nuplan arm completes all 117 partitions on the
  repaired artifact; pooled ADE @ 3 s lands within
  0.86–0.97 of the published 0.915.
- C3: The full-set sample-UID digest is identical between
  the Colab run and the A100 reproduction for each arm
  (the same 11,035 samples, provable), and the two runs'
  pooled ADE @ 3 s agree to within 0.01 per arm.
- C4 (the least-proven seam, stated in advance): the
  nuplan stage (NUPLAN_FULL from its config) runs under
  the stateful cache + val counterfactual policy with no
  stage-specific refusal. If it fires, the fallback is
  the stateless FP32 configuration of the fix-proof §7
  for the nuplan arm only, labelled as a different
  protocol wherever its number appears — decided in the
  open, never silently.
- C5: Pace. The stateful scoped run's L4 estimate was
  ~50 min per 110 samples; at that pace one arm is
  ~80 hours of L4 — the capstone is a multi-session
  campaign on Colab by design (hence resumability), and
  materially faster on the A100. No wall-clock promise is
  made for either platform; per-partition wall times are
  recorded from the first session onward and the ETA is
  recomputed from measured pace in every driver print.

## Desk results already in hand (Nov 26)

- Census: 117 / 11,035 exact (above); SDK scene-UID
  digest matches their pinned constant; zero train
  overlap; hub LFS hashes match every pin on record.
- Sample-identity method: sha256 over the sorted UIDs of
  the 110 scoped samples (taken from the Nov 18 capture
  CSV) reproduces the identity on record across all five
  prior metrics files, `9029620b…dbbb`, exactly — the
  vendor formula, verified on real data.
- Pooling arithmetic: per-scene mean ADE @ 3 s from the
  same capture (10-sample scene 0.4128430779774984 —
  the adapter's 0.4128 at four decimals; 100-sample scene
  0.4136380239327749), pooled by count, gives
  0.4135657561186588 against the vendor metrics file's
  0.4135657543485815 — a 1.8e-09 residual, exactly the
  capture mirror's known fidelity (verified Nov 17 to
  1.77e-09 m), not an aggregation error. In the capstone
  the pooled inputs are the vendor's own metrics values,
  so the only residue is float64 rounding.
- The machinery-check summary (aggregator tests D1–D3,
  notebook validation, embedded-copy comparisons) is
  filed at `capstone-desk-check/capstone_desk_check_summary.json`
  when the check completes; its results are appended to
  this note.

## Seams and honest limits

- num_workers is 2, not the Flyte task's 4 — the value
  proven in every scoped Colab run. Loader parallelism
  does not change the measured set: the scoped runs at
  num_workers 0 (local), 2 (Colab) produced the identical
  sample-UID digest, and every capstone unit asserts its
  sample count and UID digest, so any loader drop would
  stop the run loudly rather than shrink the set.
- The per-partition manifests are our assembly (the same
  synthesized manifest the scoped notebooks used, labelled
  inside every shard directory): the loader path accepts
  them; their Flyte task's stricter manifest contract is
  part of the orchestration layer that does not run here.
- The official task nulls the 6p4s fields in its report
  post-processing; the partition files carry the
  evaluator's raw fields, and the capstone headlines
  1s/2s/3s/5s only.
- One GPU session sees only as many partitions as it has
  hours for; the campaign completes when the units do.
  The A100 run is the reproduction: same notebook, same
  census, same gates — a second full measurement that
  must match (C3), not a re-derivation.


## Desk machinery check — RESULTS (Nov 26, appended after the run)

Predictions D1–D3 were written above before this check ran.
The check script is `capstone-desk-check/capstone_desk_check.py`;
its summary is `capstone-desk-check/capstone_desk_check_summary.json`.
**All 16 checks PASS.**

- **D1 HELD.** Pooling the real 110-sample stateful metrics
  as a single partition returns the identical ADE set
  (ADE @ 3 s 0.41203834197737954 in, 0.41203834197737954
  out), coverage and destination error likewise.
- **D2 HELD.** A synthetic two-partition split pools to the
  hand-computed values exactly (ADE @ 3 s 0.3181818181818182
  vs 0.3181818181818182; coverage and destination error
  likewise), and pooling refuses a BEV-available partition
  with an error, as designed.
- **D3 HELD.** In the resumability simulation (one valid
  unit, one corrupt, one count-mismatched, one missing),
  validation accepts exactly the valid unit and gives a
  distinct reason for each other case; aggregation over
  the subset labels itself PARTIAL / INTERIM ONLY with
  correct counts; and a unit packed into a zip and
  restored elsewhere still validates — the cross-session
  restore path the notebook's §1/§9 implement.
- Notebook: 34 cells (22 code), no stored outputs, no
  execution counts; every code cell parses; the embedded
  Fix A repair script is byte-identical to the staged
  deliverable (12,271 chars); the embedded common code is
  byte-identical to the tested `capstone_aggregate.py`;
  the embedded census equals the desk census file; every
  on-record constant (pinned revision, both checkpoint
  hashes, the repaired hash, the scene-UID digest, both
  split-file pins, the published kitscenes figure, the
  scoped sample-UID digest) is present in the notebook.
- Template generation: the eval-template cell's
  `write_partition_eval` produces a fully substituted,
  parseable per-partition script (no placeholder survives);
  the substituted probe script parses. (Generated scripts
  were parsed, never executed — the GPU seam is the Colab
  run's to prove.)

**Grade, restated: (a) for the machinery** — census,
identity method, pooling arithmetic, resumability logic,
and every embedded copy verified at the desk on real and
synthetic data. **The capstone run itself is unrun**; C1–C5
stand as predictions for the Colab run of record and the
A100 reproduction.

## Change record — Nov 27, 2026 (appended; the Nov 26 text above stands unedited)

- **The ruling (his, Nov 27, 2026):** the capstone's run of
  record is a **rented A100 (RunPod), full protocol, both
  arms**. The **Colab PAYG leg is cut** — his words: "Colab
  is a rip off for PAYG I will not get an A100 that way."
  The second machine's role changes from a second full run
  to a **slice reproduction**: his RTX 3050 reproduces the
  **110-sample subset** (the two scoped partitions) through
  the same notebook. The stateful pipeline is already
  proven on that machine (Nov 26: ADE @ 3 s 0.412038 over
  the same 110 samples).
- **C3 as written above is superseded.** C3 required the
  full-set sample-UID digest to be identical between "the
  Colab run and the A100 reproduction," with the two full
  runs' pooled ADE @ 3 s agreeing within 0.01 per arm.
  **Amended C3:** (i) the A100 run's full-set sample-UID
  digest per arm must equal the vendor-formula digest over
  the census's 11,035 UIDs — the same-set proof now anchors
  to the census, not to a second full run; (ii) on the
  110-sample slice, the 3050 run and the A100 run must
  produce identical sample-UID digests, and pooled ADE
  @ 3 s agreeing within 0.01 per arm — the C3 comparison,
  scoped to the slice. C3's intent (same set, provable;
  two machines, one number) is unchanged.
- **Consequential, stated so nothing above misleads:** the
  verification-grade paragraph's sequence ("first on Colab
  … then on a rented A100 as the reproduction run"), the
  Predictions section header ("For the Colab run (the run
  of record) and the A100 reproduction"), and C5's Colab
  pace framing describe the superseded sequence. C1, C2
  and C4 stand as written, now read against the A100 run
  of record. C5 stands with "Colab" read as "the A100
  run": per-partition wall times are recorded from the
  first session and the ETA recomputed from measured pace,
  as written.
- **Setup prep:** `autoe2e-capstone-runpod-prep-nov27.md`
  beside this note — RunPod prices re-verified Nov 27,
  2026, pod setup steps, transfer route, approval points,
  and the 3050 slice route. **No booking has been made;
  booking waits for his word at the moment.**
