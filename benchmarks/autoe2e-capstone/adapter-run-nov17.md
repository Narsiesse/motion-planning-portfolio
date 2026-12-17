# AutoE2E adapter — RUN, Nov 17, 2026


The adapter session (`autoe2e-adapter-session.ipynb`) ran end to
end on Colab (Tesla T4), by his hand. Their evaluator
(`evaluate_reactive_multitask`), their SHA-verified
`kitscenes-epoch-5` checkpoint, their validation data — assembled
locally from the HF release layout by the adapter.

## The run

Two attempts. Attempt 1 (CPU-class VM despite T4 being selected —
Colab handed over a machine with no visible GPU; section 1
printed NO GPU VISIBLE, sections 1–6 all passed including BATCH
PROBE OK, section 7 stopped at its first line, "Found no NVIDIA
driver"). Attempt 2, fresh runtime: GPU 0: Tesla T4 visible in
section 1, full Run all, no edits.

Section 7 gates, in order: `GPU: Tesla T4 | capability: (7, 5)` ·
checkpoint identity OK (120a21639d9767d5…, their own check) ·
parameters: 79906522 (matches the smoke's verified count; the
GRU-planner assert did not fire) · eval wall time 275.7 s ·
**ADAPTER EVAL DONE**.

## The numbers (partition part-0328a63a33c52218, 10 samples, one scene)

| Horizon | ADE (m) | FDE (m) | n |
|---|---|---|---|
| 1 s | 0.0836 | 0.1072 | 10 |
| 2 s | 0.1812 | 0.4853 | 10 |
| 3 s | **0.4128** | 1.2543 | 10 |
| 5 s | 1.2386 | 3.7355 | 10 |

Mean abs longitudinal error 0.5432 m · mean abs lateral error
1.0916 m · valid_horizon_coverage **0.78125** ·
nonfinite_prediction_count **0** · sample_uid_sha256
6d9e219d12d9501ba5dba5d02b0231dc5a71b8a792… (photo-truncated).

## Reading them — the checker version

- **ADE @ 3 s: ours 0.413 vs their published full-set 0.745.**
  Lower is **not a beat**. The slice is 10 samples from ONE scene
  (kitscenes-93b7a937-b81a-c07e-0479-c84e8acbfd89); a single easier-than-average scene
  sits below a 117-scene mean without saying anything about the
  model. What the run proves is the pipe: release bytes → their
  loader → their model → their evaluator → a number in the
  family of theirs.
- **Consistency signals that the same quantity was scored:**
  valid_horizon_coverage 0.78125 is *identical* to their
  overlay-replay report's full-set figure; nonfinite count 0,
  matching theirs; ADE/FDE grow monotonically with horizon.
- **Scene personality, honestly noted:** on the full set their
  longitudinal error (1.402) exceeds lateral (0.984); on this
  slice it inverts (0.543 vs 1.092) — a curving scene, and
  further evidence the gap to 0.745 is subset character, not a
  protocol break or a model verdict.
- Declared protocol differences stand as written in the
  notebook: subset 10 of 11,035 · FP32 (their BF16 guard refuses
  a T4) · stateless vs stateful FPN cache · counterfactuals off ·
  batch 4 · synthesized per-partition manifest.

## Prediction check

On record before the run (Nov 17, 10:07, agreed by him):
completes end to end ✓ · the 10-sample ADE lands wide of 0.745 ✓
(0.413, 45% below — wide, in the easier direction) · the run's
job is proving the pipe, not matching the number ✓.

## Claim language (his ladder: verify / reproduce / grade)

> We verified AutoE2E v1.0's published checkpoint (SHA-256,
> their identity check, parameter count) and reproduced their
> evaluation at small scale: their own evaluator, run locally
> on a 10-sample slice of their validation set under declared
> protocol differences, produced ADE @ 3 s of 0.413 m against
> their published full-set 0.745 m — a pipeline proof on an
> easier-than-average scene, not a model verdict. Grading the
> model's outputs (per-scene breakdown, feasibility, failure
> gallery) is adapter part 2, not yet built.

## What remains for the piece

100-sample scale-up (partition part-04fd06281b35eb62 — one word
in section 5, sections 5–7 re-run) to tighten the comparison ·
part 2 per-sample capture for the four build-ons · joint review
+ his explain-back of this run (review days).

## Correction — the pinned-revision checkout (Nov 17, ~11:05)

The grading session's section-2 photo showed what every Nov 17
session had silently contained: `fatal: reference is not a
tree: 40a75cf…` on the checkout line, with HEAD at the default
branch's commit instead. Verified against the GitHub API: the
pinned commit exists (Sep 29, 2026) but **diverged from the
default branch line in Aug 2026** (compare status: diverged,
merge base 21f98c52) — a plain clone never fetches it, and
Colab shell lines do not halt Run all, so the failure never
stopped a session. **This session therefore ran the default
branch's code as of session time, not the pinned revision's.**
Unaffected: the checkpoint (SHA-256 + their identity check),
the data (hash-verified release bytes), and every printed
output. Affected: any "pinned code revision" phrasing in this
piece's records — read it as default-branch code, session time.
All source READING (evaluator and loader contracts) was done
at the pinned revision via raw fetches. Fix, applied to all
three notebooks Nov 17: section 2 now fetches the commit by
SHA (route proven in sandbox) and a gate cell asserts
rev-parse HEAD equals the pinned SHA.

## Cross-revision diff verdict (Nov 17, ~11:20)

Beulah diffed the eval-path files between the pinned revision
(40a75cf) and the default-branch commit this session ran
(8a90b373). The scoring core is the same code: the evaluator
file differs only by three added lines listing an extra
training stage (L2D_CONTINUATION) in membership checks — the
ADE/FDE maths is byte-identical; control_rollout.py,
reactive_multitask.py and gru_planner.py are byte-identical;
requirements differ only by three added packages, no changed
pins. The loader (pre_extracted.py) and the model definition
(auto_e2e.py) do differ in code. Decisive empirical check is
built into the Nov 17 grading session: its capture prints the
per-scene ADE for this session's exact scene
(kitscenes-93b7a937…) under pinned code, to be compared
head-to-head with this record's 0.4128.

## His explain-back — Nov 17, 2026 (review day 1)

Asked what the adapter run proved and did not prove. His
answer, verbatim: "The adapter run proved we could verify
their claims up to a limited point, with checksums etc,
without running the EC2 model in full so it is not verify
their claimed numbers is full but that if we were to continue
to check a EC2 model that we had the right foundation built
so it would be possible to continue"

Verdict: VALID. One sharpening, given to him: the adapter
went one rung past verification — it reproduced their number
at small scale under their evaluator (verify → reproduce →
grade, this morning's ladder); the checksums belong to the
verification rung. And "EC2" names the road not taken — the
full official protocol is the Flyte/S3 setup EC2 was quoted
for; the adapter itself ran on Colab. The contrast he means,
subset vs full protocol, is the right one.

## CONFIRMED under pinned code — Nov 17, 2026, ~13:05

The grading session's capture (pinned revision, their
evaluator mirrored) printed the per-scene table: scene
kitscenes-93b7a937-b81a-c07e-0479-c84e8acbfd89, n 10,
ADE 3s 0.4128 — identical at printed precision to this
record's adapter result, which ran on default-branch code.
The cross-revision question is closed by measurement: the
loader and model-definition differences between the two
revisions do not move this number. The capture's own
faithfulness delta against the section-7 evaluator over
110 samples was 1.77e-09 m.
