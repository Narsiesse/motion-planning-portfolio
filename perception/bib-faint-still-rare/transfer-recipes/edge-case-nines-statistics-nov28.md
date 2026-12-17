# The Rule of Nines — what a nines claim actually requires, and what our evidence can honestly carry

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Date: Nov 28, 2026. Project: Faint, Still, Rare (BIB), Arm 8 supporting research.
Question put by the director: research what qualifies for a "rule of nines" claim — he believed NHTSA states what you need for a nine — and work out how an accuracy-style claim could ever be stated for the gray-cat case, given that accuracy is a comparison against truth and a nines claim is a rate claim about the world.

**Fence, kept intact throughout:** we are NOT claiming to solve not hitting gray cats at night. This file is the honest arithmetic of what a claim would cost and what our current evidence buys. Nothing below upgrades any BIB claim.

---

## 1. The term: "nines" is an idiom, not a standard

**Definition.** A reliability of 99.9% is "three nines," 99.99% is "four nines," and so on: the count of 9s after the decimal point in the success probability. Equivalently, *k* nines means a failure probability below 10^−k **per trial** — and the phrase is meaningless until the trial is named (per mile? per trip? per frame? per encounter?). The idiom comes from IT/telecom availability ("five nines" = 99.999% uptime), where the trial is time.

**Tesla usage.** The CEO, Tesla Q2 2020 earnings call (July 2020): after basic functionality, "then it will be a long march of nines, essentially. How many nines of reliability are okay? So it's definitely way better than human, but how much better than human does it need to be? That's actually going to be the real work. There's just a massive amount of work with each kind of order of magnitude of reliability." Andrej Karpathy (former Tesla AI director, 2025 podcast, as reported by Electrek): "it's a march of nines and every single nine is a constant amount of work… when you get a demo and something works 90% of the time, that's just the first nine, and then you need the second nine, and third nine, fourth nine, fifth nine…"

