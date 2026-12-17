# Nuplan checkpoint hash extraction — Nov 18, 2026

Harvest item 6 of the AutoE2E exhibit. Purpose: turn "the
published nuplan-epoch-5 checkpoint fails the vendor's own
identity check" into documented numbers — what their code
hashes, what is stored in the file, and what the payload
actually computes to.

All source citations are to the pinned revision
40a75cf8a26b60f6b094125e3924fe0bdb427b02 of
github.com/autowarefoundation/auto_e2e, fetched explicitly
(it is not an ancestor of the default branch) and verified
with git rev-parse before reading.

## 1. What their identity check hashes, and how

`Model/training/reactive_stage_runner.py`:

- `inspect_reactive_checkpoint_identity` (line 309) loads
  the checkpoint with torch.load and recomputes three
  digests over the payload, comparing each against the
  value stored in the payload itself, in this order:
  config, metrics, model_state. The first mismatch raises
  `ValueError(f"Reactive checkpoint {field} does not
  match its payload")` (lines 333–347) — the exact error
  our Nov 17 grading session hit.
- `reactive_metrics_sha256` (line 264): the metrics
  mapping is serialised as canonical JSON —
  `json.dumps(dict(metrics), allow_nan=False,
  ensure_ascii=True, separators=(",", ":"),
  sort_keys=True).encode("ascii")` — and hashed with
  SHA-256. No tensor content is involved; the metrics
  mapping is plain JSON data.
- `reactive_config_sha256` (line 253): the identical
  canonical-JSON method over the config mapping.
- `reactive_model_state_sha256` (line 275): a streamed
  hash over sorted tensor names, per-tensor JSON metadata
  (dtype, name, shape) and raw tensor bytes, each
  length-prefixed. This one cannot be reproduced without
  materialising the tensors.

## 2. The file examined

- Downloaded Nov 18, 2026 from
  huggingface.co/AutowareFoundation/auto_e2e,
  `models/nuplan-epoch-5/checkpoint.pt`,
  334,907,944 bytes.
- Whole-file SHA-256 of the download:
  ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b
  This matches the release SHA256SUMS entry, and it also
  matches the constant their own code pins for this file
  (`NUPLAN_EPOCH5_TRAJECTORY_ROUTE_CHECKPOINT_SHA256`,
  Platform/pipelines/distributed_training.py, lines
  89–91). The file is byte-exact. Nothing about this
  finding is a download or corruption problem.

## 3. Extraction method (no torch)

The .pt is a zip archive (861 entries). The payload lives
in `checkpoint/data.pkl` (406,014 bytes). It was unpickled
with a stub unpickler: tensor storages and
`torch._utils._rebuild_tensor_v2` were replaced with
placeholders, while real containers (dict, OrderedDict)
and plain values were recovered exactly. The only globals
the pickle stream requested were
`collections.OrderedDict`, `torch.FloatStorage`,
`torch.LongStorage` and `torch._utils._rebuild_tensor_v2`
— nothing else. The recovered metrics mapping contains
184 keys, every value plain JSON data (dict / list / str /
int / float / bool / None — verified recursively), so the
canonical-JSON hash below is exactly the computation
their code performs on the loaded payload; float values
round-trip bit-exact through pickle, so the JSON bytes
are identical to theirs.

Payload top-level keys: model_state_dict, config,
config_sha256, model_state_sha256, epoch, metrics,
training_state, optimizer_state_dict,
scheduler_state_dict. Payload epoch: 5 (int).

## 4. The numbers

Stored in the checkpoint:

- config_sha256:
  e06fb3943e32bdab7c8b53f597ec216d5636591a73a7206045a465ffa49d1ea0
- model_state_sha256:
  30ad1af5ab1ddfa14699f95751358608f929fb8c006f8f7e1347008179c90d9e
- metrics_sha256: **ABSENT.** The field is not in the
  payload. Confirmed two ways: the unpickled payload has
  no such key, and a byte scan of data.pkl finds zero
  occurrences of the string "metrics_sha256" (config_sha256
  and model_state_sha256 each occur once, as controls).

Computed by their method (section 1):

- config_sha256:
  e06fb3943e32bdab7c8b53f597ec216d5636591a73a7206045a465ffa49d1ea0
  — MATCHES the stored value.
- metrics_sha256 over the payload's 184-key metrics
  mapping (8,783 bytes of canonical JSON):
  ac270ade61c3d280900bad866652ad83e6186d64338684764af1586942ad6d4f
  — there is no stored value to match it against.

model_state_sha256 was not recomputed: it requires
materialising the tensors (torch), which this sandbox
pass deliberately avoided. It is also moot for the
failure: their inspector checks config, then metrics,
then model_state, so the run stops at metrics before the
state digest is ever compared — consistent with the
Nov 17 session record (config passed, metrics failed,
state never reached).

