# AutoE2E — the full harvest plan (his ruling, Nov 18, 2026)

His words, in substance: take everything we can harvest from
the AutoE2E repo with what we have available now (Colab).
Later — after all the other exhibits and the Yard A
roundtrip (the chained loop) are done — do the AWS version:
the official Flyte/S3 evaluation, run their way, in full.
The point of the order: the record shows everything was
done with what was available at the time, first — then the
full official protocol as the capstone. Initiative,
assertive, aggressive — his framing, kept.

This supersedes the Nov 17 ruling ("leave the S3 stuff")
in one respect only: the AWS route is no longer closed,
it is sequenced LAST. Nothing about today changes.

## In hand (Nov 17, verified from his session photos)

- Artifact verification: report.json matches the model
  card's published validation table at every horizon
  (ADE 3s 0.744916487594762; 11,035 samples; coverage
  0.78125). Vendor documents consistent — not a
  reproduction, never claimed as one.
- Smoke: install, SHA-256 verify, model load
  (79,906,522 parameters), their test suite run
  (1770 passed, 19 skipped, 0 failed — default-branch
  code; see the pinned item below).
- Adapter: their evaluator run locally on 10 samples,
  ADE@3s 0.4128 — confirmed digit-for-digit under pinned
  code by the grading capture's per-scene row.
