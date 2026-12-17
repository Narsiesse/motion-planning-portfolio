# Qwen-Drive-1.0 — First Independent Check (Staged Showpiece Scaffold)

---

The scores reported in this piece are the third party's own published numbers, carried here as reported — I have not independently verified them, and nothing in this repo depends on them being right. They stand as reported until we check them ourselves. That check is future work here, and it will be labelled when it lands.

---

## What this piece is — and is not

**What it is:** a scaffold only — a claim ledger plus a checking plan for Qwen-Drive-1.0, reported as a driving foundation model from Alibaba Qwen + Huazhong University of Science and Technology (HUST).

**What it is not:** a reproduction, an evaluation, a result, or a portfolio claim. No model was run for this staging build. No eval code here pretends to run the model.

**Why scaffold-only, by design:** the source material is secondary-source and unchecked. Building a full eval on top of unchecked numbers would dress up someone else's claims as our work. The honest deliverable at this stage is the ledger, the flags, and an ordered plan to check them.

## Why this project exists

A secondary review (aiinsiders.net, fetched 2026-11-16) states flatly:

> "None of this has been checked by anyone outside Qwen."

That sentence is the reason to exist. The benchmarks, the judge substitution (see the LingoQA wrinkle below), and the comparison protocol were, as that review puts it, set by the lab and run on its own harness without independent verification.

A junior motion-planning portfolio does not need another summary of those claims. It could, eventually, carry something rarer: a bounded, honest, independent check — what reproduced, what did not, on what subset, at what cost — with the checker discipline used across the rest of this portfolio.

## The model, as reported

- Release, as reported: arXiv:2609.00111 (31 Aug 2026); weights + code reported as Apache-2.0 on Hugging Face / GitHub — licence still to verify by us (see repo notes below).
- Architecture, as reported: a 4B vision-language model (VLM) as the shared backbone, plus a BEV perception head reported at 0.5 GB — and two planner checkpoints (SFT and RL) each reported at 2.1 GB.
- Compute, as reported: a GPU with at least 24 GB is recommended. On that as-reported figure, inference looks feasible on one rented GPU; training is out of scope for this piece either way.

## Claim ledger

Every row: **verified_by_us = no**. Source type is what we actually relied on at staging — secondary summaries — not the primary source.

| # | Claim | Value | Split / protocol | Source type at staging | Verified by us |
|---|---|---|---|---|---|
| 1 | NAVSIM v1.1 navtest PDMS, SFT checkpoint | 88.2 | NAVSIM v1.1, navtest, PDMS | Secondary summary of the model card / repo | No |
| 2 | NAVSIM v1.1 navtest PDMS, RL checkpoint | 90.7 | NAVSIM v1.1, navtest, PDMS | Secondary summary of the model card / repo | No |
| 3 | NAVSIM v1.1 navtest PDMS, SFT, best-of-6 (oracle selection) | 89.3 | NAVSIM v1.1, navtest, PDMS, best-of-6 | Secondary summary of the model card / repo | No |
| 4 | NAVSIM v1.1 navtest PDMS, RL, best-of-6 (oracle selection) | 91.4 | NAVSIM v1.1, navtest, PDMS, best-of-6 | Secondary summary of the model card / repo | No |
| 5 | WOD-E2E RFS, validation split | 8.45 | Waymo Open Dataset E2E, validation, RFS | Secondary summary | No |
| 6 | WOD-E2E RFS, test split | 7.91 | Waymo Open Dataset E2E, test, RFS | Secondary summary of the model card / repo | No |
| 7 | AlpaSim at-fault score — **weakest-sourced figure in this ledger, flag it hardest** | 0.37 — **weakest source, do not quote** | AlpaSim closed-loop, at-fault score | Secondary summaries only; no primary table sighted by us at staging | No |
| 8 | LingoQA LingoScore under the standard LingoJudge protocol — **this is a VQA score, NOT a planning score (see warning below)** | 79.4 — **LingoQA figure only, NOT planning** | LingoQA, official LingoJudge protocol | Secondary summary + repo disclosure as reported | No |

Machine-readable copy: `claim_ledger.csv` in this same staged directory. It says the same thing, with `verified_by_us = no` on every row.

### The 79.4 warning — do not confuse the scores

> **79.4 is the LingoQA figure, NOT a planning score.**
>
> The value 79.4 belongs to LingoQA (driving question-answering, scored as a LingoScore). It is not NAVSIM PDMS, not WOD-E2E RFS, and not any trajectory / planning metric. Any file, slide, or summary that places it in a planning table is wrong.

