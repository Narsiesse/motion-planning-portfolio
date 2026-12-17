# Fix B — inspector legacy path: patch and test results (Nov 18, 2026)

The patch: `fix-b-inspector-legacy-path.patch`, a unified diff
against `Model/training/reactive_stage_runner.py` at the pinned
revision 40a75cf8a26b60f6b094125e3924fe0bdb427b02.

What it does: in `inspect_reactive_checkpoint_identity`, when the
metrics comparison fails *because the payload carries no
`metrics_sha256` at all*, the patched code checks the training
loader's legacy anchor — the whole-file SHA-256 must equal the
pinned published artifact (table: file hash → required epoch,
mirroring `NUPLAN_EPOCH5_TRAJECTORY_ROUTE_CHECKPOINT_SHA256` and
`load_stage_a_parent`'s `pinned_checkpoint_sha256_v1` conditions)
and the payload epoch must be the pinned int (5). If both hold, the
identity is accepted with a loud printed WARNING naming the legacy
anchoring, the profile `nuplan_trajectory_route_v1`, and the
computed-but-unrecorded metrics digest. Every other case behaves
exactly as the original: the config and model-state digests are
still verified on their own iterations, a present-but-wrong
metrics digest still raises, and a legacy-shaped payload in any
other file still raises. The function's return value and signature
are unchanged (its one caller, the evaluation workflow in
`Platform/pipelines/distributed_training.py`, is unaffected).

Patch integrity: `git apply --check` passes on a pristine pinned
tree, and applying it reproduces, byte for byte, the file the
tests below ran against (diff-verified).

## How the tests were run (read before quoting)

torch is not installed in this sandbox, so the patched module
cannot be imported whole (it pulls the full training stack). The
harness (`test_fix_b.py`, kept with the stub machinery in the
goal's hidden_files scratch) is the closest honest equivalent:

- The functions under test — `inspect_reactive_checkpoint_identity`
  and the `reactive_config_sha256` / `reactive_metrics_sha256`
  digest functions, plus the patch's LEGACY constants — were
  extracted **verbatim** from the patched file (ast source
  segments) and executed. The control flow being tested is
  byte-identical to the patch deliverable.
- `torch.load` was replaced by a stub unpickler (zipfile + pickle,
  the Nov 18 extraction technique): plain payload data is recovered
  exactly; tensors become metadata stubs (storage key, dtype,
  offset, shape, strides).
- `reactive_model_state_sha256` was replaced by a replica over the
  stub tensors that reads the real tensor bytes from the .pt zip
  and performs their algorithm exactly (sorted names, per-tensor
  JSON metadata, length-prefixed metadata and bytes). **The
  replica was validated before the tests ran: it reproduces the
  stored model_state_sha256 of BOTH real checkpoints digit for
  digit** — kitscenes `3ff76c0b…e47`, nuplan `30ad1af5…d9e`. (Its
  first version had a real bug — a strided view that mapped the
  last tensor axis to single bytes; caught by a brute-force
  index-arithmetic cross-check, fixed, then validated.)
- Everything else the function touches is real: it computes the
  whole-file SHA-256 itself from the actual file bytes, and the
  epoch and key set come from the actual payloads.

What was NOT run: the patched file under real torch. That
integration remains for a Colab session; nothing in the patch
touches torch-facing code (the change is one comparison loop plus
two module constants).

## Results — all six runs behaved as designed

**Test 0 (baseline). ORIGINAL inspector, real nuplan file.**
Raised `ValueError: Reactive checkpoint metrics_sha256 does not
match its payload` — the Nov 17 grading-session failure,
reproduced exactly.

**Test 1. Patched inspector, real kitscenes-epoch-5 file.**
Normal pass, no warning. Returned digests equal the stored ones:
checkpoint `120a2163…d762`, config `03105a36…2ee`, metrics
`5df5b910…49e`, model_state `3ff76c0b…e47`.

**Test 2. Patched inspector, real nuplan-epoch-5 file.**
Legacy accept, with the warning printed:

> WARNING: legacy checkpoint identity accepted via
> pinned_checkpoint_sha256_v1: this checkpoint has no embedded
> metrics_sha256, so its metrics identity is anchored to the
> pinned whole-file SHA-256
> ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b
> at epoch 5 (parent profile 'nuplan_trajectory_route_v1'),
> mirroring the legacy path in load_stage_a_parent. Config and
> model-state digests are still verified against the payload.
> Computed metrics_sha256 (not recorded in the file):
> ac270ade61c3d280900bad866652ad83e6186d64338684764af1586942ad6d4f

Returned model_state digest `30ad1af5…d9e` — the state digest was
still fully verified on the legacy path; only the metrics
anchoring changed.

**Test 3. Patched inspector, byte-tampered nuplan copy.**
Tamper design: one byte appended at EOF. The payload stays fully
loadable and every embedded digest still matches; only the
whole-file SHA-256 changes (`fc2abf36…4903`). Result: legacy path
refused, `ValueError: Reactive checkpoint metrics_sha256 does not
match its payload`, no warning. (An earlier design — flipping a
byte inside a tensor data entry — was caught even earlier by the
zip layer: `Bad CRC-32 for file 'checkpoint/data/337'` at read
time, before the identity logic ran. That observation is why the
tamper was moved to EOF: it isolates the refusal in the
inspector's own pinned-hash condition, which is the logic under
test.)

**Test 4. Patched inspector, nuplan payload with a deliberately
wrong `metrics_sha256` inserted** (`00…00`, at the healthy key
position, in a rebuilt zip). Result: `ValueError: Reactive
checkpoint metrics_sha256 does not match its payload`, no warning
— a recorded digest is always verified; the legacy path is only
for an *absent* digest, exactly as in `load_stage_a_parent`.

**Test 5 (bonus — Fix A's payload-level validation). Nuplan
payload with the CORRECT computed digest inserted**
(`ac270ade…d4f`, healthy position, rebuilt zip). Result: normal
pass, no warning, all three comparisons satisfied by the
unmodified comparison logic. This is the state the Fix A repair
script produces; see repair-prep-nov18.md.

Full harness output: `fix-b-harness-output.txt`, kept with the
harness in the goal's hidden_files scratch
(`autoe2e-fix-scratch/`). Both checkpoint downloads were verified
against independent records before use (nuplan file SHA-256 =
the pinned constant in their code; kitscenes file SHA-256 =
`120a2163…d762`, the artifact hash from the Nov 17 verification)
and were deleted from scratch after the runs; they re-download
in about a minute and are pinned by those hashes.