- Grading: 110 samples / 2 scenes under the PINNED
  revision, ADE@3s 0.4136, coverage 0.78125, capture
  mirror faithful to 1.77e-09 m. Predictions feasible
  110/110; ground-truth control fired 0/110 (the ruler
  meeting recorded data — issue #210 reference filed).
- The finding: the published nuplan-epoch-5 checkpoint
  fails the vendor's own payload-identity check
  (metrics_sha256 mismatch; file byte-exact). The
  kitscenes sibling passes all three checks. We do not
  bypass their check to force a number.

## In flight (today, Nov 18)

- The grading re-run (autoe2e-grading-rerun.ipynb):
  same run plus the packing cell — grading_outputs.zip
  downloaded before the tab closes. This restores the
  session files lost Nov 17 and yields the one detail
  the photos could not give: which feasibility limits
  the ground-truth paths broke, per path.

## More we can take on Colab (the harvest list)

1. Pinned-revision test suite. The 1770 count is a
   default-branch fact; the bolt-on re-runs their suite
   under the pinned revision (~6 min) so the number on
   record is the pinned code's own. Small, cheap, closes
   a declared gap.
2. Scale the grading up. More kitscenes scenes beyond
   the 110 samples / 2 scenes. Observed cost: the
   110-sample eval + capture took ~50 min of wall time,
   so each further ~100 samples is roughly another
   ~50 min of machine time. A 300–500 sample run fits a
   long Colab session; the exact ceiling is set by how
   many partitions the dataset offers and the 12-hour
   free-session limit. Every added scene makes the
   reproduction sturdier and the gallery bigger.
3. Counterfactuals ON. CHECKED Nov 18 in their code at
   the pinned revision (harvest-code-checks-nov18.md):
   both counterfactuals and the route gradient are
   keyword switches on the local evaluate function
   itself — no Flyte needed. And a correction the check
   surfaced: their own published KITScenes val policy
   runs counterfactuals ON but the route gradient OFF —
   so our route-gradient OFF already matches their
   protocol, and counterfactuals OFF was the only true
   deviation of the pair. One counterfactuals-on run
   closes it.
4. Stateful rollout. CHECKED Nov 18: supported locally
   (a cache parameter on the same function; their
   official val workflow runs stateful). It is the
   heavy lift of the list: our loader would need the
   FPN-decode flag plus stream-ID/timestamp batch
   fields, and stateful is mutually exclusive with the
   route gradient. Doable on Colab; scheduled as its
   own run, not a bolt-on.
5. Batch 5. CHECKED Nov 18: batch size is one argument
   on the dataset loader; their 5 is a named constant.
   In their protocol batch 5 travels with the stateful
   mode (the Flyte wrapper caps non-stateful at 4), so
   this item closes together with item 4.
6. The nuplan finding, fully documented. Extract the
   checkpoint's stored metrics hash vs the computed
   payload hash and file both — the finding stated as
   numbers, not adjectives. Desk work, no GPU needed.

## What Colab cannot close

- BF16 precision. Their protocol runs BF16; the free T4
  (compute capability 7.5) cannot, so we run FP32 —
  declared. This closes only on a newer GPU: a paid
  Colab tier, or the AWS instance choice later.
- The full 11,035-sample official evaluation. That is
  the Flyte/S3 pipeline — the AWS phase, by his order,
  after the other exhibits and the roundtrip.

## The AWS phase (later, his sequence)

- The official evaluation, their way, in full: both
  published checkpoints, the full validation set, their
  protocol untouched. That is the run that can honestly
  be set beside their 0.745 / 0.915 headline numbers.
- Cost on record (Nov 17 estimate): ~$10–15 of machine
  cost on HIS OWN AWS account; the real price is setup
  time (estimated 2–4 days of human work then; the
  Colab harvest since has already mapped most of their
  pipeline, which should cut that).
- No spend is authorised by this plan. The phase opens
  on his word when its turn comes.

## Still owed regardless (from the day summary)

His explain-back of the grading session; the five
driver-verdict rows by his hand (filled from the
re-run's regenerated table); joint review of the piece
before anything is added to the repo.


RULING, Nov 18, 10:27 (his): item 2 is scaled UP — all
scenes, worked in batches of 100 samples. Items 1, 3,
4 and 5 approved as proposed ("all others seem
good"). The arithmetic, shown to him once: 11,035
samples is ~110 batches; at the observed rate (110
samples = ~50 min eval + ~50 min capture, plus fresh
setup each session) one batch is roughly 1.5 hours of
session, so the full set is roughly 170 hours of
free-tier machine time. Batches therefore run as
background machine time whenever a session is open;
each batch is a permanent, citable chunk; the AWS run
remains last and is what completes the set.

His gist of the whole exhibit, Nov 18, 10:27,
verbatim: "we are checking their rpeo and verifying
and reproducing to to do as complete a check, verify,
reproduce as we can with what tools available to us"
— graded VALID, filed as his explain-back of the
exhibit's method. (Same idea as his Nov 17 coinage,
"Verify within a limited scope!" — with the scope
grown to everything the tools allow.)

THE CALL, Nov 18, 10:40 — made by Beulah at his
explicit delegation ("you make the best call... Make
the call for us! Lead the way muse b up the AWS
neocloud"), the harvest sequence not yet baked:

COLAB PROVES AT 110. AWS SCALES AND CAPS.
1. Today's re-run completes: zip, per-path GT
   breakdown, driver rows. (In flight.)
2. Nuplan hash extraction — desk work, no GPU.
3. Next Colab session: pinned test suite (rides the
   setup, ~6 min) + the counterfactuals-ON run at
   110 — closes the only true deviation.
4. Stateful + batch 5 at 110 — its own build and
   session; the heavy lift, proven free.
5. The 100-sample batches are DEMOTED to background
   filler: gallery and driver-verdict material when
   a session is open. They are not the road to
   11,035; the 10:27 all-scenes batch climb is
   superseded by this call.
6. AWS capstone: the full official evaluation —
   11,035 samples, both checkpoints, BF16, stateful,
   batch 5, counterfactuals on, their Flyte/S3 way.
   It stays the AutoE2E finale in the programme
   order he set at 09:40 (after the other exhibits
   and the Yard A roundtrip). Desk preparation
   starts now (their pipeline mapped from the pinned
   source + a costed plan) so the run is an execution
   when its turn comes, not a research project.
   NO SPEND until the costed plan is in front of him
   and he says go — that guardrail is part of the
   call, not a hedge on it.

His explain-back for item 3 (counterfactuals), Nov 18,
in two messages, verbatim: "3 counterfactuals is
like me ab experienced driver, for instance" /
"Like a behaviour or/and a decision tree" — graded
VALID with one sharpening: his yard trees are written
down branch by branch; the model's branches are
hidden inside the network, and counterfactual grading
is how you map them from the outside.

ITEM 6 CLOSED, Nov 18, 10:44 — the hash extraction
succeeded and sharpened the finding. The nuplan
checkpoint's stored metrics_sha256 is not wrong, it
is ABSENT: the payload is an older two-digest save
(config + model state; config hash stored matches
computed, exactly as Nov 17 read it). Computed
metrics hash by their method: ac270ade61c3d280900ba
d866652ad83e6186d64338684764af1586942ad6d4f — with
nothing stored to match it. Their TRAINING loader
special-cases this exact file (legacy pinned-hash
path); their EVALUATION inspector has no legacy
path. Structural defect in the published artifact,
not corruption — and it will reproduce identically
under the AWS official run. Full record:
nuplan-hash-extraction-nov18.md.

AWS RUN PLAN DRAFTED, Nov 18, 10:45 —
aws-run-plan-nov18.md. Headlines: official
eval runs on g6.2xlarge (L4, CC 8.9 — clears BF16);
config confirmed from their code (batch 5, stateful,
BF16, counterfactuals ON, route gradient OFF); cost
model from our measured T4 rate: ~$54 compute for
both checkpoints, ~$65–100 all-in — SUPERSEDES the
Nov 17 $10–15 guess, which was low; derivation in
the plan. One UNVERIFIED flag: their pool's
"reserved" capacity type may require a capacity
purchase — to resolve at setup, before any spend.

His method conclusion, Nov 18, 11:12, verbatim: "So
because it how we check or the layered method of
checkingz we would have found it no matter what!" —
graded VALID with one sharpening: the layers
guarantee both the encounter (the verify rung runs
on every artifact, before grading) and the
documentation (a fired gate is a finding, never
bypassed). The flaw's survival in a published
release is itself the evidence that the layers are
usually skipped.

THE FIX, approved by him Nov 18, 11:22 — his words:
"This is what IMO a worthy junior would do, once the
main part of the ticket was done to correct the
error because it's what MPE does overall trouble
shoot and fix or solve to move the autonomous
vehicle(a) forward. So this show forward thinking."
Both halves (artifact repair + inspector legacy-path
patch), sequenced after the main ticket (the grading
run). Desk build launched the same hour: Fix B patch
built and tested here against both real payloads
plus tamper cases; Fix A repair script drafted
against the healthy checkpoint's layout, torch
round-trip owed in Colab, grade (b) until then.

FIX ORDER, his tap Nov 18, 11:30: ARTIFACT REPAIR
FIRST, inspector patch second. Run order for the
next Colab session updates accordingly: (1) repair
the nuplan copy, run their UNMODIFIED inspector,
measure the zero-shot number; (2) Fix B's patch
exercised after. Desk prep for both continues in
parallel; the pinned test suite still rides any
session's setup; counterfactuals and stateful keep
their places after the fix line.

ORDER SUPERSEDED, Nov 18, 11:31: he overrode his
own tap — "Ignore so all but you pick the order" —
and delegated the call. BEULAH'S CALL: FIX B FIRST,
then Fix A. Reasoning: B is provable completely at
the desk for free (patch + four tests, tamper cases
included) and mirrors their own training-side
precedent; A then runs the repaired artifact through
the UNMODIFIED gate for the number, with B's route
as an independent cross-check of that number. If A
went first and its torch round-trip seam failed, a
GPU session would be spent learning what B's desk
tests teach for free.

FIX DESK BUILD COMPLETE, Nov 18, 11:35. Fix B:
patch applies cleanly to the pinned tree (git apply
--check; byte-identical reproduction), and the test
record (fix-b-test-results-nov18.md) shows all tests
as designed — baseline reproduces the Nov 17 failure;
kitscenes normal pass; nuplan legacy accept WITH
warning and the state digest still verified; byte-
tampered copy refused and failed; wrong inserted
digest failed, legacy path not consulted. Harness
honesty: inspector exec'd verbatim with stub
unpickling; the state-digest replica was validated
digit-for-digit against both real checkpoints before
use. Owed: the patched module under real torch
(Colab integration). Fix A: repair script written
and compiling, placement proven from the healthy
payload (metrics_sha256 is top-level, fourth key),
digest recomputed exactly; grade (b) — the torch
round-trip is the next session's work, and the
script self-grades that seam when it runs.

"DO ALL THOUGH" — his word Nov 18, 12:02, on the
fix: both halves, in full, nothing dropped. Desk
work already complies (B tested, A scripted). The
Colab proofs of BOTH halves stay in the plan: B's
patched module under real torch, A's round-trip and
the repaired-artifact zero-shot eval, B's route as
cross-check. Order stands per his delegation and
the call: B first, then A.

FIX-PROOF NOTEBOOK BUILT, Nov 18, 12:10:
autoe2e-fix-proof.ipynb, 43 cells, grade (b).
Setup cells 1-18 byte-identical to the re-run
notebook that ran end-to-end this morning; embedded
patch and repair script byte-identical to the desk
deliverables; eval configuration identical to S7's
nuplan pass. Order inside: B1 patch + real-torch
inspector, B2 live tamper (asserts refusal), A1
repair, A2 pristine inspector on the repaired file
(original file as control — must still raise), A3
the two evals with the delta asserted < 1e-6, zip
with MISSING pattern. Delivered to him 12:1x with
the Colab route; the run happens at his sitting.

CAPSTONE PLATFORM — VERIFIED AND SWAPPED (Nov 18,
12:36, his conditional approval: "either method can
get us the scaled autoe2e build here not with AWS —
IF yes I am ok with that but verify for us").
Verification verdict: YES for the scaled number,
with one named boundary. (1) Their official
workflow's own test pins the protocol in evaluator
terms (batch 5, stateful cache, 117 partitions);
the Flyte task only calls evaluate_reactive_multitask,
and the Nov 18 code-checks proved every protocol
feature is a local parameter — the number's
provenance is evaluator + protocol + data, not the
orchestrator. (2) Paid units (PAYG included) unlock
L4 (CC 8.9) and A100 (CC 8.0) — the BF16 wall falls.
(3) Their design is already per-scene shards; our
machinery already works per-partition; sessions
persist results between runs. (4) Cost derived from
measured pace: 29 s/sample T4/FP32 -> ~89 h full
set; at the AWS plan's own 3x L4+BF16 net speedup
(range 2-5x) ~30 h per checkpoint; L4 at ~1.5-1.7
units/h (user-measured, unpublished, reportedly
rising) -> ~45-51 units per checkpoint, ~90-100
both. One 100-unit pack likely covers the
fine-tuned checkpoint; both may need a second.
Total ~CA$14-28 vs AWS ~$65-100 plus its 12-step
setup and unverified capacity question. (5) Bonus:
as published, AWS cannot produce the nuplan
full-scale number at all (its own gate stops it);
on Colab, our fix makes that run possible.
BOUNDARY (the NO): the Flyte/S3/CodeBuild pipeline
itself and the MLflow publish/registration step do
not run on Colab. The exhibit's claim is the number
under their exact protocol, and that survives the
swap. Also flagged: paid GPUs are priority, not a
reservation; the stateful loader build is required
work on this route. The AWS plan stays on file as
the protocol map the Colab campaign follows.
Capstone stays LAST in programme order.

RULING (Nov 18, 12:47, his tap): COLAB FOR ALL —
AWS DROPPED. The capstone full-scale evaluation
runs on paid Colab; the AWS phase is removed from
the programme, not deferred. Rationale he accepted:
the protocol is the standard and Colab meets it in
full; the Flyte/S3 platform is their internal
plumbing and would produce a digit-identical number;
their published pipeline cannot complete the
evaluation as shipped (nuplan gate), while this
route can. The AWS plan document stays on file as
the protocol map. Programme spend is now only the
Colab unit packs (~CA$14-28 total). Capstone still
runs LAST, after the other exhibits and the
roundtrip.

HIS COMMENT on the ruling (Nov 18, 12:48, marked
"Golden" by him): "We can stand up Flyte in Colab."
Filed as his point, with its accurate scope: the
Flyte workflow layer is Python — flytekit runs
workflows in local execution mode, in-process, so
even the workflow layer is not AWS-exclusive if it
ever needed demonstrating. A full Flyte backend
(admin, propeller, Kubernetes) is not the claim and
never was. The point stands as he made it: the
platform was a choice, not a wall — we are not
skipping it because we can't reach it; we are
skipping it because it proves nothing about the
number.
