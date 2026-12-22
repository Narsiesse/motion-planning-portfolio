# Rule of Nines — remaining 14 priority list, Dec 22, 2026

**Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt** — *Faint, Still, Rare: night, winter, small animals*

His ruling Dec 22: **no cuts yet — priority list only, most to least important.**
Count stays **36 of 50**, no adds, until he rules the count moves. Simulation only; graded loop 9,987.4 m unchanged.

## Ground truth first (ledger reconciliation)

The 14 rows not counted as Graded in the shipped ledger are:
**#8, #10, #11, #18, #26, #29, #34, #36, #40, #43, #45, #46, #47, #50**
(source: shipped ledger desk record (path withheld);
Dec 19 plan desk record (path withheld)).

Six of the 14 have **already graded or been measured** behind stale ledger rows
(independent checker audit Dec 22). They need bookkeeping/ruling, not new runs:

- **#34 selective prediction** — graded Dec 11–12, checker PASS Dec 20 recheck:
  tau 0.89, coverage 0.7798, P34-1 HELD, P34-2 MISSED, P34-3 HELD, K34-3 FIRED.
  Evidence: desk record (path withheld),
  desk record (path withheld).
- **#29 curriculum** — graded after Dec 14 lock: Arm O ped recall 0.1436 vs
  Arm S 0.1039; C29-P1 HELD, C29-P2 MISSED, C29-P3 HELD. Held as post-ship add.
- **#40 falsification Spec B** — graded Dec 11 at desk grade (a):
  P40-1 PASS, P40-2 MISSED (packed-snow critical speed 30 km/h, band 40–70),
  P40-3 MISSED. Spec A (CARLA) remains bench-gated.
- **#43 reliability demonstration** — graded and reproduced Dec 11 (Mac):
  treatment Car recall 0.4467 vs band [0.4905, 0.5505], control 0.5205; P43-1 MISSED.
- **#50 part-based** — already measured inside graded #4/Arm 5 (Dec 5 census:
  resolved, not a gap). Separate count credit needs his ruling; no double-count.
- **#36 voting** — graded Dec 22 on 3050, checker PASS, BAR_MISS stands:
  vote recall 0.0458 vs best single 0.1034, vote FP 1,735, FP bar passed.
  Evidence: desk record (path withheld); published on website.

