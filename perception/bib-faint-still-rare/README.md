# Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt

*Faint, Still, Rare: night, winter, small animals*

Fifty methods, one problem: a LiDAR detector that performs on ordinary winter traffic can still miss the objects that matter most — the faint, the still, and the rare. A dark vehicle at night. A pedestrian with almost no returns. An animal at the edge of the road in falling snow. This programme takes fifty published and classical methods for finding such objects, one at a time, and puts each one on real winter driving data (the CADC dataset) behind a PointPillars-class detector: a prediction pre-registered, the run itself, and a grade read against that prediction, with the verdict printed either way.

This programme started on the road, not at a desk. I drive fuel at night, in Ontario winters. The objects that matter out there are not the easy ones — they're the ones with almost nothing to see: a dark car with no lights, a pedestrian in black on an unlit shoulder, an animal at the snow line. If a detector is going to fail, it fails there first. So the question I brought to the data was a driver's question: not how the detector does on the average frame — but where it goes blind. The problem had also been named in public: Musk's grey kitten on grey tarmac — the road user good weather hides — and snow, the Canadian winter this programme's data comes from.

**Status: In Progress**

*Built with AI assistance, directed, run, and reviewed by the author — assistance labelled openly.*

36 of 50 methods have been run on winter data and graded — every verdict printed with the work, the passes and the misses, each read against the prediction registered before its run.

The ledger below lists all fifty: what each method is, what state it is in, and the file where its evidence lives. The count at the top moves when a verdict lands, and only then.

## Programme status

![Programme status](bib50-scorecard-dec10.png)

*The 50-study programme as pictured at Dec 10, 2026; the ledger
below is the current count.
"Graded" says nothing about whether the verdict was a pass — misses
and fired kills are grades.
Source: the programme status table of Dec 10, 2026, itself reconciled
from the per-study files of record.*

The fine-tuning method used across this programme — a pretrained backbone kept frozen, its head replaced and retrained on the new task — follows the recipe in Lex Fridman's MIT 6.S094 lectures, where a competition entry chopped an ImageNet network's head and fed its features to a sequence model. The recipe was reproduced here as a standalone study before it was put to work.

## Governing plan

The governing plan is `edge-case-research-plan-nov27.md`. Supporting censuses in this folder are `dataset-fix-censuses-nov30.md` and `driving-data-harvest-census-nov30.md`. The plan records that CADC's entire animal content is one stationary individual in drive 2019_02_27/0079, LiDAR-visible in 26 of 84 frames.

## How a study runs

Each method enters the ledger with its predictions — and its kill conditions, the results that would close the line — registered before anything runs. The run is then graded against those registered numbers, not against expectations formed afterwards. A miss stands as printed. A fired kill closes the line, and the closure is part of the result. Studies still in motion at the time of writing include #26 distillation (built, awaiting its seat run — not running) and the #29 curriculum re-host (designed, not yet built); the #20 V2 dose study — a redesigned synthetic-data dose with a placement gate, an extension of the already-graded #20 rather than a new row — is registered and queued. The programme's target is all fifty graded; the 14 methods not yet counted as Graded are named by state in the ledger below, not carried silently, and the candidate builds past the fifty are named as future work below.

## The ledger

