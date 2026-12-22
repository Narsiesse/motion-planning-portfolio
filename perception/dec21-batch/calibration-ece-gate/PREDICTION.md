# Prediction — registered before seat run

Calibration ECE gate, 3050. Rule of Nines: Finding the Long Tail of
Grau KITTI on Grey Asphalt — *Faint, Still, Rare: night, winter,
small animals*. 36 of 50, count unchanged. This gate adds no study.

Census seat result (verified record): FOUND_ROWS, exactly one
ROWS_SCORE_OUTCOME candidate —
`C:\content\bib-calibration\calib_scores.jsonl`, 25,115 rows,
columns drive/group/score/correct, 5,465,179 bytes.

Known summary to reproduce: ECE 0.1022 -> 0.0535 at temperature
T=0.75. Conformal coverage 0.9691 stays record-only here: the census
rows carry no split/conformal columns, so this pack does not recompute
it and claims nothing about it.

## Exactly these variants — no fishing beyond them

ECE definition (all variants): ECE = sum over bins of
(n_bin / N) x |mean_correct_bin - mean_score_bin|. Empty bins
contribute 0.

1. **Primary: 10 equal-width bins.** Bins [0,0.1), [0.1,0.2), ...,
   [0.9,1.0] (score exactly 1.0 lands in the last bin).
2. 15 equal-width bins, same edge rule.
3. 10 equal-mass bins: rows sorted by score, split into 10 contiguous
   groups as equal as possible (group b = sorted indices
   [floor(bN/10), floor((b+1)N/10)); ties split by sorted position).

Temperature scaling (all variants, before vs after):
p' = sigmoid(logit(p) / 0.75), with p clipped to [1e-6, 1-1e-6]
before the logit.

Also reported, not gated: per-group row counts and ECE (primary
10 equal-width definition, before/after), overall score mean,
correct mean, scaled score mean, row count, drive count, and an
exact-duplicate check on (drive, group, score, correct) tuples.
Duplicates are reported only; they alone neither pass nor fail.

## Gate — decided before the run

- **PASS**: primary variant matches BOTH 0.1022 (before) and 0.0535
  (after) within 0.0005 each (rounding) AND row count is exactly
  25,115 AND the independent checker recount agrees. Only then is a
  calibration bootstrap unblocked — for a later pack, never this one.
- **VARIANT_MATCH**: another pre-registered variant (15 equal-width
  or 10 equal-mass) matches both numbers within 0.0005 but the
  primary does not. Gate still NOT passed until the ECE definition
  behind 0.1022 -> 0.0535 is confirmed. Bootstrap stays BLOCKED.
- **BAR_MISS**: no pre-registered variant matches, or the primary
  matches on the wrong row count, or the checker disagrees. Miss
  stands, labelled honestly. Bootstrap stays BLOCKED.
- **BLOCKED_ROWS_MISSING**: row file not found. No fake rows, totals
  never turned into rows.
- **BLOCKED_INVALID_ROWS**: any row fails score in [0,1] / correct
  in {0,1} / parse. Gate not graded on partial data.

Prediction, stated plainly: if these are the rows behind the summary
and the summary used the common 10 equal-width definition, primary
PASS. If the summary used a different binning, VARIANT_MATCH is the
honest landing and it still teaches us the definition. Either way the
gate decides before any bootstrap number exists.

Fences: no bootstrap in this pack, no rows generated or altered,
read-only on the row file, 36/50 unchanged, generic wording only.