## Protocol wrinkle: LingoQA judging

Documented carefully, because protocol changes change what a score means:

- As reported, LingoQA for this model was scored with Qwen's own Qwen-Plus judge instead of the standard LingoJudge.
- As reported, the repo discloses a standard-protocol score instead: 79.4 — **and again: that disclosed standard-protocol figure is the LingoQA figure, NOT a planning score.**
- The headline LingoQA figure led with in the as-reported tables was produced under the non-standard (own-judge) protocol, so it is not directly comparable with LingoQA scores produced under LingoJudge.
- Checking-plan consequence: if LingoQA is ever checked in this project, it must be re-scored under the standard LingoJudge protocol, and both protocol labels must stay attached to any number we report.

No other benchmark in the ledger is known at staging to carry this specific judge substitution — but "not known" is not "checked". Protocol for every benchmark gets confirmed at the primary source in Step 1–2 of the checking plan, before any reproduction attempt.

## Repo URLs — TO-VERIFY

**Formal verification status for both URLs below: TO-VERIFY.** A text fetch is a sighting, not the verification step in the checking plan (which is: open the repo, read the licence file, list the checkpoints and sizes, and record them together on review).

- Canonical repo, as reported: `github.com/QwenLM/Qwen-Drive-1.0` — **TO-VERIFY**.
  - What a builder text-fetch actually found on 2026-11-16: a search result and then a page fetch for that address returned a public repo page with that name, an Apache-2.0 licence label, a README whose planning table matches the as-reported NAVSIM / WOD-E2E figures in the ledger above, a model layout listing the VLM directory plus planner and perception subfolders at the as-reported sizes, and a "GPU with 24 GB+ recommended" install note.
  - What that does **not** establish: that we have cloned it, read the licence file itself, verified checkpoint files / hashes / sizes on Hugging Face, or reproduced anything. All of that remains Steps 1–2, done together on review — so the ledger status stays **verified_by_us = no**.
- Mirror, as reported: `github.com/drivetstudydyssey-tech/qwen-drive-1.0` — **TO-VERIFY, sighting only**.
  - What a builder search actually found on 2026-11-16: only a search-index entry under a near-identical name (`drivetstudydyssey-tech/Qwen-Drive-1.0`), with a different commit and a later creation date than the canonical address above. The mirror page itself was not opened / fetched in this staging build.
  - Treat the mirror as **not a source**. Do not download weights or code from a mirror when a canonical repo is the thing to verify.

No URL in this file was fabricated: both addresses above are the ones supplied in the research brief, and the notes above record only what the fetch / search actually returned.

## Relationship to the NAVSIM piece — the dependency, plainly

**This scaffold does not contain an eval. A real reproduction here rides on the NAVSIM stack.**

- The staged NAVSIM / NavHard piece (`../navsim-navhard/`) is the stack a check would run through: the NAVSIM devkit, its scoring (PDMS and its subscores), and its scene handling.
- The eval itself, if it proceeds after review, runs through that NAVSIM devkit on a rented GPU meeting the as-reported at-least-24 GB recommendation (the GPU figure, that is).
- Scope it small first: navtest subsets / navmini first. Running a 4B VLM over the full navtest set (about 12k scenes, as reported in the research brief) is a days-scale inference budget, not an afternoon; any plan that pretends otherwise is dishonest about cost.
- Until the NAVSIM piece is itself reviewed and working, every eval step in this piece stays a marked placeholder. See `qwen-drive-check.ipynb`.

## Checking plan (ordered)

Do these in order. Do not skip to Step 3 because it is the interesting one.

1. **Verify repo + licence.** Open the canonical repo (TO-VERIFY address above), read the actual licence file (not a badge or a summary), confirm it is Apache-2.0 as reported, record the commit, and confirm the arXiv identifier matches the technical report. Record what the Hugging Face model card itself says, separately from any secondary summary.
2. **Verify checkpoint list + sizes.** List every checkpoint / head in the primary model card / repo — VLM, BEV perception head, SFT planner, RL planner — with the file sizes as listed at the primary source. Compare against the as-reported sizes in this ledger. Note any mismatch in the ledger; do not silently fix the ledger to match.
3. **NAVSIM-stack reproduction, RL checkpoint first.** Through the NAVSIM devkit (see dependency above), on a rented GPU meeting the as-reported minimum, run the RL checkpoint on a bounded navtest subset / navmini first. The target being checked is the RL PDMS claim of 90.7 — on the full navtest split; a subset result is a subset result and must be labelled with its subset, never presented as the full-split number.
4. **Per-subscore / per-scenario breakdown.** Do not stop at a single PDMS number. Break the result down by PDMS subscores and by scenario type, and look for where it fails — collisions, drivable-area compliance, progress, time-to-collision, comfort — in the same checker style as the rest of the portfolio. A single reproduced headline with no failure breakdown is not a check.
5. **Feasibility pass over emitted trajectories.** Take the trajectories the model actually emits on the checked scenes and run a plain feasibility pass: are they drivable, continuous, and sane in heading / curvature / progress terms, or does a good score hide trajectories a real vehicle could not follow? Report what was inspected, scene by scene, not just an aggregate.
6. **Only then, the other claims.** WOD-E2E and AlpaSim claims — including the AlpaSim figure of 0.37, weakest-sourced — are checked only if Steps 1–5 complete and the cost / access for those harnesses is honestly in scope. LingoQA, if checked at all, is re-scored under the standard LingoJudge protocol (see wrinkle above).

