# Alpamayo 2 Edge / AlpaSim — Staged Showpiece: Reading a Vendor Claim With a Contradiction Inside It


**Status by design: README + scaffold only. No eval build.** See "Honest status" at the end for why.

---

## ⚠️ CONFLICT BANNER — READ THIS FIRST

> **CONFLICT UNRESOLVED — do not quote either distance figure as "the" claim.**
>
> The same metric — kilometres driven per at-fault incident in closed-loop AlpaSim evaluation — is reported with two different values:
>
> - **15.15 ± 0.04 km per at-fault incident — CONFLICT UNRESOLVED (see banner above)** — as reported on the primary source, the Hugging Face model card for `nvidia/Alpamayo2-Edge`.
> - **9.87 km per at-fault incident — CONFLICT UNRESOLVED (see banner above)** — as reported by a secondary blog covering the same release.
>
> The Hugging Face card is the primary source, but primacy does not resolve the discrepancy. Possible explanations noted in research (Nov 16, 2026) include different checkpoints or different RL stages — none confirmed. **This conflict must be resolved before either number is quoted as "the" claim.** Every mention of either figure in this staging package sits next to this conflict note, on purpose.
>
> Verified live check (Nov 16, 2026): Beulah re-opened the Hugging Face model card directly. The card as fetched states the closed-loop result, the 875-scenario × 3-rollout setup, the open-loop result, the release date (11/10/2026), and the licences exactly as listed in the ledger below. The secondary figure does not appear on the card. That confirms where each figure comes from — it does **not** explain why they differ.

---

## What this showpiece is

A staged, documentation-only study of a days-old vendor claim: NVIDIA's Alpamayo 2 Edge, a 2B-parameter reasoning vision-language-action (VLA) model for driving, released on Hugging Face on 10 Nov 2026 — six days before the research behind this package (Nov 16, 2026).

The point is **not** the headline number. It is how to read a vendor benchmark claim:

1. Ledger every figure with its source and its status.
2. Name the comparison structure — who built the simulator, who chose the opponent, who else has published results.
3. Name what was **not** published — the per-scenario detail that would let an outsider check the claim.
4. Scope what a junior, single-person check *would* require, and state the execution risk honestly instead of building a fake reproduction.

That discipline — ledger, structure, unpublished soft spot, scoped check, honest risk — is the engineering sample here.

## Claim ledger

| # | Claim | Value | Source | Status | Notes |
|---|-------|-------|--------|--------|-------|
| 1 | Closed-loop distance per at-fault incident, AlpaSim, 875 NuRec scenarios × 3 rollouts | 15.15 ± 0.04 km — CONFLICT UNRESOLVED: secondary source reports a different value for the same metric (see Conflict Banner) | Hugging Face model card, `nvidia/Alpamayo2-Edge` (primary source; re-checked live Nov 16, 2026) | primary-card / conflicted | At-fault incident = off-road or at-fault collision, per the card. Mean ± std over the three rollout sets, per the card. Do not quote as "the" claim until the conflict is resolved. |
| 2 | Closed-loop distance per at-fault incident, same metric as #1 | 9.87 km — CONFLICT UNRESOLVED: primary card reports a different value for the same metric (see Conflict Banner) | Secondary blog (as reported in Nov 16, 2026 research; index-level) | secondary / conflicted | No uncertainty figure reported in the research notes. Possibly a different checkpoint / RL stage — unconfirmed. Do not quote as "the" claim until the conflict is resolved. |
| 3 | Open-loop trajectory error, minADE6 @ 5 s, 1,392 PhysicalAI-AV samples | 0.52 m | Hugging Face model card, `nvidia/Alpamayo2-Edge` (re-checked live Nov 16, 2026) | primary-card | No conflicting figure found in the research. Still a vendor-reported figure on vendor-chosen data — not independently reproduced here. |
| 4 | Baseline comparison model distance per at-fault incident | Qwen-Drive-1.0 at 0.25 km per at-fault incident | NVIDIA's comparison as reported in Nov 16, 2026 research | primary-card (vendor comparison) | The opponent NVIDIA chose. See "The comparison structure" — the ratio arithmetic uses the conflicted figures, so the ratio is a range, not a point. |
| 5 | Model size / release | 2B model; released on Hugging Face 10 Nov 2026 | Hugging Face model card (re-checked live Nov 16, 2026: card lists 2.45B backbone parameters + 0.2B action expert, release date 11/10/2026) | primary-card | "2B" is the product name / headline size; the card's parameter breakdown is the detailed figure. |
| 6 | Simulator | AlpaSim, `github.com/NVlabs/alpasim`, Apache-2.0 | Research, Nov 16, 2026 (index-level); AlpaSim is also linked from the model card | primary-card / TO-VERIFY detail | NVIDIA's own simulator. That fact is part of the finding, not a footnote. |

