Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR threshold sweep notebook (pick the operating point)

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-accuracy/` folder was read, never
modified):

- `lidar-threshold-sweep.ipynb` — 26 cells: 14 markdown,
  12 code; no stored outputs
- `lidar-threshold-sweep-build-note.md` — this file
- No explainer — written later, by design.

The accuracy build graded the family's repaired
PointPillars against the KITTI answer key at **one**
operating point — score ≥ 0.30, a threshold inherited for
cross-build comparability and never chosen. Its headline:
Car precision 0.629 / recall 0.979, Pedestrian 0.211 /
0.719, Cyclist 0.275 / 0.917, on the 115 of 300 frames the
pillar cap admits. One point is a diagnosis. This build
draws the **whole curve** — the same frames, the same
model, the same scoring machinery, thresholds swept
0.10–0.90 in 0.05 steps — and then **chooses** one
operating point per class by a rule stated in the notebook
(section 7) *before* the run, applied mechanically after
it. The rule is the deliverable; the numbers are its
output.

## How the accuracy build carries over — stated plainly

- **Model, data, population:** identical. Same pinned
  `pointpillar.onnx` (19,342,067 bytes, SHA-256
  `b48eada7…4f517`), same repair re-proof (60 weight
  tensors byte-identical), same object-training slice
  (frames 000000–000299; 573,214,320 bytes of velodyne
  fetched by range requests out of the 28,750,710,812-byte
  archive; labels zip whole under its size + SHA-256
  gate), same pinned wheels (`onnxruntime==1.32.0`,
  `onnx==1.23.2`, `remotezip==0.12.6`), CPU the planned
  path.
- **Cells reused verbatim** from the accuracy notebook,
  verified programmatically at build time: the install
  markdown and code, the section-3 data markdown, the
  spec/repair cell, the voxelize/decode/NMS cell, the
  cross-check markdown and asserts, the whole of section 6
  (the scoring rules and judgment calls — taxonomy, BEV
  IoU bars, range fence, DontCare exclusion, difficulty
  subsets), and the label-parsing / polygon-IoU / census
  cell with its unit checks.
- **Two named surgeries, nothing else:** the fetch cell's
  `BASE` path (this build's own output folder), and the
  pipeline markdown's one appended paragraph naming the
  change below. The cross-check is unchanged and still
  gates everything: 17,238 points → 3,947 pillars → 262
  candidates → 24 after NMS → **11 kept (10 Car,
  1 Pedestrian, 0 Cyclist)** at the family's 0.30.

## The one restructure: the scorer applies the thresholds

The accuracy build's `run_frame` applied the 0.30
threshold inside the pipeline and returned only the kept
boxes — one inference per operating point, and no way to
price any other point without re-running. Here
`run_frame` takes the threshold as an argument. The
cross-check calls it at 0.30 exactly as the siblings did;
the sweep loop calls it at the **capture floor, 0.10** —
the reference decoder's own floor, below which no
candidate survives to NMS in any build of this family.
One inference pass per frame captures the full post-NMS
detection set, scores attached.

The scorer then walks that captured set **once** per
scoring (two IoU bars × two difficulty subsets), greedy
in detection-score order exactly as section 6 specifies,
recording each detection's outcome (TP / FP / ignored)
and the score at which each label was claimed. Because
the matching is greedy strongest-first, a scoring at any
threshold t is exactly a *prefix* of that walk — a weaker
detection can never take a label from a stronger one — so
precision and recall at all 17 thresholds are read off
the single walk with no re-inference and no
approximation. That equivalence is not just argued: the
run **asserts** the walk's 0.30 prefix against the
accuracy build's published counts (below), and the desk
verification additionally diffed this build's per-frame
record at 0.30 against the accuracy build's own
`per_frame.csv` — **300 frames, zero differing fields**.

## The choice rule — stated in the notebook before the run

Per class, at the headline scoring (all labels, IoU 0.5):

> The operating point is the **highest swept threshold
> whose recall is still at or above the class's recall
> floor**. If no threshold above 0.30 meets the floor,
> keep 0.30 — the knob buys nothing for that class at its
> floor.

Floors: **Car 0.95** (a miss is the expensive error; at
most ~3 points of the 0.979 recall at 0.30 may be given
back), **Pedestrian 0.70** (miss-priced too, and already
the weakest class — the floor sits just under its 0.719
so the knob cannot make it meaningfully weaker),
**Cyclist 0.90** (within one or two boxes of its 0.917).
The moderate subset is swept and recorded but does not
drive the picks — stated in the notebook, not decided
here.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5, onnx
1.23.2, onnxruntime 1.32.0 (the pinned wheels), remotezip
0.12.6, CPU only. The delivered notebook was executed
end-to-end (nbconvert, fresh `/content/lidar_threshold_sweep`,
downloads re-fetched and re-hashed, delivered configuration
unchanged): all 12 code cells ran, **zero errors**. Pins
verified (model, cross-check frame, labels zip); polygon-IoU
unit checks and the transform sanity gate passed;
**cross-check exact**; the delivered `.ipynb`'s cell sources
were verified identical to the executed copy's, and the
delivered file carries no stored outputs. The PR-curve plot
was eyeballed against the table (curves, 0.30 rings and
rule-pick stars all land where the numbers put them; one
annotation, Cyclist 0.90, is clipped at the panel edge — a
cosmetic nit, recorded here rather than silently fixed).
Total execution ~24 minutes, of which the sweep loop was
327 s and the range-request fetch of the 573 MB slice was
the bulk of the rest on this connection.

**Reference gate — PASSED in the run.** The sweep's 0.30
row reproduces the accuracy build's counts **exactly**,
all eight scorings: Car@0.5/all 382/225/8/13, Car@0.7/all
366/243/24/11, Pedestrian 64/239/25/0, Cyclist 22/58/2/0,
and the four moderate rows likewise (TP/FP/FN/ignored).
The population is the accuracy build's population:
**115 frames scored, 185 skipped by the pillar cap** —
every rate below describes that same density-selected
subset, exactly as the accuracy note warned.

### What the run measured (all labels; full grid in the notebook and `sweep_table.csv`)

Key rows, Car @ IoU 0.5:

| thr | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|
| 0.10 | 387 | 887 | 3 | 0.304 | 0.992 |
| 0.30 | 382 | 225 | 8 | 0.629 | 0.979 |
| 0.40 | 375 | 160 | 15 | 0.701 | 0.962 |
| 0.50 | 362 | 106 | 28 | 0.774 | 0.928 |
| 0.60 | 349 | 82 | 41 | 0.810 | 0.895 |
| 0.90 | 190 | 22 | 200 | 0.896 | 0.487 |

- **The curve is a ramp, not a step.** Car precision
  climbs ~0.07 per 0.10 of threshold through the middle
  (0.629 → 0.701 → 0.774 → 0.810) while recall bleeds
  steadily. There is no magic point where the false
  alarms suddenly end; the trade is priced everywhere.
- **Car @ 0.7 sits strictly inside Car @ 0.5** — recall
  at or below the 0.5 bar at every one of the 17
  thresholds (S6, held), precision likewise.
- **Pedestrian's false-alarm mass lives at the bottom.**
  At the 0.10 floor the class reports 1,664 false alarms
  against 69 hits (precision 0.040). Precision does keep
  climbing with the bar — 0.495 at 0.50, 0.569 at 0.60,
  0.720 at 0.75 — but recall pays full price for every
  step (0.596 / 0.416 / 0.202), and at 0.90 the class
  reports nothing at all: every pedestrian detection in
  the slice scores below 0.90.
- **Cyclist's recall is flat 0.917 from 0.10 through
  0.40** — all 22 true positives score ≥ 0.40 — while its
  false alarms fall 404 → 22 over the same span, and from
  0.70 up the class has **zero** false alarms (precision
  1.000 on 17, then fewer, hits).

### The picks — the rule applied mechanically

| Class | Floor | Pick | P / R at pick | P / R at 0.30 | The trade |
|---|---|---|---|---|---|
| Car | 0.95 | **0.40** | 0.701 / 0.962 | 0.629 / 0.979 | +0.072 P for −0.018 R |
| Pedestrian | 0.70 | **0.35** | 0.274 / 0.708 | 0.211 / 0.719 | +0.063 P for −0.011 R |
| Cyclist | 0.90 | **0.40** | 0.500 / 0.917 | 0.275 / 0.917 | +0.225 P for +0.000 R |

- **Car's floor binds by one box.** At 0.45 recall is
  370/390 = 0.9487 — one claimed car under the 0.95
  floor — so the rule stops at 0.40. The pick is the
  floor working as written, not a preference.
- **Cyclist is the curve's one free lunch:** precision
  nearly doubles (0.275 → 0.500) at literally no recall
  cost, because every true cyclist report was already
  confident and a third of the false alarms were not.
- **Pedestrian's pick is the rule declining a bad
  trade.** Precision past 0.50 exists on the curve (see
  above) but only at recall 0.42 and below; at the 0.70
  floor the knob can only buy +0.063. The recommendation
  is 0.35, and the priced curve beside it is the evidence
  that this class's problem is not its operating point.

### Prediction grades — as printed by the notebook's own grading cell

- **S1 cross-check exact — HELD.**
- **S2 the 0.30 row reproduces the accuracy build
  exactly — HELD** (asserted in the run; gate, not
  forecast).
- **S3 Car precision crosses 0.80 in 0.50–0.70 with
  recall ≥ 0.90 there — MISSED, narrowly.** The crossing
  lands in band (first ≥ 0.80 at 0.60, precision 0.810)
  but recall there is 0.895 — two claimed cars (349 of
  the 351 needed) under the 0.90 line.
- **S4 the knob cannot fix Pedestrian — MISSED as
  written.** Its first half failed: precision at 0.60 is
  0.569, not below 0.50. Its second half held: the rule's
  pick gains only +0.063. The honest summary is narrower
  than the prediction was: the knob *can* push pedestrian
  precision past 0.50, but only at recall 0.416 — a trade
  the floor exists to refuse. The prediction conflated
  "cannot" with "cannot at any recall worth keeping";
  the run separates them.
- **S5 Cyclist lands between — MISSED, narrowly, in the
  good direction.** Precision at 0.50 is 0.606, 0.006
  above the predicted band's top (recall half held:
  0.833 ≥ 0.75). Cyclist false alarms fell faster with
  the bar than predicted — gone entirely by 0.70.
- **S6 the strict bar never finds more — HELD** at all
  17 thresholds.
- **S7 the rule buys Car a real trade — MISSED.** The
  pick landed at 0.40, below the predicted 0.45–0.70,
  with precision 0.701, below the predicted ≥ 0.75 —
  because recall ≥ 0.95 runs out one box past 0.40
  (above). The trade the rule actually bought (+0.072)
  is real but smaller than forecast.

The pattern across S3/S7 (and inversely S5): one
calibration error — the predictions overestimated how
cleanly the score separates true from false in the
0.40–0.60 region *for Car* (its precision ramps instead
of jumping) and underestimated the separation for the
small classes (their false-alarm mass sits lower than
assumed). The misses stand in the run's own grading,
unedited; the bands were not widened after the fact.

Desk scratch (builder script, executed notebook, outputs
zip, metrics, curve plot) is retained in the goal's
`hidden_files/lidar-threshold-sweep-scratch/`.

## Gaps / open seams — stated without varnish

- **The scored population is density-selected**, inherited
  from the accuracy build unchanged: 115 of 300 frames,
  chosen by the model's pillar budget. The curve and the
  picks are exact for those frames; a cap fix changes the
  population, and the sweep would need re-measuring on it,
  not re-reading.
- **Small denominators on the small classes**, also
  inherited: Pedestrian recall rests on 89 scored labels,
  Cyclist on 24. Cyclist's flat 0.917 and its precision of
  1.000 at high thresholds are 22-of-24 and 17-of-17
  statements; a few boxes either way move them. Counts
  are printed beside every rate in the sweep table.
- **The floors are stated prices, not derived optima.**
  0.95 / 0.70 / 0.90 encode this portfolio's judgment
  about what a miss costs per class. A different
  operation — different costs, different slice — should
  state different floors; the rule's form (highest
  threshold at or above the floor) is what transfers.
  Car's pick sitting one box from the next grid point is
  a reminder that the picks inherit the 0.05 grid's
  coarseness too.
- **BEV IoU, swept thresholds, 300 frames** — still not
  official KITTI AP, and no point on these curves is one.
  The curves are single-pass operating characteristics of
  this detector on this slice, nothing wider.
- **The Colab Run-all is still Narsiesse's to make.** The
  desk run closes the code seam; Colab's environment is
  the same untested remainder the sibling builds carried
  at this point, and the notebook's first Colab run
  re-grades every prediction against its own machine and
  its own fetch — including the reference gate, which
  will fire there if anything in the chain differs.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at its full delivered
configuration (300-frame slice, 17 thresholds, both IoU
bars, both difficulty subsets), on its own cells, with
zero errors: pins and gates passed, cross-check exact,
the 0.30 reference row asserted against the accuracy
build in the run and independently diffed per-frame with
zero differences, the outputs zip produced and its curve
plot eyeballed against the table. The prediction misses
(S3, S4, S5, S7) are part of the result, not a bar to the
grade — the run is the evidence, and what it measured is
recorded above, misses included.
