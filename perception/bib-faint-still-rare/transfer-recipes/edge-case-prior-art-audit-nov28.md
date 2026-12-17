# Adversarial prior-art audit — is BIB first at the small-dark-animal cell? (Nov 28, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

**Charter.** The director refuses to believe he is "first" and ordered the search designed to prove he is not. This audit hunted for any PUBLIC, GRADED work occupying BIB's cell, and graded every real find against it. Verified = the page was read in this pass; mentions are labelled mentions; items already in our record (the Nov 27–28 harvests and §R10) are cited as record, not re-searched. An empty result is reported as *searched and not found*, never as proof of non-existence.

**The cell being defended (BIB's claim surface).** Small dark quadruped (cat / raccoon / skunk / small dog size class — the class is the collision geometry, not the species), at night, in winter, measured per-frame against human-labelled ground truth on a frozen public corpus (CADC, VLP-32C LiDAR), through the public pipeline, with the detector stream and the ground-residual stream graded separately. Our measured facts: detector 0 hits in 19 graded frames (0 candidates within 2 m in all 26 LiDAR-visible frames); residual signal present 12/19; the whole CADC corpus contains exactly one animal individual (26 animal labels total per the official CADC site; our Phase 0 census: one stationary roadside individual, 84 frames, 140 points total).

**Grades.** SAME CELL = would break the scoped claim · ADJACENT = real measured work differing in size class, sensor, season, setting, or protocol · MARKETING = assertion without measurement.

---

## 1. Vehicle perception on public AV corpora — the most dangerous hunting ground

### 1.1 PART — radar class-agnostic moving-object detection, nuScenes (arXiv:2609.02289, UESTC; page read in full)
The closest any public work comes to a graded "animal" number on an AV corpus. PART (radar-only transformer) reports **animal recall 0.9231** in its Table III diagnostic — and the same table shows several LiDAR/camera baselines at **0.0000 animal recall** despite ground-truth presence. The fences, all stated in the paper itself: (a) the benchmark **excludes animals from the standard nuScenes detection task** — this is a self-built diagnostic, not a leaderboard result; (b) because instances are scarce, the authors **pool the official train and validation splits** (no frozen test protocol); (c) the percentages are exact thirteenths (61.54% → 92.31% = 8/13 → 12/13), i.e. **13 eligible animal instances**; (d) the method ingests only returns with measurable radial motion (Doppler < 0.5 m/s discarded) and its conclusion states verbatim that **static objects remain outside its scope** — our animal is stationary, so it is invisible to this method by construction; (e) nuScenes is Boston/Singapore — no winter, no snow; (f) the output is a surface point + velocity, not a 3D box.
**Grade: ADJACENT.** It proves the animal class on AV corpora is gradeable in principle — and simultaneously documents why nobody grades it: the benchmark excludes it, the instance supply is 13, and the one high number belongs to a moving-only radar method on a non-winter corpus with pooled splits.

### 1.2 nuScenes OOD benchmark (arXiv:2404.15879; page read)
Treats **animal as an out-of-distribution class**: 37 animal instances in the validation set, against 80,004 cars. The field's own framing of the animal on its flagship corpus is "unknown object," not a detection class.
**Grade: ADJACENT** — and structural evidence (see §4.2): the corpus's animal supply is two orders of magnitude below a powerable rate.

### 1.3 CADC's Animal class — searched for any published grade; not found
The official CADC site lists **26 Animals** among 281,940 cars. Published CADC detection papers found in this pass (e.g., GIC-Net, TransResC 2024) grade **Car / Truck / Pedestrian only**; the CADC++ thesis (Waterloo) reproduces the taxonomy including Animal and reports no animal-class result. No published AP, recall, or per-frame grade for CADC's Animal class was found anywhere searched.
**Grade: searched-and-not-found.** The corpus's animal sat in public for six years, ungraded — until our Arms 1–2 graded the streams around it.

### 1.4 FLIR ADAS "dog" class — the thermal corpus's animal (ESANN 2021; arXiv:1909.13551; pages read)
FLIR ADAS carries the only animal class in a public driving-thermal corpus: **178 train + 12 validation dog annotations** (vs 36,642 train cars). The published record's behaviour is the finding: the ESANN 2021 YOLOv4 benchmark states verbatim that dogs "have very few annotations compared to the other classes, we choose not to use this label to train and evaluate the detector" — the class is deleted from the benchmark. The one per-class dog number that does appear in print (2019 fusion study, Table II) is **Dog AP = 0** for the thermal-trained model tested on night RGB. No night-split dog AP on thermal itself was found.
**Grade: ADJACENT** (dog ≈ our size class, thermal, night data exists) — and the strongest single exhibit for the data-poverty mechanism: the class is present, public, and *ungradeable at n=12 validation instances*, so the literature routes around it.

---

## 2. The Kämä line (Oulu) — our known nearest academic neighbour, measured

- **Master's thesis (2024, URN:NBN:fi:oulu-202406144521; abstract read):** CNN *image classification* on FLIR ONE Pro LT thermal images of **reindeer** (a large ungulate, ~100+ kg — a different size class from our cell by an order of magnitude). RQ2: average test accuracy **0.96** trained and tested on open Roboflow deer/human thermal material. RQ3: **0.80** when generalising to self-collected reindeer material. The task is classifying presented thermal images, not per-frame detection in a driving stream; no frozen public driving corpus; no LiDAR; winter is context (Lapland), not a graded split.
- **TKTP 2025 paper (CEUR Vol-4181; read):** same line, "0.998 at best" differentiating reindeer from pedestrians on the curated sets.
- **Follow-on (LUMI AI Factory pilot; read):** the group now runs a RAV4 with LiDAR + stereo + thermal and states an intention to publish parts of a dataset — **no graded animal results published as of this audit**. The follow-up direction is data collection, not a competing grade.
**Grade: ADJACENT.** Kämä is the measuring stick for thesis-scale honesty in this problem family, and his numbers are real — for a large animal, on thermal, as classification. Nothing in the line touches small quadrupeds, LiDAR, or a frozen winter corpus. BIB's claim does not need Kämä to be small; it needs the cell definitions kept separate, and they are.

---

## 3. Thermal/RGB deer detection literature — a real field, one size class up

| Work | What was measured | Number | Fences |
|---|---|---|---|
| Puppala et al. 2025 (arXiv:2509.18779, Clemson) | YOLOv8s on 12,000+ self-collected thermal **deer** images, Mars Hill NC; vehicle-mounted + V2X warning | 98.84% mAP, 95.96% recall; 88–92% "accuracy" in adverse weather field tests | Deer (large); custom dataset, own split (no frozen public corpus); preprint under review |
| Popek et al. 2023 (Electronics 12, 270) | YOLOv3 / Faster R-CNN / HOG-SVM on self-built thermal set, Cervidae + Suidae | mAP >90% (YOLOv3, IoU>50%), 87% F-RCNN, 40% HOG/SVM | Large game; ground-based wildlife observation framing, not a driving corpus |
| Munian et al. 2022 (Applied AI 36) | HOG+CNN on thermal images from a moving vehicle, San Antonio TX, wild deer on roadsides | ~91% correct detection | Deer; image-level detection accuracy, self-collected data |
| Zhou 2014 (U. Ottawa M.A.Sc. thesis) | Two-stage LBP-AdaBoost + HOG-SVM camera system for moose/elk/cow | ~85% of target animals detected | Large animals only, by design ("dangerous animals (e.g., moose, elk and cow)") |
| Chen et al. 2019 (IEEE Access) | **Roadside LiDAR** deer crossing: background filter + DBSCAN + random-forest classification, field test | Deer detected at ~30 m avg; per-range detection rates reported (77.7% in the 10–20 m band per the text) | Deer; fixed roadside sensor, not vehicle perception; no winter split |

**Grade: ADJACENT (all).** This is the honest answer to "surely someone has done animal detection": yes — a decade of it, for animals the size of deer and larger, mostly thermal, mostly on self-collected data with self-chosen splits. The size class is the fence every one of them shares, and it is the fence our cell is defined by.

---

## 4. Roadside infrastructure & deterrence — the adjacent field that did measure

- **WTI/MSU RADS reliability testbed (Lewistown MT; executive summary read):** nine commercial animal-detection systems from five manufacturers, graded against IR-camera ground truth on horses/llamas: false positives ≤1% for all systems; **false negatives 0–31%** across systems; intrusion-detection rates variable. Swiss results cited: up to 82% ungulate-collision reduction. Targets: "large animals (e.g., deer, elk, moose, or pronghorn)" — the field's own class definition excludes our size class at the sensor-physics level (break-beam / PIR / seismic presence).
- **Trapper's Point WY (Dai et al. 2009; read):** seismic + PIR system for large game: false negatives 0% (2007) to <20% (spring 2008), **false positives >95%**, no statistically significant crash reduction.
- **BCADS, Virginia (VTRC 19-R28, 2019; read):** buried-cable system, 11 months on a public road: detects deer "and sometimes smaller animals such as coyotes, with approximately 99% reliability"; **performed well under ~60 cm of snow** — the only winter-tested detection system found in this audit, and it is a buried cable sensing presence, not a perception stack classifying per-frame. ~80% of drivers braked/slowed on sign activation.
- **Schneider et al. 2026 (JSSS 15, 27):** delineator-post 60 GHz radar + IR arrays on German country roads; field measurements in wildlife parks: deer reliably detected to 30 m. Large animal, infrastructure, presence+range — no small-animal claim.
- **Virtual fence trials, Tasmania (Animals 2019; Animals 2024, 14, 1641; read):** deterrence, not detection — but included because it is the adjacent field's methodological mirror: vendor claims of 50–90% roadkill reduction were tested under crossover/MBACI designs (126 days, then 585 days, 222 pademelons) and **not confirmed** (point estimates 9–16%, not significant, with adequate power). Where this field grades rigorously, the marketing numbers are what die.
- **Railways (Springer, Railway Ecology ch. 17; Alstom/Flox 2026 trial reports; read):** Swedish work is deterrent-signal research on moose/roe deer/reindeer; the Alstom–Flox AI camera trial (moose, roe deer, fox, boar) publishes **no detection rates** — "high precision" is the whole quantitative record. Grade: MARKETING for the AI claims; the deterrent literature itself is ADJACENT (large ungulates, behavioural endpoints).

**Grade for the field: ADJACENT.** Road ecology built real, graded detection science — for presence of large animals at fixed points, reported in transport-agency grey literature. It never aimed at per-frame perception of small animals from a moving vehicle, and its sensor physics (a raccoon does not reliably break the beam, trip the geophone, or register on the cable the way a deer does) is one reason why.

---

## 5. The absorbers — where the measurable animal work actually went

- **Camera-trap ecology (MLWIC2, Tabak et al. 2020; DeepFaune New England 2025; read):** species classification incl. raccoon/skunk-sized taxa at **96.8–97% accuracy** — on 3M static trail-camera images. Small animals are a *solved-looking* problem exactly where the camera is stationary, the animal is centred and near, and the task is classification of a presented image. This is the strongest proof that the cell's emptiness is not about animals being unlearnable — it is about the driving version's data and geometry.
- **UAV thermal wildlife surveys (Ecological Informatics 2026, via ResearchGate record):** moose/deer from aerial thermal, mAP50 0.59–0.72 — aerial census, large animals.
- **Avian radar (MERLIN evaluations, Wildlife Society Bulletin 2016; read):** graded tracking of birds in flight (single large birds tracked <30% of observed time within 2 NM; flocks 40–80%) — a mature graded literature, for a different collision geometry entirely.
- **A.U.R.A. (UCF senior design, 2026; read):** underbody animal detection for stationary AVs — NIR cameras + YOLOv11, **91.7% mAP@50, 92.1% recall** for animals sheltering under a parked vehicle (motivated by the 2025 incident in which a robotaxi killed a cat sheltering beneath it). Small animals, a vehicle, a grade — but the geometry is the pre-drive underbody blind zone, custom data, no road/night/winter/LiDAR overlap. **Grade: ADJACENT**, and noted with respect: it is the only other vehicle-side small-animal grade found, and it exists because a specific failure became a news story — anecdote-driven, not benchmark-driven (see §6.5).

---

## 6. OEM shipped systems (from our record, Nov 27–28 — not re-searched)

BMW Night Vision (animal detection since 2013; published envelope only; the owner's manual prints "**Small animals are not detected**" and detection is disabled in residential areas), Mercedes Night View Assist Plus (animal detection 2013, no rates), Volvo Large Animal Detection (2016, large only by name and design, no rates), Zoox thermal fitment (no numbers), FLIR/VSI thermal-AEB tests (heated large targets, binary outcomes, sponsored), Tesla (CEO, Oct 3, 2026: "trying to solve" grey kittens — an admission, not a measurement; the v14 RL release-note line on small animals is a training claim with no published grade; NHTSA EA26002 open on low-visibility FSD collisions).
**Grade: MARKETING (all).** The industry ships animal detection and publishes no rate for it — and for small animals, the one OEM document that speaks plainly says the shipped system does not detect them at all.

---

## 7. Verdict

**The claim that survives this audit, in one sentence:** BIB is, to the limit of everything searched here, the first public, per-frame graded measurement of how a production-class detector and its discarded residual stream actually behave on the small-dark-quadruped cell — night, winter, LiDAR — through the public pipeline on a frozen public corpus, with the animal reported as the n=1 case study it honestly is rather than as a class rate.

**Claims that would be FALSE, and are not made:** "first to detect animals at night" (false — §3, a decade of deer work; §2, Kämä) · "first animal-detection research" (false — §§3–5) · "first to grade an animal class on an AV corpus" without the fences (false as stated — PART graded 13 moving nuScenes animals on radar, §1.1; the fences are what make ours a different, surviving claim) · any real-world detection rate, nines figure, or "solved" language for the animal (false per the nines file: encounter-level n = 1; the cheapest nine costs 29 independent encounters) · "nobody has worked on this" (false — the adjacent fields in §§4–5 are large; what is empty is this cell, not the topic).

**What the audit did to the claim:** it did not shrink it to nothing — it located its edges. Every candidate breaker differed on at least one load-bearing fence (size class, sensor, season, split discipline, or measurement itself), and the two nearest (Kämä; PART) differ on several at once.

---

## 8. Why the cell is publicly empty — structural explanation, evidence per reason

1. **Data poverty in the corpora themselves.** FLIR's dog class: 190 total annotations, 12 in validation — benchmark authors delete it in print (§1.4). nuScenes: animal excluded from the detection task; 37 val instances (§1.2); the one diagnostic that graded it had to pool train+val to reach 13 (§1.1). CADC: 26 animal labels, one individual (§1.3). WADS (22 classes) and STF (4 classes) carry no animal class at all (adverse-weather survey table, read). There is no public corpus in which a small-animal detection rate could be statistically powered — the raw material for a competing grade does not exist.
2. **Benchmark gravity.** Leaderboards define the field's objective function. nuScenes' 10-class task excludes animal, so no team optimises it and no paper reports it; CADC papers grade the three classes prior work graded (Car/Truck/Pedestrian). PART's authors had to invent a diagnostic and pool splits precisely because the benchmark structure offers no legitimate seat for the question.
3. **In-house and liability incentives.** OEMs ship animal detection and publish zero rates (§6); the one candid OEM document disclaims the small-animal case entirely. A measured small-animal miss rate is a liability exhibit and a headline; an unmeasured one is neither. Tesla's public animal record is a release-note training claim and an open regulatory file — assertion where measurement would be dangerous.
4. **No regulatory bar.** Per the nines file: NHTSA sets no detection-rate requirement for any class; SGO 2021-01 is crash surveillance, not a performance standard; UL 4600 sets no acceptable risk level. Nobody is required to measure this, so in public, nobody does.
5. **The measurable versions live elsewhere.** Where measurement did happen, it followed data and customers: roadside presence systems for large animals (agency-funded, grey literature, §4), camera-trap classification (3M-image corpora because traps are cheap and static, §5), deterrence trials (§4). The vehicle-perception version has no data flywheel — fleets do not label animals, the events are ~1 per corpus, and the one vehicle-side small-animal grade that exists (A.U.R.A.) was triggered by a news incident, not a benchmark.
6. **The physics of the cell.** A small dark quadruped at road distances returns a handful of LiDAR points (ours: 140 points across 26 frames, peak 14/frame) and a few dark pixels on dark ground; at standard BEV strides the representation washes it out (saddle S5). Our Arms 1–2 result — an empty detector stream with the signal surviving in the ground filter's waste — is what the cell does to the standard pipeline generally, not a local accident. Motivated teams hit the same wall and, per reasons 1–4, have no incentive to publish the zero.

**Bottom line for the director's disbelief:** he is right that he is not a special snowflake, and right that the work exists in-house — §6 is the shape of it. What the public record holds is deer-sized, thermal, self-split, or unmeasured. The small dark animal at night in winter, graded per-frame on a frozen public corpus, is empty in public not because nobody cares, but because the data, the benchmarks, the regulators, and the liability math all point away from it at once. BIB's contribution is standing in that cell with a tape measure. The claim stays fenced exactly as wide as this search — and this search tried to break it.

*Search log (this pass, Nov 28, 2026): Kämä thesis + CEUR paper + LUMI follow-on · RADS/WTI testbed · Trapper's Point · BCADS Virginia · Schneider delineator system 2026 · virtual-fence MBACI trials 2019/2024 · Swedish railway deterrents · Alstom/Flox trial · Puppala thermal deer 2025 · Popek thermal comparison 2023 · Munian HOG+CNN 2022 · Zhou Ottawa thesis 2014 · Chen roadside LiDAR deer 2019 · PART nuScenes radar (full text) · nuScenes OOD benchmark · CADC Animal class grades (not found) · CADC official class counts · FLIR ADAS dog-class treatment (ESANN 2021; 2019 fusion Table II) · WADS/STF class inventories (adverse-weather survey) · MLWIC2 · DeepFaune NE · UAV thermal ungulates · MERLIN avian radar evaluations · A.U.R.A. underbody · Sengan Indian roadway animals 2021 and YOLO-RTLite 2026 (road RGB animal classes, daytime, self-reported figures on custom data — ADJACENT, low-grade reporting; noted here so the record shows they were seen and weighed). Excluded as non-evidence: content-farm/synthetic-record material (e.g., Freederia) surfaced by one query and discarded on its own stated terms.*
