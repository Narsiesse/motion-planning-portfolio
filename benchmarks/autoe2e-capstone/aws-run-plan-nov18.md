# AWS run plan — the official AutoE2E evaluation, Nov 18, 2026

Status: desk research only. No AWS account actions taken,
no spend authorised. SUPERSEDED AS AN EXECUTION ROUTE
Nov 18, 2026, 12:47, by his ruling: Colab for all —
AWS dropped. The verified Colab route (paid units,
L4/A100, per-scene sharding, full protocol) produces
the capstone number; this document is retained as the
protocol map that campaign follows. This plan maps their official
evaluation path from the pinned source so the capstone
run can be executed later on the account owner's word.

Source: github.com/autowarefoundation/auto_e2e at pinned
revision 40a75cf8a26b60f6b094125e3924fe0bdb427b02
(fetched explicitly — it is not an ancestor of the
default branch — and verified with git rev-parse before
reading). File paths below are repo-relative. Anything
not established from the source is marked UNVERIFIED.

## (a) Official entry points and orchestration

Registration (one-time, per code revision):

- CodeBuild project using `Platform/buildspec-register.yml`
  registers `Platform/pipelines/workflows.py`, and
  `Platform/buildspec-register-distributed.yml` registers
  `Platform/pipelines/distributed_training.py`
  (buildspec-register-distributed.yml lines 57–63 area;
  env in that file: FLYTE_PROJECT=auto-e2e,
  FLYTE_DOMAIN=development, AWS_DEFAULT_REGION=us-west-2).
  Images are pinned by ECR digest in the same step
  (auto-e2e/training, auto-e2e/data-prep).
- Flyte itself is the flyte-core Helm chart on EKS
  (`Platform/infra/modules/flyte/main.tf`, helm_release
  "flyte", chart "flyte-core"), backed by RDS and S3.

Run order for the official KITScenes val evaluation:

1. **Shard creation** — workflow
   `wf_create_kitscenes_evaluation_sharded`
   (`Platform/pipelines/workflows.py`, line 9864):
   `plan_fanout_partitions` over the pinned KITScenes
   source with partition_size=1 (one scene per
   partition, max_partitions=600, data_role="benchmark",
   label_stride=10), then `_map_dataset_partitions`
   ingests, labels and packs each scene into one
   FlyteDirectory. Output: a list of 117 shard
   directories for val, held in Flyte's S3-backed data
   store.
2. **Evaluation** — workflow
   `wf_evaluate_reactive_kitscenes_val`
   (`Platform/pipelines/distributed_training.py`,
   line 4457), exactly two task nodes in order:
   - Task 1: `evaluate_reactive_kitscenes_checkpoint`
     (task decorator line 3236; function line 3257).
     Inside: checkpoint identity inspection
     (`inspect_reactive_checkpoint_identity`, imported
     from Model/training/reactive_stage_runner.py),
     dataset plan build, then their evaluator
     `evaluate_reactive_multitask`
     (reactive_stage_runner.py, line 1191).
   - Task 2: `publish_reactive_kitscenes_evaluation`
     (line 3802): logs the report to MLflow
     (MLFLOW_TRACKING_URI env) and registers the model;
     the workflow returns the report file, its SHA-256,
     the checkpoint SHA-256 and epoch, the MLflow run id
     and the registered model name/version.
   Their own test pins this shape:
   `Model/tests/test_reactive_distributed_workflow.py`
   (`test_kitscenes_val_workflow_enforces_primary_inventory`)
   asserts the two nodes, source_split "val", batch 5,
   117 partitions, stateful cache True, and the publisher
   identity.

A second workflow, `wf_evaluate_kitscenes_benchmark`
(workflows.py, line 9247), scores a checkpoint
retrospectively at batch 4, non-stateful. It is NOT the
official val path and must not be substituted for it.

Launching is by pyflyte against the registered workflows
(the pattern in `Platform/scripts/launch_17batch_fullrun.sh`:
`pyflyte run --remote --wait`, project auto-e2e, domain
development, run from an EC2 host with the Flyte config).
That script itself drives an L2D training run, not this
evaluation — cited for the launch mechanics only.

## (b) Data staging — what must be where

Dataset source of truth (no manual download needed; the
shard workflow pulls it inside the cluster):

- HF repo `KIT-MRT/KITScenes-Multimodal`, data revision
  `6fde0034446669e2ed7235e4c7fe323cd23d599d`, SDK revision
  `7765cdec5490894266070ab46e23724b58b3da42`
  (`Model/data_parsing/kit_scenes/source.py`, lines
  15–17). Scene inventory is read from
  `data/sequence_archives.csv` at that revision; the val
  split file's SHA-256 is pinned in the same file.
