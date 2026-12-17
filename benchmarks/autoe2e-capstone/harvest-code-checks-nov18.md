# AutoE2E harvest — code checks (Nov 18, 2026)

Read from the pinned source, revision
40a75cf8a26b60f6b094125e3924fe0bdb427b02 (fetched
directly; a plain clone does not contain it). Question:
which of our declared deviations — counterfactuals +
route gradient OFF, stateless rollout, batch 4 instead
of 5 — can be closed through the local call path
(`evaluate_reactive_multitask`, no Flyte/S3)?

## 1. Counterfactuals + route gradient — YES, locally switchable

Both are keyword parameters of the local function
itself, and both default ON:

- `Model/training/reactive_stage_runner.py:1191` —
  `evaluate_reactive_multitask(...)`
- `:1197` — `include_counterfactuals: bool = True`
- `:1198` — `include_route_swap_counterfactual`
  (defaults to `include_counterfactuals`, `:1254`)
- `:1200` — `include_route_gradient: bool = True`

The Flyte KITScenes task only forwards a policy dict
into these same parameters
(`Platform/pipelines/distributed_training.py:3657–3678`,
policy built at `:133–148`). Nothing about them lives
only in the Flyte/S3 path; their own tests call the
function directly with the flags set
(`Model/tests/test_reactive_multitask.py:2614, 2786`).

One correction to our deviation list: their published
KITScenes val policy is `counterfactuals_enabled =
not mapless_test` (ON for val) but
`input_gradient_enabled = False` and
`route_swap_counterfactual_enabled = False`
(`distributed_training.py:138–141`). So our route
gradient being OFF matches their own protocol; only
counterfactuals OFF is a true deviation.

Watch-outs: route gradient cannot combine with BF16
autocast (`reactive_stage_runner.py:1223` raises) —
moot for us, the T4 runs FP32 — and cannot combine
with the stateful cache (see Q2).

Implication: one run with `include_counterfactuals=True`
closes the last real deviation in this pair; the route
gradient can stay off and still match their protocol.

## 2. Stateful rollout — YES, supported locally

The controlling parameter is `camera_fpn_cache` on the
same local function:

- `Model/training/reactive_stage_runner.py:1202` —
  `camera_fpn_cache: Any = None` (None = stateless).
  Inside the loop the runner pulls stream IDs from
  `batch["split_group_uid"]` plus timestamps and
  forwards the cache into the model call
  (`:1407`, `:1574`).
- The cache is created by
  `model.create_stateful_camera_fpn_cache()`
  (`Model/model_components/auto_e2e.py:172` →
  `Model/model_components/reactive_e2e.py:782`),
  which requires the BEVFormer T8 camera architecture
  (`reactive_e2e.py:786`).
- Their official val workflow runs stateful:
  `wf_evaluate_reactive_kitscenes_val` passes
  `use_stateful_camera_fpn_cache=True`
  (`Platform/pipelines/distributed_training.py:4470`),
  and the task sets the loader's
  `decode_front_camera_fpn=True` (`:3650`).

Costs and constraints, honestly stated: the loader
must decode the front-camera FPN companion
(`make_multi_dataset_loader(...,
decode_front_camera_fpn=True)`,
`Model/data_parsing/pre_extracted.py:3075`) and
batches must carry stream IDs and timestamps (the
model raises without them,
`reactive_e2e.py:1358–1368`) — our synthesized loader
would need both. Stateful + route gradient are
mutually exclusive (`reactive_stage_runner.py:1283`),
and stateful + counterfactuals requires
`reuse_precomputed_image_bev=True` (`:1276`).

Implication: stateful is a real local run, not a
Flyte-only feature — but it is the heaviest of the
three lifts (loader changes), and it forces a choice:
stateful OR route gradient, never both in one run.

## 3. Batch size — set on the loader, not the evaluator

`evaluate_reactive_multitask` consumes whatever loader
it is handed. Batch size is the `batch_size` argument
of the loader constructor:

- `Model/data_parsing/pre_extracted.py:3075` —
  `make_multi_dataset_loader(..., batch_size: int = 8,
  ...)`; the pipeline forwards it at
  `Platform/pipelines/distributed_training.py:3640`.

Their protocol's 5 is two constants in the pipeline
file: `KITSCENES_PRIMARY_VAL_BATCH_SIZE = 5`
(`distributed_training.py:106`) and
`KITSCENES_STATEFUL_CAMERA_FPN_BATCH_SIZE = 5`
(`:107`); the official val workflow passes 5
(`:4463`). The caps live only in the Flyte task
wrapper: non-stateful runs are capped at batch ≤ 4 and
stateful mode requires exactly 5 (`:3305–3329`). The
local function imposes no cap.

Implication: matching their 5 locally is a one-argument
change where the loader is built — and in their
protocol, batch 5 and the stateful cache travel
together.

## Net effect on the harvest list

- Counterfactuals ON: one local run, small lift —
  do it.
- Batch 5: one argument at loader construction.
- Stateful: doable locally, the big lift (front-FPN
  decode + stream/timestamp fields in the loader);
  pairs with batch 5, excludes the route gradient.
- Route gradient OFF is not a deviation from their
  KITScenes protocol at all — their own policy
  disables it. The deviation list gets shorter, and
  what remains is closable on Colab.
