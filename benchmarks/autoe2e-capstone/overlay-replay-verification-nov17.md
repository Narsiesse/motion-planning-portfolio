# AutoE2E — Overlay-Replay Artifact Verification (Nov 17, 2026)

> What this is: a desk verification of the vendor's own published
> evaluation artifact. What it is NOT: a reproduction. The model was
> not run by us. Labels follow his Nov 17 verification rule.

## The artifact

`evaluations/overlay-replay-v1/kitscenes-val/kitscenes-epoch-5/report.json`
in the Hugging Face release `AutowareFoundation/auto_e2e`
(read in full Nov 17, 2026).

Its own stated limitation, verbatim: *"Trajectory metrics replay the
published deterministic control overlay and do not rerun the model."*

Identity material inside the report: dataset `kitscenes-val` v3.5,
117 source partitions, 11,035 target samples, dataset manifest
SHA-256 `4a12ede7…f05`, overlay set SHA-256 `d38f6b4b…7e7`,
sample-UID SHA-256 `00f82420…925`, 140 overlay objects covering
13,525 overlay samples, inference policy `gru` planner,
`semi_implicit_unicycle_v1` control rollout, dt 0.1 s, no stochastic
noise. Sample tar bytes streamed: 7,770,572,800 (~7.8 GB).

## The check: report vs the model card's published table

The card's "KITScenes-Multimodal Validation (cameras + HD map +
route)" table for KITScenes Epoch 5, against the report's raw values:

| Metric | Card (published) | Report (raw) | Match |
|---|---|---|---|
| ADE @ 1 s | 0.147 | 0.14720280881581088 | ✓ |
| ADE @ 2 s | 0.373 | 0.3729208092788606 | ✓ |
| ADE @ 3 s | 0.745 | 0.744916487594762 | ✓ |
| ADE @ 5 s | 1.941 | 1.9405047441156529 | ✓ |
| FDE @ 1 s | 0.285 | 0.28501037315538935 | ✓ |
| FDE @ 2 s | 0.924 | 0.9239302700556777 | ✓ |
| FDE @ 3 s | 2.020 | 2.0195565863793923 | ✓ |
| FDE @ 5 s | 5.564 | 5.564463390564478 | ✓ |
| Mean abs lateral error | 0.984 | 0.9844258828682012 | ✓ |
| Mean abs longitudinal error | 1.402 | 1.402497202309407 | ✓ |
| Sample count | 11,035 | 11,035 at every horizon | ✓ |

Every published figure is the report's raw value rounded to the
card's printed precision. No discrepancies found. Also in the
report, unpublished on the card: non-finite prediction count **0**,
valid horizon coverage 0.78125 (551,750 of 706,240 timesteps),
ADE/FDE @ 6.4 s null (KITScenes labels stop at 5 s).

## Verdict — what this verification does and does not establish

- **Established:** the vendor's published validation table is
  internally consistent with the vendor's own underlying report
  artifact, at full precision, with the dataset and overlay
  identified by SHA-256 hashes. The numbers were not rounded into
  existence or transcribed loosely between their own documents.
- **Not established:** that the numbers are *correct*. Both
  documents are the vendor's; the metrics replay stored control
  overlays rather than re-running the model; and the ground truth
  is the shards' `trajectory_xy_m` field, which carries the
  upstream coordinate-conversion caveat (issue #210). This is
  artifact verification — one rung below reproduction, and the
  piece labels it so wherever it is cited.
- **Number discipline (unchanged):** this report is the
  11,035-sample protocol — its ADE @ 3 s (0.744916…) rounds to the
  full-table **0.745**. The headline **0.744** belongs to the
  separate 202-keyframe comparison table and is never sourced
  from this file.

## Companion finding: the predictions themselves are not downloadable

Checked Nov 17, 2026 via the Hugging Face API tree listings of the
release: `evaluations/` contains **only** the four `report.json`
files (val/test × both checkpoints); `datasets/` contains only the
input validation shards; there is no overlay or predictions
directory anywhere in the release. The per-sample predictions the
report scores exist as the hashed overlay set behind the vendor's
DataModelConsole dashboard — referenced, not shipped.

Consequence for the build-ons: feasibility grading, the per-scene
breakdown, and the failure gallery cannot run on downloaded
predictions, because there are none to download. They need model
outputs generated locally — which is what the banked local-adapter
session is for (load the checkpoint per the card's quick start,
run inference over downloaded shards with our own loop, grade
those outputs). The smoke session is that work's foundation: it
proves the pinned code and checkpoint load and run on a machine
we control.