- Official val inventory (distributed_training.py lines
  100–106 and source.py lines 19–23): 117 scenes,
  11,035 samples, scene-UID SHA-256
  421858c6c6767deb6b486cc8d64628a7dd5eded25858e4d2a8354af15f4c369a,
  dataset version "v3.5".

Where things live on AWS:

- Packed shards: FlyteDirectory outputs in Flyte's
  S3-backed store. The platform's buckets are created by
  `Platform/infra/modules/storage/main.tf` as
  `<cluster>-datasets-<account-id>`,
  `<cluster>-checkpoints-<account-id>` and
  `<cluster>-artifacts-<account-id>`. Which bucket/prefix
  Flyte assigns to workflow outputs is Flyte
  configuration — UNVERIFIED at key level from the
  source read; it does not need to be known in advance,
  because step (a).1 produces the shard references that
  step (a).2 consumes.
- Checkpoints: passed to the workflow as FlyteFile
  inputs; pyflyte uploads the local .pt into the same
  Flyte store at launch. Both files are public on HF
  (AutowareFoundation/auto_e2e): kitscenes-epoch-5
  (SHA-256 120a21639d9767d512eea645be0a83b01476c9e0366
  a8b957ac51b7ead1bd762...) and nuplan-epoch-5 (SHA-256
  ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1
  f74ffb31df29b — also pinned in their code,
  distributed_training.py lines 89–91). Verify both
  hashes after download, before launch — same hard gate
  as our Colab sessions.
- Ray storage default `s3://auto-e2e-platform-checkpoints/ray-train`
  (distributed_training.py lines 61–64; their account
  appends the account id) belongs to the training tasks.
  The evaluation path does not use Ray.
- Working set on the node: the evaluation task requests
  420Gi of ephemeral storage (see (d)), so shards and
  caches are staged onto node-local storage by Flyte at
  task start; no separate manual staging step exists.

Issue #210 caveat (see references-issue-210-gt-conversion.md):
the v3.5 ground truth (`trajectory_xy_m`) is the legacy
conversion — a UTM-grid-referenced yaw applied to
true-north deltas; the maintainer kept v3.5 as the
explicitly labelled legacy reproducibility track and
directed cross-model comparisons to ground truth
recomputed from official poses.txt. Consequences for
this run: (i) the official workflow enforces dataset
version "v3.5" in its report verification (expected
values at distributed_training.py lines 1370–1400), so
the AWS run reproduces the published protocol exactly
and its number is comparable to their published 0.745 m
ADE @ 3 s headline — that is the point of the capstone;
(ii) the resulting number must be labelled legacy-track
in the exhibit, and never mixed into a ranking against
poses.txt-recomputed ground truth.

## (c) Official configuration for the primary val run

Each item confirmed from code, not assumed:

- **Batch size 5** — `KITSCENES_PRIMARY_VAL_BATCH_SIZE = 5`
  (distributed_training.py line 106); the workflow binds
  it (line 4467); a guard raises for any other batch
  size on the official val inventory (lines 3340–3345);
  without the stateful cache the cap would be 4 (lines
  3300–3310).
- **Stateful rollout** — the workflow binds
  `use_stateful_camera_fpn_cache=True` (line 4470);
  `KITSCENES_STATEFUL_CAMERA_FPN_BATCH_SIZE = 5` and the
  inference cache policy string
  "stateful_camera_fpn_5lane_v1" (lines 107–111) are
  part of the expected report values; stateful mode
  itself requires batch size 5 (guard, lines 3324–3331).
  Stateful and the route gradient are mutually exclusive
  in their runner; the official policy below has the
  gradient off, consistently.
- **BF16** — `_kitscenes_evaluation_precision_policy()`
  (lines 150–155) returns dtype "bfloat16",
  autocast_enabled True, device_type "cuda", policy
  version "cuda_bfloat16_autocast_v1" (line 115); the
  dict is embedded in the expected report values, so a
  run at any other precision fails their own official
  verification even if it executes.
- **Counterfactuals** — `_kitscenes_route_usage_evaluation_policy`
  (lines 133–145) for the primary val (mapless_test
  False) returns counterfactuals_enabled True,
  input_gradient_enabled False,
  route_swap_counterfactual_enabled False,
  reuse_precomputed_image_bev True, policy version
  "route_zero_reused_image_bev_no_grad_v2". Note the
  asymmetry: counterfactuals ON is official; the route
  gradient OFF is also official. Our Colab grading run
  had counterfactuals off — the one true deviation of
  that pair — and this run closes it.