Counting rule: a method is **Graded** only if it ran on real data and a grade verdict for it exists in a file. "Graded" says nothing about whether the verdict was a pass — misses and fired kills are grades. Reconciliation: 36 Graded + 0 Running + 2 Built, not yet (fully) run + 8 Designed, not yet built + 2 Exercised within graded runs + 2 Ran in part = 50 (so 14 are not yet counted as Graded). A Graded row whose footnote says testing or tuning continues openly (#2, #6, #49) is counted once, on the grade already filed; that continuing work adds no row and does not change the count.

| # | Method | State | Evidence |
|---|---|---|---|
| 1 | Anomaly / OOD detection | Graded — Arm 5 residual stream; the residual finding reproduced digit-for-digit (log-mining Test 1, grade (a)) | reaudit-dec4.md |
| 2 | Open-set recognition | Graded — Dec 11, 2026: P2-1 MISSED (AUROC 0.6125 vs ≥0.80), P2-2 HELD (retention 0.9944), P2-3 MISSED; 71,056 probes. Footnote: the reproduction smoke ran relaxed (deviation 0.0019 vs the 0.001 bar), so this is an approximate reproduction; testing and tuning continue openly | grade record Dec 11–12 |
| 3 | Post-hoc OOD scoring | Graded — pooled AUROC MSP 0.3566 / energy 0.3566 / Mahalanobis 0.4098; P1 MISSED, P2/P3 HELD, P4 MISSED (no animal frames reached the grader — staging cause on the record) | 2026-12-07.md (grade of Dec 6, from the executed notebook) |
| 4 | Background modelling / negative space | Graded — comprehensive negative: the verifier cuts 96% of false positives but at recall cost 0.65 (Car) / 0.77 (Ped) against a 0.05 allowance; NS-P1–P4 FAIL, K-NS-1/2/3 FIRED | sequence-arm5-grades-dec5.md |
| 5 | Change detection / differencing | Graded — Arm 4 measured on CADC+ pairs (the Boreas leg is built but has never run) | reaudit-dec4.md |
| 6 | Real/bogus vetting | Graded — Dec 14, 2026: trained vetter val precision 0.2383 / recall 0.7102 vs rule 0.2186 / 0.7222, AUROC 0.707; P6-1 MISSED (+0.0198 vs +0.10), P6-2 MISSED (0.707 vs 0.85), P6-3 VOID; K6-1 fired — the rule stands, the trained vetter is a dead end at this feature set; testing continues openly | vetter_verdict.json (Dec 14 grade) |
| 7 | Temporal accumulation / persistence | Graded — Arm 2, measured on the frozen test | reaudit-dec4.md |
| 8 | Frame selection / lucky imaging | Designed, not yet built — named in the register with one draft prediction; never implemented, never run | reaudit-dec4.md |
| 9 | Sequence models | Graded — the pose-free variant failed all three graded questions (SQ-1/2/4 FAIL; K-SQ-1, K-SQ-2 FIRED); the headline pose-based configuration never executed — no usable pose source on CADC val | sequence-arm5-grades-dec5.md |
| 10 | Track-before-detect | Built, not yet run — bridging build desk-closed (knee G=2); track-before-detect proper unbuilt; never run on real data | reaudit-dec4.md |
| 11 | Event-based sensing | Designed, not yet built — census watch item only, by design; no build, no run | reaudit-dec4.md |
| 12 | Class re-weighting | Graded — graded negative: RW12-P1/P2/P4 MISSED, P3 HELD, K-RW FIRED; the line closes on the kill | 2026-12-07.md (grade of Dec 6, from the chain log) |
| 13 | Resampling / balanced sampling | Graded — Dec 11, 2026, grade (a): the `balance_rare 3.0` dial isolated as a paired run (Arm ON 3.0 vs Arm OFF 1.0, 1,324 val frames): P13-1 HELD (Pedestrian Δ 0.0), P13-2 MISSED by overshoot (BusGroup Δ +22.22 vs the [+1, +12] band), P13-3 HELD (no collateral damage); K13-1 not fired; every number independently re-derived at the desk, digit for digit | grade-balanced13-dec11.md |
| 14 | Focal loss | Graded — graded negative: FL14-P1/P2 MISSED, P3 HELD; K-RW FIRED | 2026-12-07.md (grade of Dec 6, from the chain log) |
| 15 | Hard-example mining (OHEM) | Graded — P15-1 HELD (Pedestrian recall 0.0356 → 0.1039), P15-2 HELD, P15-3 MISSED (false positives +17.74% vs ≤10%); de-flood arms graded after it (×0.52, then ×0.75 all predictions HELD: Pedestrian 0.1039, Car 0.463, FP 8,367) | grade records Dec 13 |
| 16 | Copy-paste / GT-sampling | Graded — Dec 12, 2026: the full run completed Dec 11; the first grade attempt stopped on an orphaned split step (the reshaping script existed in the spec but nothing ran it — diagnosis of record); the split was run, the run re-graded at the seat, and the grader's receipt (RECEIPT DONE, exit 0) closed the grade against CP1–CP5 as registered in the build note of record | diagnosis-grade16-dec11.md; bib-copypaste-grade-16-build-note.md |
| 17 | Augmentation families (intensity dial) | Graded — the control leg only: control re-run weights hash-matched the pin, K17-0 STANDS FIRED (BusGroup distance recall +0.0772 vs the ±0.03 band); dial arms A–D never ran and P17-1…P17-4 are UNPRICED (reopened as future work under CR-DIAL17-3) | dial17-control-rerun-grade-dec8.md |
| 18 | Synthetic data — physics sim | Ran in part — grade not established: the CARLA bench ran and was graded Dec 9 (PW-S4/S5, PE1–PE4 HELD), but that is a bench/stream check, not a verdict on the synthetic-data method; the first training-on-sim-data test is #20's Q3 | 2026-12-09.md (bench grade); bib-sim-probe-20-build-note.md |
| 19 | Generative rendering | Graded — Dec 11, 2026: P19-1 MISSED (+10.28 pts, overshoot), P19-2 MISSED (+3.31 pts, overshoot), P19-3 HELD (animal hits 0 vs 0, fence +3), P19-4 HELD (reproduction +0.33 pts inside the ±3 band); the K19-LEAK fence fired on the overshoot and the leakage audit cleared — no leakage found, the val grade stands | grade-p19-3-p19-4-and-leakage-dec11.md |
| 20 | Domain randomisation | Graded — Q3 micro-train KILL/REDESIGN: PP-1 MISSED (Ped delta −16.11 vs [−3,+3]), PP-2 MISSED (Car delta −25.0 vs [−2,+2]), PP-3 MISSED (Ped precision drop 29.13 vs 5-pt fence); B0 control re-grade exact (drift 0.0/0.0). The 300-frame sim dose damaged the detector on real data; generation does not proceed; redesign moves to lever 2 (placement) under a new registration. Diagnostics graded: centre check CC-1/CC-3/CC-4 HELD, CC-2 FAILED (criterion defect; fenceshare CONVENTIONS_MATCH); probe Q1 disease (b) both classes (0.0458 / 0.0273); Q2 intensity LARGE (248.52 vs 4.0). Q4 constant-intensity diagnostic GRADED Dec 10: vehicles — channel causally implicated (muted shares 0.575 primary / 0.775 zero vs Q1 live 0.0458, no training); pedestrians — channel not the veil on the primary arm (0.0455), partial on zero (0.103); pedestrian constraint stays returns/placement (lever 2) | bib-sim-probe-20-build-note.md |
| 21 | Transfer learning / LP-FT | Graded — Arm 8 entire; Runs 0–6 plus Lane 1B/2 graded | reaudit-dec4.md |
| 22 | Domain adaptation / self-training | Graded — the Lane 2 ST3D triplet gate ran and closed Dec 4 | reaudit-dec4.md |
| 23 | Domain generalisation | Graded — desk-run end-to-end on the real grade tables; the registered cheapest test landed | reaudit-dec4.md; bib-domain-generalisation-23/dg23_summary.json |
| 24 | Self-supervised pretraining | Graded — pretraining artefact SHA-pinned and seat-verified; the downstream SSL S3 ran and graded closed: a comprehensive negative | reaudit-dec4.md; pc-queue-leg-grades-dec7/s3-summary.json |
| 25 | Foundation models / open-vocab | Graded — the foundation-teacher run on CADC ran and closed; its transfer verdict was FAIL, and the FAIL stands | reaudit-dec4.md |
| 26 | Knowledge distillation | Built, not yet run — built Dec 10, awaiting seat run; package grade (b): student arms + teacher machinery built against the design of record (P26-1..3 / K26-1..3 verbatim); configs hash-pinned from OpenPCDet; teacher checkpoint is an open input (the runner downloads it at the seat, census records its sha256); K26-1 not pre-judged, passes or fires at the seat (3050, ~5–12 GPU-hrs per design) | bib-distillation-26 build note (showpiece-staging/map-builds/bib-distillation-26/) |
| 27 | Pseudo-labelling | Graded — Lane 1B (pool 9,228) and Lane 2 ran and closed with grades | reaudit-dec4.md |
| 28 | Few-shot adaptation | Graded — Arm 8 run on few-shot subsets | reaudit-dec4.md |
| 29 | Curriculum learning | Designed, not yet built — K29-1 fired when its host (the Lane 2 dial round) was killed before training; C29-P1…P3 never measured; re-hosted on Cycle 2, the binding learning comparison still owed | 29-status-read-dec6.md |
| 30 | Mixture of experts | Graded — leg 9 close-out: P30-1 MISSED (Gate-O gain −0.88 pts vs the +2..+6 band), P30-3 HELD (gate accuracy 0.85), K30-1 FIRED; the study ends at its designed stop, K30-1_CEILING_ABSENT | moe30-leg9-closeout-dec9.md |
| 31 | Uncertainty estimation | Graded — clean negative, grade (a), line closed: U31-P1/P3 MISSED, P2 HELD, K-U31-1 FIRED (head disagreement does not beat the raw score) | 2026-12-06.md |
| 32 | Confidence calibration | Graded — grade (a): fitted T = 0.75; CHECK ECE 0.1022 → 0.0535; CAL-P1/P2 HELD, P3/P4/P5 MISSED, misses standing | calibration-grade-dec4.md |
| 33 | Conformal prediction | Graded — V1: CF33-P1 MISSED (coverage 0.9691 vs the 0.85–0.95 band; the marginal guarantee itself held), P2/P3 HELD; V2 graded Dec 6 and the line closed | al44-cf33-grades-dec5.md; cf33-v2-report-dec5.md |
| 34 | Selective prediction / abstention | Designed, not yet built — design draft filed Dec 5; never run (a behaviour-level form exists via Arm 7 only) | reaudit-dec4.md |
| 35 | Multi-sensor fusion (Camera Half) | Graded — camera half: P35C-1 MISSED (0.9736 vs 0.98), P35C-2 MISSED (0.1889 vs ≥0.30), P35C-3 HELD (38.65%, 1,797/4,649); blind-set second witness held | grade record Dec 13 |
| 36 | Diverse redundancy / voting | Designed, not yet built — practised as the programme's own checking discipline; never a runtime run, by the register's own seat | reaudit-dec4.md |
| 37 | Runtime distribution monitoring | Graded — strict pass, Dec 6, grade (a): train-reference mode, 4,323 train frames / 47 drives validated; RM37-P1…P5 all true, K1/K2 not fired; alarm fires on exactly one date, 2018_03_07 (MMD² 0.2173), the collapsed-recall date. Line closed as a held result | rm37-strict-grade-dec6.md; rm37_strict_summary.json + rm37_summary.json + runtime-monitoring-37-run-20261206-182236.log |
| 38 | Scenario-based testing / safety cases | Graded — Dec 9, grade (a): kill fired on five buckets (low-visibility Car 0.0661 / Ped 0.0170; far-range Ped 0.0000); night/animal/dark-vehicle buckets UNPOPULATED, printed with reasons | scenario38-grade-dec9.md |
| 39 | Accelerated evaluation / importance sampling | Graded — Dec 9, grade (a): sampled a third of the frames (438/1,324) and recovered the full-set grade inside every band (Car recall error 0.0179, Ped 0.0003) | accel39-grade-dec9.md |
| 40 | Falsification / adversarial search | Ran in part — grade not established: the Spec B fixture run passed and the seat evidence stage completed (evidence table + summary on file), but the Dec 5 "machinery ran end to end" verdict for the PC run was retracted Dec 6 (a runner defect — no Python stage ever ran); no filed grade of the P40 prediction verdicts on real data was found | falsification-40-evidence-diagnosis-dec6.md; pc-queue-leg-grades-dec7/falsification40_summary-ced136c7.json |
| 41 | Coverage-guided / metamorphic testing | Graded — all five predictions HELD (P4 Spearman 1.0). Seam on the record: the relations ran against the included reference grader, not the real grader's matching code (verified present and compiling; the seam was never crossed) | 2026-12-07.md (grade of Dec 6, from mt41_summary.json) |
| 42 | Stratified grading / frozen splits | Graded — Dec 9, grade (a): leakage audit clean (75 drives, 0 duplicates); stability mostly held with one miss standing — Car precision 0.3304 val vs 0.4165 test, so that precision is quoted with its split named from here on | stratified42-grade-dec9.md |
| 43 | Reliability demonstration statistics | Exercised within graded runs — no standalone grade: derived and applied in the nines file; no discrete run grade exists | reaudit-dec4.md |
| 44 | Active learning | Graded — P3 HELD (top-50 mean novelty 5.16× the census mean), P2 MISSED on the priced re-run (0.10 vs the ≥0.40 bar), P1 UNPRICED under CR-AL44-4; the machine path is closed — a human oracle pass on the review packet is a separate item | al44-cf33-grades-dec5.md |
| 45 | Continual / lifelong learning | Designed, not yet built — design draft only; present so far only as S3's failure mode | reaudit-dec4.md |
| 46 | Human-in-the-loop verification | Exercised within graded runs — no standalone grade: it is the programme's grading layer itself; not a discrete graded run | reaudit-dec4.md |
| 47 | Fleet data engines / shadow mode | Designed, not yet built — design draft only (the one-truck form); never run | reaudit-dec4.md |
| 48 | Risk priors / context maps | Graded — Arm 7 entire; the v2 grade landed | pc-queue-leg-grades-dec7/riskmap-grade.json |
| 49 | Behavioural / ecological priors | Graded — Dec 14, 2026: P49-3 HELD, P49-2 MISSED, P49-1 ungradeable (FAILED: NO_FREEZE_SEGMENT_ON_SEED); freeze redesign and further testing continue openly | grade record Dec 14 |
| 50 | Part-based / deformable models | Designed, not yet built — verification features assigned in Arm 5; never built, never run | reaudit-dec4.md |

Arm 6 (Tone & Material) is not a numbered method and has no row, and is not counted in the 36 Graded: it is #30's gating input, graded Dec 5 (TM-P1/P3 HELD, TM-P2 MISSED, TM-P4/P5 ungradeable with K-TM-3 fired).

## Study 20 — the intensity channel (sim-to-real)

A frozen real-data detector, pointed at simulated winter scenes,
almost never fires on the actors placed in them. Study 20 isolates
why: the LiDAR intensity channel. CADC's measured intensities sit
near zero (in-box median 4.0); the simulator's sit near full scale
(248.5). Three graded legs follow — a causal diagnostic (Q4), a
retrain with the channel dropped (xyz-only), and the decode edge
below, where the same threshold behaviour is visible on real data.

![Winter decode edge](bib-winter-decode-legend-dec10.gif)

*One CADC winter frame at a time: the detector's boxes split at its
own bar — orange-red where it stands behind a detection (score
≥ 0.30), faint blue-grey where it half-sees (0.10–0.30); the points
are LiDAR returns coloured by measured intensity.
Per-frame counts are printed on the image: detections above the bar
against those below it, frame by frame.
The faint band is where this programme's edge cases live — objects
present in the data that a single-frame threshold discards.*

![Q4 intensity diagnostic](bib20-q4-intensity-bars.png)

*With the live channel, the frozen base's coincident share on placed
sim actors is 0.0458 (vehicles) and 0.0273 (pedestrians). Muting the
channel to the CADC pooled mean lifts vehicles to 0.575 and zeroing
it to 0.775 — past the registered 0.30 bar — while pedestrians stay
at 0.0455 and 0.103.
For vehicles the intensity channel is causally implicated in the
sim-to-real gap; for pedestrians it is not the binding constraint —
returns and placement are.
Source: study 20 build note, Q4 diagnostic, seat run 20261210-084822
(60 labelled sim frames, Q1 matcher at the 0.30 floor).*

Statistics layer (Dec 16, 2026, computed from the record's own
denominators): Paired ablation on identical actor placements: vehicle coincident share 22/480 live → 276/480 muted → 372/480 zeroed; Wilson 95% intervals non-overlapping, Cohen's h 1.29–1.72; leakage audit 75 drives, zero duplicates.
Detail: vehicles 22/480 live (Wilson 95% interval
0.030–0.068), 276/480 muted (0.530–0.618), 372/480 zeroed
(0.736–0.810) — intervals non-overlapping, Cohen's h 1.29–1.72.
Pedestrians 9/330 → 15/330 muted (intervals overlapping, h = 0.10)
and 34/330 zeroed — the asymmetry quantified. Grey-cat suppression
13/13 in its case series (exact interval 0.753–1.000; the claim
stays "13 of 13 in this case"). Study 35 camera recovery
1,797/4,649 = 38.65% (interval 37.3–40.1%). Fence: the same
actors/boxes repeat across arms and cluster by frame/drive, so
these intervals are a descriptive uncertainty floor, not an
independent-sample test; paired McNemar / cluster bootstrap by
frame or drive, on per-box outcomes, is the formal upgrade.
Comparison families are declared before testing (intensity family:
4 comparisons, Bonferroni α = 0.0125 if p-values are computed).

![xyz-only retrain, registered bands](bib20-xyzonly-bands.png)

*The xyz-only retrain — intensity channel dropped, everything else
held — graded against its registered bands on the 1,324-frame CADC
val partition: Car recall −9.90 points against [−6, +1], pedestrian
recall −16.03 against [−4, +2], pedestrian precision drop 12.99
against a 5-point maximum.
All three predictions missed, and the misses stand: dropping the
channel damages the detector on real data even as it repairs sim
matching (vehicle coincident share 0.5625 against the 0.0458 Q1
baseline).
Source: xyz-only grade of Dec 11, 2026, computed from the seat run's
own summaries and independently recomputed.*

## Where the graded work sits against published work

A literature sweep across the graded studies (December 2026) set each result against the published work on the same problem. Five findings carry the programme's position:

**#20 — the intensity channel, and one divergence.** The diagnosis agrees with the published record: CARLA's simulated LiDAR intensity is a function of distance only, carrying no material or surface information, and controlled ablations elsewhere (ParisLuco3D) show that removing the intensity channel raises cross-dataset performance for every detector tested — the channel is a source of overfitting across domains. One divergence stands. In the published constant-intensity experiment (Iglesias et al., VISAPP 2024), a PointPillars detector barely moved when every intensity value was replaced by a constant. Here, on a winter-trained base with a far larger channel mismatch (in-box intensity medians: simulated 248.5 vs real 4.0), muting the channel moved the coincident vehicle share from 0.0458 to 0.575, and zeroing it to 0.775. For pedestrians the same test gives the opposite answer — muted 0.0455, zeroed 0.103, against the live 0.0458 — so for pedestrians the channel is not the veil; the binding constraint is returns and placement. That asymmetry is why the family's redesign works both levers at once: the channel dropped (xyz-only) on one arm, placement on the other.

**#37 — a monitor that caught a harmful shift, not just a shift.** The published drift literature separates detecting a distribution shift from judging whether it is harmful, and most validations use synthetic perturbations. This programme's monitor fired on exactly one date in the record — 2018_03_07 — and that date is the independently measured recall collapse. Detection and harm coincide in a single alarm, with no fire on any other date.

**#21 — the core recipe is a published method.** The linear-probe-then-fine-tune staging that carries this programme's positive transfer is LP-FT (Kumar et al., ICLR 2022), whose result is that the staging beats plain fine-tuning out-of-distribution because fine-tuning from an unprobed head distorts the pretrained features the probe preserves. The agreement here is in the staging principle and its direction; the published evidence is image classification under distribution shift, not LiDAR detection.

**#32 — calibration in the opposite direction.** Temperature scaling halved the check-split calibration error (ECE 0.1022 → 0.0535), consistent with the published one-parameter fix working on a detector. The fitted temperature, T = 0.75, is below 1 — sharpening, not softening — which reads as an under-confident detector, the opposite miscalibration direction from the overconfident networks of the canonical result (Guo et al., ICML 2017).

**#33 — the guarantee held; the tightness missed.** Split conformal prediction guarantees marginal coverage of at least the target level, distribution-free. The study's coverage came in at 0.9691 against a registered band of 0.85–0.95: over-coverage, not a broken guarantee — the method paid for its guarantee with conservativeness, and the registered band priced that cost. The miss stands against the band, not against the theory.

For #48 (risk priors), the literature comparison is not yet made: the two on-point sources identified in the sweep could not be opened and verified during it, so no comparison is printed here rather than an unverified one. The study's own grade stands on its file.

## Future work

The programme continues past the fifty. The candidate builds below come from the literature sweep: published levers that fit this programme's detector and data, each attached to the study it extends, ranked by value and fit against cost. Expected directions are the literature's, not promises.

1. **Per-class conditioned intensity assignment for the sim dose** — extends #20 (the V3 lever). Per-surface intensity assignment (I = I₀·cosθ·R(material)) implemented with the programme's existing CARLA boxes, in place of the spent pooled-remap lever.
2. **Intensity randomisation during LP-FT** — extends #17 and #20. Random scaling and shift, with occasional constant or zero intensity per frame, so fine-tuning teaches channel invariance while the channel stays available on real data.
3. **Penetrated-point verifier** — extends #4. A geometric false-positive rule (a box with points behind it is a false positive) aimed at the failure #4 actually had: recall cost, not false-positive removal.
4. **IoU-quality gate for pseudo-labels** — extends #27 and #22. Pseudo-labels filtered on predicted 3D IoU, objectness, and class probability with category-aware thresholds, inside a teacher–student loop; the published gains are contingent on the gate.
5. **Density-resampling augmentation (PDDA)** — extends #23. A density-resampling augmentation aimed at point-density shift, against the cross-date Car recall spread of 0.3987 measured here.
6. **Conformal Risk Control tightening** — extends #33. Replace plain split conformal with risk-control and two-step conformal boxes to buy back the tightness the 0.9691 over-coverage paid away.
7. **Geometry-first open-vocabulary scaffold** — extends #25. Foundation-model proposals lifted, geometrically verified, and propagated, instead of the raw teacher transfer that failed here.
8. **LiDAR-MIMO uncertainty heads** — extends #31. Multi-head uncertainty at single-model cost, reframing #31's answered question (disagreement does not beat the raw score) into an untested one (comparable uncertainty, cheaper).
9. **Free-space differencing with conservative known-free gating** — extends #5. Incremental free-space estimation with the false-positive flood controlled by conservative gating.
10. **Disjoint-domain experts** — extends #30, as a new question only. Experts trained on disjoint sub-domains (visibility bands, range bands) rather than same-domain replicas — the headroom condition #30's close-out found absent.

Two sequels are recorded but not ranked: self-training in the sim-to-real direction becomes structurally possible only after the intensity channel is neutralised, so it follows builds 1–2 rather than running beside them; and physics-based or learned LiDAR simulation is a strategic direction at high cost, not a next build.