At every step: update `claim_ledger.csv` — change `verified_by_us` only for the specific claim, step, and split actually checked, and add the date, harness version, subset, and result in the notes. A claim checked on a subset is not verified on the full split.

## Honest status

- **Status: scaffold-only, by design.** Files here: this README (claim ledger + checking plan), `claim_ledger.csv`, and `qwen-drive-check.ipynb` (a light notebook skeleton with environment checks, verification checklists, the ledger as a table, and marked placeholders for the NAVSIM-dependent eval steps).
- **Nothing run:** no model downloaded, no GPU rented, no benchmark executed, no number reproduced.
- **Nothing published:** this directory is staged only. Nothing here is in any repo, and this build did not touch any directory named `repo-staging`.
- **Explainer / review owed:** Narsiesse and Beulah review this together, with explain-back. No line in this piece is Narsiesse's until he has reviewed it and can explain it in his own words.
- **The flags are the deliverable.** If this piece never proceeds past the scaffold, it still does its job: it stops unchecked secondary-source numbers from entering the portfolio as if they were checked.

---

## VERIFICATION — Nov 16, 2026 (joint review; approved by Narsiesse)

The checking plan's Steps 1–2 were completed by desk verification
against primary sources (GitHub repo/API + Hugging Face API), and
the ledger above was updated the same evening on Narsiesse's word.
This section supersedes the TO-VERIFY statements earlier in this
README wherever they conflict.

- **Repo:** `github.com/QwenLM/Qwen-Drive-1.0` is real and public
  (created 2026-08-25; HEAD `28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0`
  at check time). Root file `LICENSE`; repo metadata and README
  state Apache-2.0. **Licence verified: Apache-2.0 (code).**
- **Weights:** HF `Qwen/Qwen-Drive-1.0-4B`, licence apache-2.0,
  not gated, downloadable. Files (HF API, sizes + SHA-256):
  VLM `model.safetensors` 9,078,630,512 B
  (b9de4bf4…01caccc); `planner-sft` 2,079,739,550 B
  (dcf5989e…d7b4); `planner-rl` 2,079,739,550 B (74478eb7…29);
  `perception` 500,368,384 B (e964ca94…5a3d2). "GPU with 24 GB+
  of memory is recommended" is verbatim in the repo README.
- **arXiv 2609.00111 confirmed** ("Submitted on 31 Aug 2026").
- **All 8 ledger claims confirmed** against the repo README
  planning table and the HF card — as Qwen's published claims.
  They remain vendor self-report: no independent reproduction
  exists. `verified_by_us = yes` in the ledger means "checked
  against the primary source," never "reproduced by us."
- **79.4 settled:** under the official LingoJudge protocol the
  SFT checkpoint's LingoScore is 79.4 — a driving-VQA score, NOT
  a planning score. The tables' headline 77.8 uses Qwen-Plus as
  judge. Verbatim disclosure is on both the repo README and the
  HF card.
- **AlpaSim 0.37:** the primary table now exists on Qwen's own
  HF card (RL column 0.37; SFT 0.27). The staging-era
  weakest-source flag is retired; the self-report caveat stands.
- **WOD-E2E nuance:** 8.45 is the RL checkpoint's validation
  figure; SFT validation is 7.95.
- Mirror repo confirmed to exist (created 2026-09-11, after the
  canonical repo); "sighting only, not a source" stands.

Still NOT done: no clone-and-run, no reproduction of any score.
That remains the NAVSIM piece's work, not this ledger's.

*Assistance note (standing method): the verification gathering was
done with AI assistance; the review, the approval to update, and
the spot-checks are Narsiesse's — the same method statement
carried across the portfolio.*