Machine-readable version: `claim_ledger.csv` in this directory. Notebook version: `alpamayo-claim-ledger.ipynb`.

## The comparison structure — the actual finding

State it plainly:

- The headline comparison is **NVIDIA's model, on NVIDIA's own simulator (AlpaSim), against an opponent NVIDIA chose (Qwen-Drive-1.0), with no third-party results published as of the research date (Nov 16, 2026).**
- The baseline figure is Qwen-Drive-1.0 at **0.25 km per at-fault incident**.
- Arithmetic on the claims (not a measurement): using the primary-card figure — 15.15 km, CONFLICT UNRESOLVED (secondary reports a different value; see Conflict Banner) — divided by 0.25 km gives **≈ 60.6×**. Using the secondary figure — 9.87 km, CONFLICT UNRESOLVED (primary card reports a different value; see Conflict Banner) — divided by 0.25 km gives **≈ 39.5×**. So the vendor-vs-vendor claim is a **~40–60× range**, and the width of that range *is* the unresolved conflict, expressed as a ratio.
- A 40× gap and a 60× gap are different stories. Until the conflict is resolved, neither end of the range can be presented as the result.
- **That structure — not any number — is the finding.** A large multiple on a home simulator against a chosen opponent, with no independent results, is a claim to be ledgered and questioned, not a result to be repeated.

## Family context — Alpamayo-R1 / Alpamayo 1

One generation back, for context only (not the subject of this piece):