**Does any standard body define nines for driving automation? No.** No SAE, ISO, UL, or federal instrument defines a "nines" requirement for an ADS. The one genuine regulatory nines-style number in transport lives in **aviation**: catastrophic failure conditions must be "extremely improbable," quantified as a probability on the order of ≤ 10^−9 per flight hour (FAA AC 25.1309 / EASA AMC 25.1309). Road vehicles have no equivalent. (The director's own framing — Tesla climbing from 3 nines toward 15, wanting 20 — is an extrapolation of the idiom; Tesla publishes no such metric, and at 15–20 nines the trial definition does all the work. A per-frame nine and a per-trip nine differ by the number of frames in a trip.)

---

## 2. NHTSA: the belief, checked — there is no NHTSA nines requirement

The director's recollection was that NHTSA says what you need to have for a nine. Checked against NHTSA's actual instruments, that is **not** what NHTSA does. NHTSA publishes the *human baseline* and runs *crash surveillance*; it sets **no reliability threshold, no nines definition, and no pass/fail rate for an ADS**. What exists:

**(a) Human crash-rate baselines (descriptive statistics, not requirements).** NHTSA, *Traffic Safety Facts 2023* (DOT HS 813 738 / 813 743): "The fatality rate per 100 million vehicle miles traveled (VMT) was 1.26 in 2023" (40,901 fatalities; injury rate 75 per 100 million VMT). These are the numbers a claimant compares *against* — they are measurements of human drivers, not a bar an ADS must clear by any stated rule. (Kalra & Paddock's 2016 analysis used the then-current figure of 1.09 fatalities per 100 million miles.)

**(b) Standing General Order 2021-01 (issued June 29, 2021) — crash *reporting*, not a rate.** It requires manufacturers/operators of Level 2 ADAS and Level 3–5 ADS to report crashes where the system was engaged within 30 seconds before the crash — within one calendar day for crashes involving hospital-treated injury, a fatality, tow-away, air-bag deployment, or a vulnerable road user, with a 10-day update; other ADS crashes monthly. Per the Federal Register ICR notice, the reports are "basic information sufficient for NHTSA to identify those crashes warranting follow-up" — the order is a defect-surveillance instrument. It contains no reliability target and no minimum performance rate.

**(c) Voluntary Safety Self-Assessments — voluntary, unapproved, unthresholded.** NHTSA's *Automated Driving Systems 2.0: A Vision for Safety* (Sept 12, 2017) encourages entities to document 12 safety-design elements in a VSSA. The guidance is explicit that assessments are **not required**, **not subject to federal approval**, and carry **no numeric pass threshold** — entities need not even delay testing pending one.

**(d) The standards that do exist deliberately decline to name a number.** ANSI/UL 4600 (the AV safety-case standard) states in UL's own summary that it "does not define performance or pass/fail criteria for safety, nor does it cover road testing or acceptable risk levels" — the developer must argue an acceptable risk level in a safety case; the standard does not supply one. ISO 26262's hardest numeric target (ASIL D, PMHF < 10^−8/hour) governs *random hardware failures*, not perception performance. ISO 21448 (SOTIF) addresses performance limitations of the intended functionality and asks for validation targets, but prescribes no universal rate. **Conclusion: if someone claims "NHTSA requires X nines," that claim has no source. The honest sentence is: NHTSA measures the human rate and collects crash reports; the burden of saying how safe is safe enough — and proving it — sits with the claimant.**

---

## 3. The statistics: the sample-size price of a nine

### 3.1 Derivation (rule of three)

Model each trial (mile, frame, encounter) as an independent Bernoulli trial with unknown failure probability *p*. If we run *n* trials and observe **zero** failures, the probability of that happening is (1 − *p*)^n. A one-sided 95% confidence claim "*p* < *p*₀" is earned exactly when zero failures would have been unlikely (≤ 5%) if *p* were really *p*₀:

(1 − *p*₀)^n ≤ 0.05  →  n ≥ ln(0.05) / ln(1 − *p*₀) ≈ 2.996 / *p*₀ ≈ **3 / *p*₀** (the "rule of three").

### 3.2 The price table (zero failures observed, 95% one-sided confidence)

| Claim (failure rate below) | Reliability | Zero-failure trials required (exact) | Rule-of-three approx. |
|---|---|---|---|
| 10^−1 | 90% — one nine | 29 | 30 |
| 10^−2 | 99% — two nines | 299 | 300 |
| 10^−3 | 99.9% — three nines | 2,995 | 3,000 |
| 10^−4 | 99.99% — four nines | 29,956 | 30,000 |
| 10^−5 | 99.999% — five nines | 299,572 | 300,000 |
| 10^−6 | 99.9999% — six nines | 2,995,731 | 3,000,000 |
| 10^−7 | 99.99999% — seven nines | 29,957,322 | 30,000,000 |

Each additional nine costs **ten times** the trials. This is the arithmetic underneath Karpathy's "every nine is a constant amount of work" — constant in *log* terms, brutal in raw counts. Note also what the table does NOT say: observing failures doesn't end the game, it just raises the required n further (the bound is then set by the upper confidence limit of the observed rate).

### 3.3 Kalra & Paddock (RAND, 2016) — the same arithmetic in miles

Kalra & Paddock, *Driving to Safety* (RAND RR-1478; Transp. Res. Part A 94:182–193) applied exactly this to the human fatality rate of 1.09 per 100 million miles (λ = 1.09 × 10^−8 per mile). Reproducing their headline with §3.1: n ≈ 2.996 / 1.09×10^−8 ≈ **274.8 million ≈ 275 million failure-free miles** to demonstrate, at 95% confidence, a fatality rate no worse than the human rate. Their further results: estimating the rate to within ~20% precision takes ~**8.8 billion miles**; demonstrating a rate 20% *better* than human with 95% confidence and 80% power takes ~**11 billion miles**. Their conclusion, and the field's: you cannot drive your way to a nines claim — road miles alone cannot carry it.

### 3.4 How the field honestly handles rare events without billions of miles

- **Accelerated evaluation / importance sampling** (Zhao, Lam, Peng et al., Univ. of Michigan, *IEEE Trans. Intell. Transp. Syst.* 18(3):595–607, 2017): model the disturbance (e.g., other vehicles' cut-in behaviour) from naturalistic data, deliberately skew the test distribution toward the dangerous tail, run the tests, then mathematically un-skew the results to recover real-world rates. Achieved acceleration 2,000–20,000× for lane-change conflicts ("driving for 1,000 miles will expose the AV with challenging scenarios that will take about 2 to 20 million miles of real-world driving to encounter"). **Price of admission: a validated statistical model of how often the real world produces the event.** The method prices rare events; it does not create exposure data where none exists.
- **Scenario-based validation** (the SOTIF/ISO 21448 posture): enumerate the scenario space, test the known-unsafe and probe the unknown-unsafe regions, argue coverage of the space rather than raw mileage.
- **Safety case** (UL 4600 posture): assemble claims + argument + heterogeneous evidence (simulation, closed-course, component benchmarks, limited road data) into an auditable case, with the acceptable-risk level argued explicitly rather than read off a regulation.
- **Component-level measurement against labelled ground truth** — the rung BIB actually stands on: recall/precision against human-labelled annotations on a frozen test set is a true accuracy measurement (comparison against measured truth) with ordinary binomial confidence intervals, and it is the standard way perception performance is honestly reported. It measures the *detector on this corpus*; it does not by itself measure a *real-world rate*.

---

## 4. Applied to BIB: what our animal evidence buys, exactly

**The evidence (Arms 1–2 record).** The entire CADC labelled corpus (75 drives, 7,000 frames) contains exactly **one** animal: one stationary roadside individual (drive 2019_02_27/0079), with LiDAR points in **26 frames**, of which **19 are graded frames**. Detector result: **0 hits in 19 graded frames** (0 candidates within 2.0 m in all 26 visible frames, at the ≥0.10 decode floor). Residual (height-above-ground) stream: signal present in **12 of 19** graded frames.

**Standing caveat (applies to everything below):** frames inside one encounter are not independent trials — same animal, same place, same night, same sensor pass. The frame-level bounds in (a) and (b) are therefore statements about *per-frame behaviour within this encounter*, and they are **optimistic** if read as encounter-level or world-level rates. The encounter-level sample size is n = 1.

### (a) The detector: 0 successes in 19 (and 26) trials

With 0 successes in n trials, the one-sided 95% upper confidence bound on the true per-frame detection probability p is p ≤ 1 − 0.05^(1/n):

- n = 19 graded frames: p ≤ 1 − 0.05^(1/19) = **0.146** (rule-of-three form: 3/19 ≈ 0.158).
- n = 26 visible frames: p ≤ 1 − 0.05^(1/26) = **0.109** (3/26 ≈ 0.115).

**Honest sentence:** "In the only animal encounter in the corpus, the detector never fired. The data are consistent with a true per-frame detection probability on such an encounter anywhere from 0 up to roughly 0.11–0.15 (95% one-sided bound); the observed rate is 0." Note the direction: zero hits does not prove the detector *always* misses — it bounds how good it could secretly be. It cannot be secretly good: a detector with even a 15% per-frame chance would have produced zero hits in 19 frames less than 5% of the time.

### (b) The residual stream: 12 of 19

Point estimate: 12/19 = **0.632**. Clopper–Pearson two-sided 95% confidence interval: **[0.384, 0.837]** (Wilson cross-check: [0.410, 0.809]). One-sided 95% lower bound: **0.418**.

**Honest sentence:** "Within this encounter, the residual stream carried signal in an estimated 63% of graded frames; with 95% confidence the true within-encounter presence rate is at least ~0.38–0.42 — i.e., the signal is present in a substantial fraction of frames, plausibly a majority." That is a real, defensible measurement — of one encounter.

### (c) Claims ledger

**Supported today (measured against CADC cuboid ground truth on the frozen test split — accuracy in the strict sense, a comparison against human-labelled truth):**
- Car / Pedestrian / Truck recall and precision for the detector of record on the frozen CADC test (Arm 1: Car recall 0.468 @ IoU 0.5, Pedestrian 0.100 @ 2.0 m, Car precision 0.450), and Persistence's measured lift on the same ground truth (Arm 2: Car 0.490 → 0.579, Pedestrian 0.100 → 0.216, at 2 frames' median latency). These rest on 1,353 test frames and thousands of labelled instances, so their intervals are narrow — this is why the headline numbers of Arms 1–2 are accuracy claims we can stand behind, fenced to *this corpus, this sensor, these conditions*.
- The two bounded animal statements in (a) and (b), fenced to *this encounter, per-frame*.

**Not supported today:**
- Any per-encounter animal detection rate (encounter n = 1).
- Any real-world rate — per mile, per night, per crossing. CADC is a recorded corpus, not exposure data; our record contains no denominator of animal encounters per mile driven, and no published animal-encounter exposure model exists to borrow (the same empty shelf Arms 1–2 already recorded: no animal study exists).
- **Any nines claim, of any size, for the animal case.** Priced from §3.2, read as *independent animal encounters with zero misses* at 95% confidence: one nine (miss rate < 10%) needs **29** encounters; two nines **299**; three **2,995**; six nines (the order of the human fatality rate per mile) **≈ 3.0 million**. Our total supply, in the largest labelled winter corpus we could obtain, is **1**. Even the cheapest nine is 29× all the animal evidence that exists in the dataset — before asking whether 29 encounters of *this* kind (one species, one posture, stationary, roadside) could stand in for gray cats crossing asphalt at night, which they could not.
- The accelerated-evaluation escape hatch (§3.4) is not currently open for the animal case: importance sampling needs a validated exposure model of animal encounters, and none exists in our record. Building the encounter evidence — more labelled animal encounters, and eventually an exposure model — *is* the climb. The nines framing survives as a map of the territory and a price list, not as a claim.

**Bottom line.** The director's instinct was right and the recollection was half right: accuracy is a comparison against truth, and where we have truth (CADC cuboids, frozen test) we already state accuracy and can defend it. A "nine" is a different species of claim — a bound on a real-world failure rate — and neither NHTSA nor any standard body hands out its definition; the claimant buys it with trials, at 3/p per nine, or argues it in a safety case from heterogeneous evidence. For the gray cat, today's honest position is: detector stream measured empty (bounded above at ~0.15 per frame), residual stream measured present (bounded below at ~0.4 per frame), one encounter deep — and the price of every further nine is now on paper, in §3.2 and §4(c), where any reviewer can check the arithmetic.

---

## Sources

- Tesla CEO "long march of nines," Tesla Q2 2020 earnings (July 2020), via CarsWithCords summary of the call: https://www.carswithcords.net/2020/07/tesla-and-long-march-of-nines-to-full.html
- Karpathy "march of nines" remarks, via Electrek (Oct 24, 2025): https://electrek.co/2025/10/24/former-tesla-self-driving-leaders-different-story-than-elon-musk/
- NHTSA, Traffic Safety Facts 2023 — State Traffic Data (DOT HS 813 743): fatality rate 1.26 per 100M VMT, 2023. https://crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/813743.pdf
- NHTSA Standing General Order 2021-01 (June 29, 2021) — requirements as summarised in the Federal Register ICR notice (OMB 2127-0754): https://www.regulations.gov/document/NHTSA-2021-0070-0001 and BLG client summary: https://www.blg.com/en/Blg/api/file/GetPDFToPrint?ItemID=%7B521FFCC5-DECC-4785-AE60-223C381ED46C%7D
- NHTSA, Automated Driving Systems 2.0: A Vision for Safety (Sept 2017) — VSSA voluntary, not subject to federal approval: via Crowell & Moring client alert: https://www.crowell.com/en/insights/client-alerts/dot-and-nhtsa-release-new-2-0-guidance-for-automated-vehicles
- UL 4600 scope — "does not cover performance criteria or define pass/fail criteria… does not set acceptable risk levels" (UL via OECD.AI catalogue and UL publication notice): https://oecd.ai/en/catalogue/tools/ansiul-4600-standard-for-safety-for-the-evaluation-of-autonomous-products
- Kalra, N. & Paddock, S.M., *Driving to Safety: How Many Miles of Driving Would It Take to Demonstrate Autonomous Vehicle Reliability?* RAND RR-1478 (2016): https://www.rand.org/content/dam/rand/pubs/research_reports/RR1400/RR1478/RAND_RR1478.pdf (275M / 8.8B / 11B mile figures as reported in the report and secondary summaries)
- Zhao, D. et al., "Accelerated Evaluation of Automated Vehicles Safety in Lane-Change Scenarios Based on Importance Sampling Techniques," *IEEE Trans. Intell. Transp. Syst.* 18(3):595–607 (2017): https://arxiv.org/pdf/1605.04965
- All BIB measurements: Arms 1–2 records (`files/edge-case-gap/`, `files/edge-case-persistence/` build notes §6). All confidence bounds in §3–§4 computed directly from the stated formulas (Clopper–Pearson via the beta distribution; rule-of-three exact form n = ln 0.05 / ln(1 − p)); each number in the tables can be re-derived from the formulas shown.
