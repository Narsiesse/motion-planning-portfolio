# Stats family + power registration — Dec 22, 2026

Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt —
*Faint, Still, Rare: night, winter, small animals*. 36 of 50, no adds.
Simulation only. Graded loop 9,987.4 m unchanged.

Adopted narrowed from Grok item 5, checked against the record
(Dec 16 stats card, Dec 21 bootstrap census). No blanket correction
across 50: the programme is 36 graded builds + 14 remaining with
registered bars, not 50 p-value tests of one claim. Correction lives
inside a declared family feeding one conclusion.

## Publishable family definition (ship beside the intervals)

> Primary family, first stated Dec 16, 2026 as the example registered
> family and firmly declared before formal testing Dec 21, 2026: vehicle live-vs-muted, vehicle live-vs-zeroed,
> pedestrian live-vs-muted, pedestrian live-vs-zeroed — four paired
> contrasts on identical placements (vehicles 22/480 → 276/480 →
> 372/480; pedestrians 9/330 → 15/330 → 34/330). Muted-vs-zeroed
> contrasts are secondary. If p-values are reported for this family,
> Holm step-down adjustment applies (first-step alpha 0.0125);
> intervals and effect sizes are reported regardless. The 36 graded
> studies are not one family; results outside this family are
> exploratory/descriptive unless their own family is declared in
> advance.

Formal paired bootstrap intervals already published sit inside this
family: vehicle muted-live +52.92 pp [48.54, 57.08], zeroed-live
+72.92 [70.21, 75.62]; pedestrian muted-live +1.81 [-0.94, +4.88]
(includes zero, stated), zeroed-live +7.59 [3.61, 11.59].

Holm, not Bonferroni, if p-values appear: same family-wise error
control, uniformly more powerful. Benjamini-Hochberg FDR only for
labelled exploratory screening. No p-values are currently published,
so no adjusted values are claimed here — the rule is registered
before any appear.

## Power registration template (one per remaining study)

Power for paired binary outcomes (McNemar) is driven by discordant
pairs — placements where arms disagree — not total n. Margins alone
cannot give power: pedestrian 9/330 → 15/330 is a +6 margin, so
discordant count is at least 6 and unknown without per-placement
rows. No post-hoc power on graded studies.

Each remaining study registers, before running:

1. Contrast and family (primary / secondary / exploratory).
2. Expected discordant rate, from pilot or rows on hand, named
   source — or "no rows: descriptive only, no power claim".
3. Cluster unit (placement / frame / drive) and resampling unit.
4. Minimum effect worth detecting, as pi = share of discordant
   pairs favouring one arm.
5. Required discordant pairs from the table/script, then total
   pairs = discordant needed / discordant rate. Table assumes
   independent discordant pairs; placements clustered by frame/drive
   need a design-effect inflation on top, stated in the registration.
6. Alpha rule: Holm inside declared family, or descriptive only.

Required discordant pairs, 80% power, two-sided alpha; normal-
approximation start bumped until exact binomial power >= 0.80
(recompute: `python3 stats_power.py`, self-check included):

| pi | alpha 0.05 | alpha 0.0125 (Holm first step, m=4) |
|---:|---:|---:|
| 0.60 | 199 | 279 |
| 0.65 | 90 | 123 |
| 0.70 | 49 | 70 |
| 0.75 | 30 | 44 |
| 0.80 | 20 | 31 |
| 0.90 | 12 | 15 |

Worked reading (illustrative, not a claim): at pi = 0.70 and a 10%
discordant rate, alpha 0.0125 needs 70 discordant pairs, so about
700 total paired placements. If rows on hand cannot supply that,
the study registers as descriptive only before it runs — that label
is the honest grade, not a failure discovered after.

## Interview sentence

"Four primary contrasts were declared before formal testing; Holm
adjustment is registered if p-values are ever reported, and power
for the remaining studies is registered on discordant pairs, or the
study is labelled descriptive only. The 50 studies are not one
family, so there is no blanket correction to hide behind."

Verification grade (a) for arithmetic: table recomputed by
stats_power.py here, Holm self-checks pass. Family definition is
record transcription (Dec 16 card + Dec 21 census), grade (c) for
provenance, quoted above.