- Also bound by the workflow: num_loader_workers=4,
  expected_val_partition_count=117 (line 4467–4471);
  expected sample count 11,035 and maximum labeled
  horizon 50 steps appear in the report verification
  (lines 1370–1400). Trajectory inference policy:
  "deterministic_gru_no_noise_v1" (line 112).

## (d) GPU / instance requirements the code implies

- The evaluation task requests exactly 1 GPU, 6 CPU,
  28Gi memory, 420Gi ephemeral storage, retries=1, on
  the Kueue queue "gpu-validation"
  (distributed_training.py lines 3236–3256).
- The Karpenter NodePool "gpu-validation"
  (`Platform/k8s/karpenter-nodepools/gpu-nodepool.yaml`)
  admits exactly one instance type: **g6.2xlarge**
  (line 25), us-west-2a, capacity-type "reserved", pool
  limits 2 nodes / 2 GPUs. g6.2xlarge = 1× NVIDIA L4
  (24 GB), 8 vCPU, 32 GiB RAM.
- The L4 is compute capability 8.9, which satisfies the
  BF16 requirement (torch BF16 needs CC >= 8.0) created
  by the precision policy in (c). This is the exact wall
  the free Colab T4 (CC 7.5) cannot cross.
- The p5en.48xlarge Capacity Blocks in the repo
  (`Platform/scripts/p5en_capacity_block.py`,
  NodePool "p5en-capacity-block") are the TRAINING pool.
  They are not required for evaluation; do not budget
  for them.
- One caution: the validation pool demands capacity-type
  "reserved". Whether Karpenter can provision a
  g6.2xlarge in us-west-2a without a pre-purchased EC2
  Capacity Block / on-demand capacity reservation is
  UNVERIFIED from the source. Treat arranging reserved
  capacity (or relaxing that requirement in our own
  copy of the manifest) as a setup decision point, and
  see the quota step in (f).

## (e) Cost model — one full run, both checkpoints

Every figure is an ESTIMATE with its derivation shown.
Prices as accessed Nov 18, 2026: g6.2xlarge on-demand,
us-west-2, $0.9776/hour (AWS Price List figure via
CloudPrice). EKS control plane $0.10/hour (AWS list).

Base rate (measured, ours): on a Tesla T4, FP32,
stateless, batch 4, counterfactuals off, their evaluator
ran 110 samples in 2,998.5 s (Nov 17 grading session) =
27.3 s/sample. Scaled linearly: 11,035 samples =
~301,000 s ≈ **83.6 GPU-hours per checkpoint** at the T4
rate. (Our additional ~50-minute capture pass is our own
grading step, not part of their evaluation, and is
excluded.)

Speed assumption (stated explicitly): the official
configuration moves to an L4 with BF16 autocast and
batch-5 stateful caching, but turns counterfactuals on,
which adds compute. Net end-to-end speedup over the T4
base is assumed **3×, sensitivity range 2×–5×**. The
direction of the counterfactual and cache effects
individually is UNVERIFIED; the range is the honest
expression of that.

- Compute, kitscenes-epoch-5: 83.6 / 3 ≈ 27.9
  instance-hours (range 16.7–41.8) → **≈ $27**
  (range $16–$41).
- Compute, nuplan-epoch-5: identical shape → **≈ $27**
  (range $16–$41) IF it could run to completion. As
  published it cannot: the identity gate stops it in
  the first minutes (see nuplan-hash-extraction-nov18.md),
  so the realistic spend on the nuplan attempt is under
  $1. The $27 figure is the cost of the completed pass
  if the vendor ever republishes a consistent artifact.
- Compute subtotal, both checkpoints completed:
  ≈ 55.7 instance-hours → **≈ $54 (range $33–$82)**.
- EKS control plane across a ~56-hour run window:
  56 × $0.10 ≈ **$6**. (If the platform is left running
  24/7 beyond the run, idle platform cost — EKS, RDS,
  MLflow, node minimums — is additional and UNVERIFIED;
  not modelled here. Teardown or time-boxing is the
  control, see (f).)
- Shard creation (step (a).1): CPU-only data-prep tasks
  over 117 scenes. No runtime data exists in the source
  to derive from; rough estimate **$2–$10**, flagged as
  the weakest number in this model.