So genuinely ungraded work = **8 studies (#8, #10, #11, #18, #26, #45, #46, #47)**
+ 6 ledger/count bookkeeping acts. #34/#40/#43/#50 predate the Dec 14 lock yet
were excluded from shipped Graded rows — that defect is named, count still 36/50.
Nothing is cut. Ranking rule (Grok, adopted Dec 22): night/winter data-on-hand
first for Jan 5, small animals later (highest science, slowest proof),
redundant intensity-axis work lower, geometry-dominated designs need separation.

## Priority list — most to least important

| Rank | Study | Lane | Why here | Data / exact path | Seat | Paired rows? | Time (estimate) |
|---|---|---|---|---|---|---|---|
| 1 | #34 Selective prediction / abstention | winter + stats | Already graded; ledger truth + stats strength. Bookkeeping only. | desk record (path withheld); checker desk record (path withheld) | desk | yes — 38,800 verdict cells | desk hours |
| 2 | #43 Reliability demonstration statistics | stats | Already graded Dec 11, P43-1 MISSED; bookkeeping, stats answer for Jan 5. | grade record Dec 11; Dec 16 stats card | Mac (recorded) / desk bookkeeping | paired treatment vs control | desk hours |
| 3 | #40 Falsification / adversarial search | winter / safety | Spec B graded Dec 11; bookkeeping. Spec A CARLA leg remains. | Arm 1 summary + `3d_ann.json` 2019_02_27/0079; `bib-falsification-40-*.zip` | desk done; 3060 Spec A | partial sweep grid | desk hours; Spec A hours (estimate) |
| 4 | #29 Curriculum learning | winter | Graded post-lock; count/surface reconciliation. | grade record Dec 14, Arm O vs S | 3050 (second arm, recorded) | yes same data | desk hours |
| 5 | #36 Diverse redundancy / voting | winter | Graded Dec 22 BAR_MISS, published; ledger row stale. Improvement = new design later. | desk record (path withheld) | 3050 done / desk | yes identical candidates | desk hours |
| 6 | #50 Part-based / deformable models | small animals / pedestrian | Measured inside graded #4; ruling on separate credit, no double-count, no new build queued. | Arm 5 / graded #4 record | desk ruling | measured within #4 | desk hours |
| 7 | #26 Knowledge distillation | winter | Built, registered, teacher pass 437/437 Dec 13; student stages resume from pod volume. Closest ungraded to runnable. | `bib-distillation-26-linux-send.zip`; checkpoint hash-verified Dec 12 | cloud GPU L4 US-MO-2 (recorded; Dec 14 balance/capacity not current) | yes student vs teacher | re-price at resume; 5–12 GPU-hr was old design estimate |
| 8 | #46 Human-in-the-loop verification | all lanes | Top-50 review packet + renderer already exist; his sitting is the gate. | review packet top-50 (recorded) | his hands + desk | yes blinded same cases | ~30–60 min sitting (recorded estimate) |
| 9 | #8 Frame selection / lucky imaging | winter | P8-1 drafted, but data-producer-blocked: Arm 2 saved outputs are frozen test only, no val candidate stream exists, K8-1 gate. | design `08-frame-selection.md`; val stream must be produced PC/pod | PC/pod producer, then desk | yes if val stream produced | producer job + <1 CPU-hr re-grade (design estimate) |
| 10 | #10 Track-before-detect | still / small-animal shape | High science grey-cat shape; bridging only, proper build + registration owed. | CADC sequences; knee G=2 | 3050 + desk (proposed, unverified) | yes if scores exported | build days (estimate, unpriced) |
| 11 | #18 Synthetic data — physics sim | winter / sim | Separate from #20 Q3; intensity handling first; definition-blocked. | CARLA 3060 CARLA 0.9.16 install on the 3060 seat; CADC val | 3060 + grading (proposed) | yes dose vs control | unpriced until registration |
| 12 | #45 Continual / lifelong learning | night + winter | Policy/rehearsal design; expensive repeated training. | CADC date order, leakage fence | 3050/cloud GPU (proposed) | frozen partitions | GPU days (estimate, unpriced) |
| 13 | #47 Fleet data engines / shadow mode | night / field | One-truck/car shadow design; work-truck collection hard kill K47-2; season-scale. | design `47-one-truck-data-engine.md`; no harvest in hand | his drives + desk review | n/a harvest | season-scale |
| 14 | #11 Event-based sensing | night/winter/small | No event data by design; census first, grade census either way. Last = data-blocked, not cut. | no verified event dataset | desk census | no | census hours; study unknown |

## What this list does / does not do

- Does: orders all 14, names data/seat/paired-rows/time, separates graded
  bookkeeping (ranks 1–6) from ungraded work (ranks 7–14).
- Does not: cut any study, move the 36/50 count, register any prediction,
  or claim any new grade. Count moves only on his ruling, all surfaces together.
- Estimates are labelled estimates; design-priced figures named as design estimates.
- Exact Windows data paths beyond those verified above are **not guessed** —
  each build's census step names the path/seat before launch.

## Next step

Ranks 1–6 are desk/bookkeeping. First ungraded run candidate is #26 resume
(re-price/re-seat from actual pod state first), then #46 sitting.
#8 needs a val-stream producer job before any re-grade; K8-1 gate stands.

Verification: ledger + Dec 19 plan + Dec 20 #34 correction + Dec 22 #36 JSON read
at desk. Independent second checker audit Dec 22: identities PASS, initial
status claims FAIL — corrections applied above (#43 graded, #50 measured,
#8 producer-blocked, #26 cloud GPU resume, #46 packet exists). Grade (b) desk record.