For the record, the metrics mapping is the checkpoint's
nuPlan-stage training record; e.g. its headline entry
ade_6p4s_m = 1.2667837238223, alongside the BEV metric
family (184 keys in total).

## 5. What this establishes

The published nuplan-epoch-5 checkpoint was saved in an
older format that carries config and model-state digests
but no metrics digest at all. The failure is structural,
not a wrong value: in `inspect_reactive_checkpoint_identity`
the stored metrics digest reads as None, None != computed,
and the check raises.

Their codebase knows this file is special. The training
loader, `load_stage_a_parent` (reactive_stage_runner.py,
lines ~505–532), has an explicit legacy path: if
`metrics_sha256` is missing AND the whole-file SHA-256
equals a required pinned value AND the epoch matches AND
the parent profile is "nuplan_trajectory_route_v1", it
accepts the checkpoint under identity mode
"pinned_checkpoint_sha256_v1". Every one of those
conditions is this file (byte-exact hash, epoch 5, the
nuplan trajectory/route parent — the same pinned hash
and profile the KITScenes fine-tune workflow passes at
distributed_training.py lines 4450–4452). The evaluation
inspector has no equivalent legacy path.

So, stated precisely for the exhibit: TIER IV's own
training pipeline special-cases this exact artifact;
their published evaluation path rejects it. Our standing
stance is unchanged — the check is not bypassed to force
a number, and this finding stands in place of the
nuplan comparison row.

## 6. Reproduction note

The downloaded checkpoint was held only in /tmp during
extraction and deleted afterwards; it re-downloads in
under a minute and its identity is pinned by the
whole-file hash in section 2. The extraction script
(stub unpickler + their canonical-JSON hash) can be
re-run against any fresh download and must reproduce
section 4 digit for digit.

## His statement, Nov 18, 11:08 (verbatim)

"With the nuplan checkpoint's metrics hashz we found
a coding error or flaw !!! What checkers do"

Graded: true in substance, aim tightened (below).
The flaw is not in the model's weights, not a wrong
hash value, and not corruption — the file is
byte-exact three ways. It is a format flaw in the
published release: a two-digest save their evaluator
cannot accept, while their training loader carries
a legacy path for this exact file. Their error
message is also imprecise — "does not match" for a
field that is absent.

Tightened candidate sentence (shown to him Nov 18;
his approval of the wording still owed): "Their
published nuplan checkpoint was saved in an older
format missing its metrics digest, so their own
evaluator rejects a file their own trainer accepts —
a flaw in the release, proven from their code, not
a corrupt download."

His own refinement, Nov 18, 11:13, verbatim: "I
said code before because you said the path so it
sounds like a code thing but more" — graded correct:
the code is where the flaw was PROVEN, not where it
lives. It lives in the gap between their parts —
older save format, a trainer taught to accept it, an
evaluator that wasn't, and a release shipped without
the two being run against each other. A systems /
release flaw, wider than a code bug.

## 7. How this happened, and how it was found

How it happened (their side): the checkpoint was
saved by an older version of their save path, which
wrote two identity digests (config and model state).
The format later gained a third digest (metrics).
Their training loader was taught to recognise the
older file — it carries a legacy path keyed to this
checkpoint's pinned file hash. Their evaluation
inspector was never given the same path. The release
then shipped without the evaluator being run against
this file: had it been, the identity check would
have raised on the spot. Each part is defensible on
its own; the flaw lives in the gap between them.

How it was found (our side): this exhibit checks in
layers, in order — verify the artifact, reproduce
the number, grade the outputs — and a fired gate is
recorded as a finding, never bypassed. The nuplan
checkpoint met the verify rung before any grading:
its file hash matched the release sums, and then
their own identity inspector raised. Because the
method forbids routing around a gate, the error was
investigated instead of suppressed — the digests
were extracted and recomputed by their own method,
which showed the metrics digest is not wrong but
absent. The flaw was not hunted down; it was
standing on the first rung. Its survival in a
published release is itself evidence that the layers
are usually skipped.