- Storage: packed val shards, estimated from our two
  verified mirror partitions (2.04 MB/sample for the
  10-sample partition, 1.38 MB/sample for the
  100-sample partition) → ~15–22 GB for 11,035 samples
  → S3 standard at $0.023/GB-month ≈ **under $0.55/month**.
  Checkpoint uploads 2 × 335 MB: negligible. Data
  transfer: HF download ingress and same-region
  S3-to-EKS traffic are $0 on our bill.
- **Total estimate for the run window: roughly $65–$100**
  (compute-dominated), excluding human time. This
  supersedes the Nov 17 back-of-envelope $10–$15, which
  did not survive contact with the measured T4 rate:
  even at the optimistic 5× speedup, compute alone is
  ~$33.

The dominant risk to this model is not price but wall
time and capacity: a single-GPU run of ~28 hours per
checkpoint must survive inside Flyte/Kueue with the
task's retries=1, and g6 capacity in us-west-2a must
actually be provisionable (see (d)).

## (f) Human setup steps, in order

Steps marked OWNER must be done by the account owner
personally; ADMIN steps need an admin-level IAM
identity the owner creates; the rest are operator work
once credentials exist.

1. OWNER — Create the AWS account: legal identity,
   payment method, phone/email verification. Cannot be
   delegated.
2. OWNER — Secure the root user (MFA), set a billing
   alarm and a budget alert before any resource exists.
3. OWNER — Create the admin IAM identity (or IAM
   Identity Center user) that all later steps use; hand
   over credentials through the secure vault, never chat.
4. ADMIN — Request EC2 service-quota increases for G6
   instances in us-west-2 if the account's default GPU
   quota is zero (common on new accounts). Approval is
   AWS-side and can take days; file early. (Standard AWS
   behaviour, stated from platform knowledge, not from
   their source.)
5. ADMIN — Decide the capacity question from (d):
   purchase an EC2 Capacity Block / capacity
   reservation for g6.2xlarge in us-west-2a, or adjust
   the copied NodePool manifest to on-demand. A purchase
   is a spend commitment — OWNER approves it explicitly.
6. Operator — Run `Platform/infra/bootstrap.sh` once
   (Terraform state bucket + DynamoDB lock table), then
   `terraform init` / `apply` in `Platform/infra`
   (modules: VPC, EKS, storage, ECR, RDS,
   training-operator, Kueue, MLflow, Flyte, CodeBuild,
   CloudFront/auth edge).
7. Operator — Run `Platform/infra/post-apply.sh`
   (kubeconfig, GPU capacity and queue manifests,
   training image build + push to ECR, GPU smoke pod),
   then `post-apply-phase2.sh`.
8. Operator — Register the workflows via the CodeBuild
   register projects (buildspec-register.yml,
   buildspec-register-distributed.yml), pinning the
   training image by ECR digest.
9. Operator — Launch `wf_create_kitscenes_evaluation_sharded`
   (source_split "val"); confirm 117 shard outputs and
   the inventory checks (scene count, UID hash) before
   proceeding.
10. Operator — Download both checkpoints from HF,
    verify SHA-256 against section (b) values, and
    launch `wf_evaluate_reactive_kitscenes_val` for
    kitscenes-epoch-5 with the shard list and the
    expected model version. Monitor in Flyte; retrieve
    the report and MLflow run id from the outputs.
11. Operator — Launch the same workflow for
    nuplan-epoch-5, expecting the identity-gate failure
    within minutes. Record the failure output as
    evidence. Do not bypass the check (standing ruling);
    the completed nuplan pass only becomes possible if
    the vendor republishes a consistent artifact.
12. OWNER — Decide teardown vs keep: `terraform destroy`
    (or targeted scale-to-zero) once reports are safely
    downloaded, so the platform does not idle-bill.
    Keep the S3-held reports and this plan either way.

Estimated human time (estimate, from the shape of the
above, not from source): the Nov 17 estimate of 2–4 days
of setup still stands for a first pass through steps
6–10, most of it waiting on builds, registration and
quota rather than typing. The Colab harvest has already
mapped their pipeline's behaviour, which is what makes
the shorter end plausible.

## Open items marked UNVERIFIED

- Exact S3 bucket/prefix Flyte assigns to workflow
  inputs/outputs in this platform's configuration.
- Whether "reserved" capacity type blocks provisioning
  without a purchased capacity reservation.
- Individual cost/runtime of the shard-creation workflow.
- Net speed effect of counterfactuals-on and the
  stateful cache versus the T4 base rate (modelled as a
  range in (e)).
- Idle (24/7) cost of the full platform if left running.