- **Alpamayo-R1 / Alpamayo 1** — announced CES Jan 2026; paper arXiv:2511.00088. A 10B reasoning VLA.
- Code Apache-2.0; **R1 weights under a non-commercial licence** (contrast with Edge below).
- Claims as reported in research: AlpaSim Score 0.72 closed-loop on PhysicalAI-AV-NuRec; minADE6 0.85 m @ 6.4 s open-loop. Note the open-loop horizon differs (6.4 s vs Edge's 5 s) — the two minADE figures are not directly comparable as stated.
- Inference needs ≥ 24 GB VRAM (secondary source, per research).

Visibility context only: the family sits on NVIDIA's platform, appeared on two 2026 Hugging Face challenge leaderboards, and a TIER IV / Autoware integration was announced alongside — why the claim will be widely repeated, and why reading it carefully matters.

## Licences

| Item | Licence | Source |
|------|---------|--------|
| Alpamayo 2 Edge — model weights | OpenMDW-1.1 | Hugging Face model card (re-checked live Nov 16, 2026) |
| Alpamayo 2 Edge — source code | Apache-2.0 | Hugging Face model card (re-checked live Nov 16, 2026) |
| AlpaSim simulator | Apache-2.0 | Research, Nov 16, 2026 |
| Alpamayo-R1 — weights | Non-commercial licence | Research, Nov 16, 2026 |
| Alpamayo-R1 — code | Apache-2.0 | Research, Nov 16, 2026 |

Licence note for any future scoped check: Edge weights (OpenMDW-1.1) and AlpaSim (Apache-2.0) do not carry the R1 non-commercial restriction — but any actual use must re-read the current licence texts at that time. This package uses no weights and runs no code from either project.

## The unpublished soft spot — documented, not built

Everything that would let an outsider check the closed-loop claim is per-scenario, and none of it was published as of the research date:

- **Which** of the 875 scenarios produce the incidents? A handful of scenario classes, or spread evenly?
- Is Qwen-Drive-1.0's 0.25 km a few catastrophic scenario classes, or uniform failure across the set? The same average can hide opposite stories.
- Do the model's reasoning traces (Chain-of-Causation explanations) match the failures — does it explain a scene correctly and still drive it badly, or does the reasoning fail first?
- Per-scenario incident counts, rollout-by-rollout variance beyond the headline ± figure, and scenario-class breakdowns.

Documenting this gap is part of the deliverable. Nothing in this package fills it with invented detail.

## Scoped-check outline — what a junior check WOULD require

This is a protocol outline only. **None of it has been run.** No code in this package runs AlpaSim, loads the model, or reproduces any metric.

**Step 1 (first, tractable): open-loop minADE reproduction**
- Target: the open-loop figure — minADE6 @ 5 s = 0.52 m on the 1,392-sample PhysicalAI-AV set.
- Why first: open-loop is a single forward pass per sample — no simulator loop, no rendering-in-the-loop. Single-GPU scale. The card's inference notes (re-checked live Nov 16, 2026) describe testing on 1× H100 80GB, recommend at least 16 GB GPU memory for the measured configuration, and report ~12 GiB peak process memory for one sample — figures to re-verify at build time, not guarantees.
- Would require: dataset access under the PhysicalAI-AV dataset's own terms, the released checkpoint + inference code, a fixed sample list, and a pre-written scoring script whose ADE definition is checked against the card's stated metric before any run.
- Pass/fail defined in advance: reproduce within a stated tolerance, or report the gap as the result.

**Step 2 (second, only if Step 1 lands): closed-loop on a SUBSET of NuRec scenarios**
- Target: a named subset of the 875 scenarios — never the full set as a first attempt — run in AlpaSim with per-scenario incident logging, so the output is exactly the per-scenario detail the vendor did not publish.
- Would require: AlpaSim setup, NuRec scenario data, rendering capacity, a pre-registered subset (chosen before seeing results), and a logging format decided in advance (scenario ID, rollout, incident type, distance at incident).
- The comparison model question stays open at this step: re-running the chosen opponent is a separate scope decision, not assumed.

**Explicitly out of scope for a scoped junior check:** the full closed-loop reproduction, and any claim about the conflicted distance figures — 15.15 km, CONFLICT UNRESOLVED (see Conflict Banner), and 9.87 km, CONFLICT UNRESOLVED (see Conflict Banner) — until the conflict itself is resolved at the source.

## Execution risk — stated honestly

> **MAIN EXECUTION RISK: full 875 × 3 closed-loop reproduction is NOT verified as single-person-feasible.**
>
> NuRec rendering is heavy, the full run is 2,625 closed-loop rollouts, and no independent timing report exists as of the research date. Nobody should promise the full reproduction on a junior, single-person schedule. That is why the scoped check above is staged — open-loop first, closed-loop subset second — and why this package builds **neither** step now: the headline metric it would be checking is itself in unresolved conflict.

Other risks, plainly:
- Dataset access terms may gate Step 1 before any compute question arises.
- Metric-definition drift (ADE variant, horizon, at-fault definition) can silently produce a "reproduction" of a different number.
- Hardware validated by the vendor is H100-class; other GPUs were listed as not yet validated on the card as fetched.

## Honest status

- **What this is:** README + scaffold only — this README, a claim ledger (`claim_ledger.csv`), and a light documentation notebook (`alpamayo-claim-ledger.ipynb`) whose code cells only tabulate the ledger and do arithmetic on the claimed figures, clearly labelled as arithmetic, not measurement.
- **What this is not:** No eval build. No AlpaSim run. No model inference. No reproduced metric. No per-scenario data. Any of those would misrepresent the state of the work.
- **Why no eval build:** (1) The headline metric is in unresolved conflict between the primary card and a secondary source — building an "evaluation" on top of an unresolved headline would bury the most important fact. (2) Full closed-loop reproduction is not verified as single-person-feasible (see Execution risk).
- **Sources:** Research notes, Nov 16, 2026 (index-level), plus a live re-check of the Hugging Face model card on Nov 16, 2026, which confirmed the primary-card figures, setup, release date, and licences as ledgered above. The secondary figure remains index-level / TO-VERIFY at its original blog source, and the conflict remains unresolved.
- **Next step, if and when Narsiesse says so:** resolve the conflict at the source (checkpoint / RL-stage question to the primary source), review this package together with explain-back, then decide whether the scoped check's Step 1 is worth building.

## Files in this staging package

- `README.md` — this file.
- `claim_ledger.csv` — machine-readable claim ledger.
- `alpamayo-claim-ledger.ipynb` — light documentation notebook: the story of the claim and the conflict, plus tabulation / claim-arithmetic cells only.

---

## VERIFICATION — Nov 16, 2026 (joint review; approved by Narsiesse)

Desk verification against primary sources (HF model cards, the
NVIDIA developer blog as it reads today, release-day reports).
The ledger was updated the same evening on Narsiesse's word;
corrections are appended in the ledger notes, not overwritten.

- **Edge rows confirmed** on the live card `nvidia/Alpamayo2-Edge`:
  15.15 ± 0.04 km per at-fault incident (875 NuRec scenarios × 3
  rollouts); minADE_6 @ 5 s = 0.52 m (1,392 samples); 2.45B
  backbone + 0.2B action expert; released 2026-11-10. Weights
  OpenMDW-1.1 (two BF16 shards ≈ 5.3 GB, not gated); code
  Apache-2.0 (`NVlabs/alpamayo2-edge`); AlpaSim Apache-2.0
  (`NVlabs/alpasim` LICENSE file read).
- **THE CONFLICT — relabelled, still open.** The 9.87 km figure
  was staged as a "secondary blog" number. It was **NVIDIA's own
  developer blog on release day** (Pavone & Ivanovic, 2026-11-10,
  ~40×), corroborated by multiple release-day reports. The blog's
  current text reads 15.15 km / ~60×, matching the card; a second
  figure changed in the same edit (RL improvement 48.9% →
  128.5%), with no correction note. NVIDIA has published no
  explanation. The conflict is therefore: vendor blog
  (release-day) vs vendor card, cause **unverifiable** — record
  both, quote neither without the note.
- **R1 rows refreshed** from the live card `nvidia/Alpamayo-R1-10B`:
  weights licence now **OpenMDW-1.1** (the card's Description
  still says non-commercial — an internal contradiction; the
  licence section/tag govern); closed-loop **0.73 ± 0.01**
  (910 scenarios); open-loop **1.22 m @ 6.4 s** on 937
  "challenging" samples — a re-evaluation on a different set,
  not comparable to the staged 0.85 m. Code Apache-2.0 and
  ≥24 GB VRAM confirmed as staged.
- **Cross-ledger caution:** NVIDIA's Qwen baseline (0.25 km per
  at-fault incident) and Qwen's own AlpaSim at-fault score
  (0.37) are different metrics in different units. Not a
  contradiction; never merge them.

Still NOT done: nothing here is reproduced by us; every figure
remains vendor-reported. The AlpaSim grading of these models is
future work in the AutoE2E/NAVSIM lane, not this ledger's claim.

*Assistance note (standing method): the verification gathering was
done with AI assistance; the review, the approval to update, and
the spot-checks are Narsiesse's — the same method statement
carried across the portfolio.*
