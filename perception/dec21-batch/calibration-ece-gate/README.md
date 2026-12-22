# Calibration ECE gate — 3050

One question: do the census-found rows reproduce the known summary
ECE 0.1022 -> 0.0535 at T=0.75, under a definition registered before
the run? This is the gate that must pass before any calibration
bootstrap. No bootstrap runs in this pack.

- Row file: `C:\content\bib-calibration\calib_scores.jsonl`
  (25,115 rows, drive/group/score/correct, 5,465,179 bytes at census).
  A `calib_scores.jsonl` beside the script is also accepted (desk
  smoke / deliberate copy) and is labelled as local in the JSON.
  Missing file = BLOCKED_ROWS_MISSING, nothing generated.
- Variants (exactly three, see PREDICTION.md): 10 equal-width bins
  (primary), 15 equal-width, 10 equal-mass. Temperature
  p' = sigmoid(logit(p)/0.75), p clipped to [1e-6, 1-1e-6].
- Gate: PASS only if primary matches 0.1022 and 0.0535 within 0.0005
  each AND rows = 25,115 AND the independent checker (re-read +
  separate binning code) agrees. Another variant matching without
  the primary = VARIANT_MATCH, gate still not passed. No match =
  BAR_MISS, bootstrap stays BLOCKED.
- Also in the JSON: per-group counts/ECE, overall score/correct
  means, drive count, exact-duplicate check, full bin tables.
- Pure stdlib, no installs, UTF-8 everywhere, lap lines throughout.
  Read-only on the row file; only output is the results JSON.

Interview sentence: "Calibration error halved, 0.1022 to 0.0535; before
claiming any bootstrap interval I re-ran the ECE from the 25,115
score rows under a pre-registered binning definition, because
aggregates cannot be resampled and a mismatched definition would
make the interval about the wrong number."

Fence: gate only, no bootstrap, no fake rows, 36 of 50 unchanged.
Desk smoke in desk-smoke-results.json is synthetic-labelled desk
evidence, not a seat result.