His twofold summary, Nov 18, 11:17, verbatim: "Ok
so two fold, the path found the coding error" —
filed as his consolidation: the flaw is twofold in
nature (a systems flaw in the gap between their
parts) and in proof (their evaluator's path raised
it; their trainer's legacy path explained it).

**The method, stated plainly — the rungs.** The
checking system runs in fixed rungs, in order:
(1) VERIFY — is the artifact what it claims to be:
hashes, identity digests, does it load, do its own
tests pass. (2) REPRODUCE — run their test, their
way, and see whether their number comes back.
(3) GRADE — score the outputs against the truth
with an independent ruler that shares no code with
the thing being graded. Three rules bind the rungs:
no rung is skipped; a fired gate is recorded as a
finding, never bypassed; and every claim carries
its rung — verified is not reproduced, and
reproduced is not graded.

The nuplan case is the rungs' demonstration, and it
is twofold. In nature: the flaw lived in the gap
between the vendor's parts — save format, training
loader, evaluation inspector, release process —
while each part looked sound alone. In proof: it
was established through the vendor's own paths —
the evaluator's path raised it, the trainer's
legacy path explained it. A layered method finds
this class of flaw precisely because the verify
rung runs the vendor's own gates against the
vendor's own artifacts before anything is graded.
(His summary, Nov 18: "two fold, the path found the
coding error.")

Their code testified against their release, from
both directions. (Line added at his word, Nov 18 —
"Gold.")

Was it lazy coding? No — and the distinction is
part of the record. The save format evolved from
two digests to three, which is normal. The training
side handled the legacy file carefully: a pinned-
hash legacy path is deliberate work, and it proves
the knowledge existed in the building. What failed
is the seam: that knowledge never crossed to the
evaluation inspector, and no check ran the evaluator
against this file before the release shipped. Each
part is defensible alone; the integration between
them was never tested on this artifact. The one
carelessness-adjacent item is the error message
itself — "does not match" for a field that is
absent — a small diagnostic imprecision, noted for
completeness. The accurate charge is not lazy
coding; it is an unrun seam.

The method's name, coined by him Nov 18, 11:44: VRG
— Verify, Reproduce, Grade. "The VRG method: my
coined term — VRG-verify, reproduce, and grade
method of checking." The name is new; the method
has been running since the CommonRoad and
Fields2Cover pieces. VRG is how it is cited from
here on.

His completion of the formulation (Nov 18, 11:47):
"We create a VRG system (along with the three rules
that bind them) that is repeatable." Repeatability
is the system's stated property — the rules are what
make the same path run the same way every time, and
today's digit-for-digit reproduction (ADE@3s
0.4135657543485815, twice, a day apart) is its
demonstration.

What solving this error yields (counted Nov 18):
(1) the missing number — the zero-shot comparison
row, blank since the grading session, gets measured;
(2) a new layer of verification — the repair itself
must be proven, by their own gate, weights
untouched; (3) a tested patch — evidence of
improving their tooling, not just using it; (4) an
upstream offer — a real defect, found and fixed,
that can carry his name at packaging; (5) the
method's closing proof — the rungs found it, the
fix completes the story. His count on the day: "a
double whammy minimum." The standing lesson: a
bypassed error pays nothing.

THE UNRUN SEAM — EXPLORING THE PROCESS (added at
his word, Nov 18, 12:05)

An unrun seam is what you get when two components
are each correct against their own tests and are
never exercised against each other on the actual
shipped artifact. Unit tests cannot see it: each
side passes alone. Only an integration pass over
the real artifact exposes it.

How it survived their process, on the evidence:
the file was known to be old-format — the training
loader's legacy path proves someone handled it.
The evaluator was evidently tested against
current-format checkpoints. What the release
process apparently never did is the cross product:
every shipped artifact run through every path that
consumes it — train, evaluate, serve — before the
release ships. The seam sat exactly in that
missing cross product.

The process that catches it is short enough to
write on one line of a release checklist: no
artifact ships until every consumer path has
loaded it, and legacy formats stay in the
regression corpus permanently, because old files
do not disappear when formats move on. A second
line belongs beside it: error messages must
distinguish "absent" from "mismatch," so a failure
names itself instead of sending the reader hunting
for a wrong value that does not exist.

The mirror, stated plainly because the record
should hold us to the same standard: VRG is that
process in miniature — the verify rung runs the
artifact through its gates before anything else is
built on it. And our own small seam surfaced the
same morning this was written: the re-run notebook
computed the ground-truth feasibility verdicts but
never persisted them per-path. It was caught the
same way theirs should have been — the outputs
came home and were checked against the claim — and
recovered from the returned capture. Seams are not
a vendor problem. They are the default state of
any process that does not run the cross product.

THE HONEST SEAM APPLICATION (his phrase, Nov 18,
12:06): the same discipline applied inward. The
fix's own seams are named in its records with their
grades — the patch tested at the desk with the
module's full-stack run still owed, the repair
script at grade (b) with its torch round-trip
untested — and the proof session exists to run the
cross product on our work too: patch x real stack,
repair x unmodified inspector, both routes x the
same data. A seam you have named and scheduled is
a rung. A seam you dress as verified is how
releases ship broken.

A NOTE ON COST (added at his word, Nov 18, 12:08):
everything in this record — the verification, the
reproduction, the extraction, the root cause, the
fix and its desk tests — cost nothing but time.
Free-tier Colab and a desk. The one paid step in
the wider programme, the full official evaluation
on AWS, is sequenced last and has not been spent.
The yield was bought with method, not money.

THE COMPLETE ARC (line added at his word, Nov 18,
12:09): bounded problem, understood, verified,
reproduced, graded, fixed, explained. Most
portfolios stop at using a thing. This one ends
with improving it.
