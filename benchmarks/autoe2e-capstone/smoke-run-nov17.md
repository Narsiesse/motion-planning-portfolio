# AutoE2E — Smoke Session Run Record (Nov 17, 2026)


## The run

`autoe2e-smoke-session.ipynb` on Google Colab (T4 GPU), uploaded
fresh, **Run all, zero edits** — the Fields2Cover v8 discipline.
Session ~09:04–09:23 EST, Nov 17, 2026. Evidence: his five
photographs of the run (workspace uploads, Nov 17 09:23).

## The four gates — all passed

1. **Install.** The pinned stack installed into the Python 3.12
   venv; final line: `torch 2.7.1+cu126 | CUDA available: True`.
   The 3.13 trap the README warns about never fired — nothing was
   installed into the notebook kernel.
2. **Checkpoint identity.** `SHA-256 VERIFIED — checkpoint matches
   the release sums`. Expected and actual both
   `120a21639d9767d512eea645be0a83b01476c9e0366a8b9…` (full
   64-character strings compared by the cell's own assert).
   **Cross-link:** that hash is the same identifier the
   overlay-replay report carries as its `model_artifact_id` — the
   checkpoint verified on this machine and the model whose
   published metrics were desk-verified the same morning are the
   same artifact, tied by one hash.
3. **Load.** `MODEL LOADED: 79906522 parameters` — 79.9 M,
   matching the published model size. Loaded strict from the
   verified file, per the card's quick start, in 9 s.
4. **Their test suite.** The Makefile's CI selection
   (`pytest Model/tests Platform/tests -v -s`):
   **1770 passed, 19 skipped, 10 warnings in 366.73 s — zero
   failed.** The warnings include a RuntimeWarning at
   `reactive_e2e.py:658` (build_planner) during the
   flow-matching trajectory tests — warnings, not failures; the
   suite is green as shipped.

## The claim, stated exactly

**AutoE2E v1.0's pinned code and published checkpoint install,
verify, load, and run on a machine we control.** This is the
smoke claim from his Nov 17 ruling. It is **not** a reproduction
of the 0.744 m headline, and nothing from this session may be
quoted as one.

## What remains for the piece

- The banked local-adapter session: load per gate 3, run
  inference over the downloaded validation shards with our own
  loop, score with our own ADE/feasibility code — the route to
  locally generated outputs for the four build-ons. Built when
  he calls it.
- Joint review + his explain-back of the whole AutoE2E arc
  (review days).

## His explain-back — Nov 17, 10:09 (review day 1)

Asked: the smoke passed four gates — what did it prove, and what
did it not prove? His answer, verbatim:

> "It proved that our checker was successful but did not prove
> the actual data set numbers because we did not do the EC2
> level or method to do the run and have final results to prove
> like we did with fields2cover"

Verdict: **VALID**, with one sharpening recorded at grading
time: the smoke did not run the checker — nothing was graded in
it (no data, no predictions, no ADE). What succeeded was the
verification of the artifact: the right file (SHA-256), loading,
and their own test suite passing on a machine we control. The
checker starts when outputs meet ground truth — the adapter
session. The not-proved half of his answer is exact: no official
method run, no dataset numbers, and the Fields2Cover contrast
(a real end-to-end grade) is the right measuring stick.

His follow-up (Nov 17, 10:10), verbatim: "Verifying their
artifact to means checking but lingo matters." Accepted as the
refinement of the sharpening: verification IS checking — of the
artifact (is it the right file, does it load, do their tests
pass). Grading is checking of the outputs. Same family, two
different claims, and the precise word is the one the record
uses — his speak-the-part rule, applied by him.

## Second rep — the word ladder (Nov 17, 10:28, while the adapter re-ran)

Taught the ladder in plain words: verify (is it what it claims
to be, and does it run) / reproduce (their test, their way,
their number) / grade (score its outputs against the truth with
a stated ruler). Exercise sentence: "We ran AutoE2E and checked
the model against their benchmark." His answer, verbatim:

> "It promises a score and we did not check for a score but
> verified autoe2e is what is claimed to be instead then we on
> a small scale reproduced the model"

Verdict: **VALID**. The core distinction is exact — the sentence
promises a score; the smoke verified the artifact instead. One
sharpening on the tail: what the adapter reproduces on a small
scale is their *number* (under their evaluator), not the model
itself — and at the time he said it, that reproduce was still
running, not yet landed.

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
