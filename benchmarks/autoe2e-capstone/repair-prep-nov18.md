# Fix A — artifact repair: preparation and validation (Nov 18, 2026)

The script: `repair_nuplan_checkpoint.py` in this folder. It loads
the published nuplan-epoch-5 checkpoint with torch, computes the
metrics digest from the payload's own metrics by their canonical
method, inserts it as `metrics_sha256`, saves to a NEW file (the
original is never overwritten), and prints the recomputed
config / metrics / state digests plus the new file's SHA-256.

**Sequencing: Fix A runs FIRST in the next Colab session** (the
user's ruling, Nov 18); Fix B (the inspector patch) follows. This
document is the desk preparation for that run.

## Placement evidence — where metrics_sha256 lives

From the stub-unpickled **kitscenes-epoch-5** payload (a healthy
three-digest payload), top-level keys, in order:

    model_state_dict, config, config_sha256, metrics_sha256,
    model_state_sha256, epoch, metrics, training_state,
    optimizer_state_dict, scheduler_state_dict

`metrics_sha256` is a **top-level payload key**, fourth position:
immediately after `config_sha256`, before `model_state_sha256`.
Its value is the 64-char hex digest string. The nuplan payload's
key order is identical except that `metrics_sha256` is missing —
the gap sits exactly where the healthy payload carries the field.
The order also matches their save path's payload construction
(`Model/training/reactive_stage_runner.py`, ~line 2365 at the
pinned revision), which builds the dict in this order. The repair
script rebuilds the payload in this order with the computed
digest inserted at that position; any extra keys would keep their
original relative order after the known ones.

## Digest re-computation — confirmed here

From the stub-unpickled nuplan payload (184 metrics keys, all
plain JSON data), by their canonical method
(`json.dumps(dict(metrics), allow_nan=False, ensure_ascii=True,
separators=(",", ":"), sort_keys=True)`, SHA-256 over the ASCII
bytes):

    computed metrics_sha256 =
    ac270ade61c3d280900bad866652ad83e6186d64338684764af1586942ad6d4f

**Identical to the Nov 18 extraction value.** Supporting
re-computations from the same payloads, all matching the stored
values: nuplan config digest `e06fb394…a0`; kitscenes config
`03105a36…2ee` and metrics `5df5b910…49e`. The model-state digest
algorithm was also reproduced exactly in this pass (a replica
over stub tensors reading the real bytes from the .pt zips): it
returns the stored state digest for BOTH files — kitscenes
`3ff76c0b…e47`, nuplan `30ad1af5…d9e` — so the repair script's
pre-repair gates (recomputed config and state digests must equal
the stored ones before anything is inserted) rest on mathematics
verified here, not on trust.

## Payload-level validation of the repair itself

In the Fix B harness (test 5, fix-b-test-results-nov18.md), a
nuplan payload with `ac270ade…d4f` inserted at the healthy
position was run through the inspector's comparison logic:
**normal pass, no warning, all three digests satisfied.** That
is precisely the payload state `repair_nuplan_checkpoint.py`
writes. What remains unproven until the session is only the
torch load/save round-trip around that payload — the file the
script writes must load under real torch and re-digest to the
same three values, which the script itself checks and prints
after saving (round-trip MATCH lines), alongside proof the
original file's hash is unchanged.

## The script's safety properties (as written)

- Anchored input: refuses any file whose SHA-256 is not the
  pinned published artifact `ca8b43d7…f29b`.
- Never overwrites: refuses if the output path exists or equals
  the input; re-hashes the original at the end and prints
  UNTOUCHED.
- Pre-repair gates: recomputed config and model-state digests
  must equal the stored values, else it stops.
- An existing `metrics_sha256` is verified, never repaired over:
  correct → "already healthy", nothing written; wrong → hard
  error (a tamper case, not a repair case).
- Expected values for the run are printed in the script's
  docstring, including the honest note that the repaired file's
  whole-file hash must differ from the pin — its identity is
  anchored by the three embedded digests, all verified in the
  round-trip, plus the printed record.

## Honest grade: (b)

Logic and placement checked here — digest mathematics
reproduced digit for digit on both real payloads, insertion
position read off the healthy sibling payload, and the repaired
payload state proven against the inspector's own comparisons.
The seam untested: the torch load/save round-trip, which no
machine without torch can exercise. The script is built to grade
itself on that seam when it runs (round-trip MATCH lines or a
hard failure), and the Colab session is where that seam
gets exercised. Sequencing per the final call (Nov 18,
11:31): Fix B leads the fix order; this repair follows
it in the session.
