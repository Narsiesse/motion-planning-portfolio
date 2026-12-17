# BIB Fence-Break — Lane 1B DESIGN NOTE: pedestrian-only teacher → LiDAR pseudo-labels → detector movement

**Date:** Dec 1, 2026. **Status: DESIGN ONLY.** Nothing in this note is a build. No run is authorised by this note; Lane 1B starts on his word, through the internal gates in §4, in the queue position stated in §5.

**Design lineage:** §R12.4 of `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` (the fence-break experiment) → Lane 1 (run, graded, closed Dec 1) → Lane 2 design note (`lidar-fencebreak-lane2/lane2-design-note.md`, shelved unrun Dec 1 under its own kill criterion K1) → **this note**. Lane 1B reuses Lane 2's lift machinery wholesale — the five lift steps, the calibration dependencies, the ST3D triplet gate, the Arm 8 LP/LP-FT training discipline are Lane 2 note §§1–2 and §3 unchanged. What changes is the requirement set, the dependency gate, and the prediction registrations. Where this note and the Lane 2 note differ, this note governs Lane 1B only; Lane 2 stays shelved exactly as its §5 left it.

**The question Lane 1B answers.** Lane 1 measured that a camera-trap teacher's **Pedestrian channel is alive on the road** while its vehicle channels are dead. Lane 1B asks the narrowed money question: can the teacher's `animal` + `person` flags alone — lifted into LiDAR 3D space as Pedestrian-class pseudo-labels on the train split only — measurably move the frozen-val Pedestrian number when the detector is trained under Arm 8 discipline with those pseudo-labels added?

**Banked framing (his, Nov 29–30):** Pedestrian and Cyclist are the animal's measurable stand-ins. The animal itself stays an n = 1 case study — candidate counts, never a rate, never a nine.

---

## 0 — Change record (read first)

**The Car requirement is DELETED in this design.** Lane 1's Step 0 mechanics gate required pooled Car recall ≥ 0.30 AND pooled Pedestrian recall ≥ 0.10 on val. The measured grade (Dec 1, grade (a), filed in the Lane 1 build note): **Car 0.0311 — MISSED; Pedestrian 0.1424 — HELD; Truck 0.0; mechanics verdict FAIL.** The gate fired, FB-P1 never ran, the frozen test was never touched, and Lane 2 was shelved under its K1. **All of that stands, untouched and un-revised.** Lane 1's verdict is a result, not a draft.

The deletion is a **requirement correction, made in a new design, before any Lane 1B run** — not a bar-drop on a graded run:

- The Car bar gated the mission on a class the LiDAR detector already sees (val Car recall is the detector's strong channel; the fence-break exists for the class it cannot see). A teacher sanity check on vehicles was a reasonable pre-registration for a *general* teacher; Lane 1's grade proved the teacher is not general, and the surviving question is pedestrian-only. Keeping a Car bar on the teacher in the successor design would gate the pedestrian question on a measurement already taken and already answered.
- No Lane 1 number is re-graded, re-interpreted, or rescued by this note. Lane 1B's bars (§3) grade quantities Lane 1 never measured, under IDs (FB1B-P…) registered here, in advance of any Lane 1B run.
- Some FB1B bars carry the same numbers as Lane 2's lapsed FB2 bars, because the machinery is inherited. They are **new registrations**, not revivals: Lane 2's FB2 predictions lapsed with that design per its §5, and nothing in this note counts as evidence for or against them.

**What does not change:** the `vehicle` stream stays **excluded** from teaching (Lane 2 §1 step 1: trap teaching contains no cars, and Car is the leakage control — feeding vehicle flags into training would contaminate the control). The teacher, weights, and operating point are Lane 1's: MegaDetectorV6 (weights SHA `daa6cd5d…e0667543e4`), confidence 0.2 reporting floor, zero-shot. SpeciesNet remains not-run (a naming second stage only; it plays no part in any grade here).

---

## 1 — The lift (inherited wholesale from the Lane 2 note)

Five steps, exactly as Lane 2 note §1 specifies — teach on **train-split cameras only** (47 drives / 4,323 frames, `animal` + `person` streams only) → project the frame's LiDAR points into each flagged camera via the CADC calibration (Lane 2 note §2: per-date `calib.zip` → `calib/extrinsics.yaml` fields `T_LIDAR_CAM00..07`, `calib/00..07.yaml` fields `camera_matrix.data`, `image_width`, `image_height`) → box-first association to Arm 1 residual clusters (centroid-in-box; no cluster, no pseudo-label) → write the pseudo-label (fitted 3D box; class by the stand-in mapping — teacher `person` → **Pedestrian**, teacher `animal` → **Pedestrian**; teacher confidence and full provenance carried) → ST3D triplet gate (≥ 0.5 accept · ≤ 0.2 reject · 0.2–0.5 ignore band, applied once, counts reported).

Training is Arm 8 discipline, as Lane 2 specified: from the Run 0 base, LP first at the frozen LR 0.0003, LP-FT one block deeper only if the LP step earns it, one dial per run, every decision on frozen val. The pseudo-label pool enters as additional Pedestrian-class positives on train frames, alongside the train split's real labels, unchanged.

**The one structural difference from Lane 2:** there is no external dependency gate. Lane 2 refused to start without Lane 1's Step 0 PASS + FB-P1 PASS; both are moot — Step 0 graded FAIL and FB-P1 never ran. Lane 1B's only gates are **internal**: the lift is graded against the train split's own real cuboids before any training spend (§3, FB1B-P1/P2/P3), and the kill criteria (§4) stop the lane at the lift if the pool is noise or dust. That grade costs no val touch and no test touch.

---

## 2 — The honest-bars rule (this design's registration discipline)

Lane 1's val run **measured** the teacher: Pedestrian recall **0.1424** at threshold 0.2, IoU 0.3, over 25,605 projected pairs on the 14 frozen-val drives (Car 0.0311 and Truck 0.0 alongside). That number is **context and motivation** for this design — it is why a pedestrian-only lane exists. It is **not** re-registered as a prediction anywhere below: a bar on an already-measured quantity would grade nothing.

Every FB1B bar grades a quantity **not yet measured by any run**: lift precision and lift recall on train (the teacher has never run on train cameras; the lift has never run anywhere), the accepted pool size on train, and the detector's frozen-val deltas after training with the pool (no detector has trained on these pseudo-labels). Where a bar's *derivation* cites a measured number, the citation is labelled as derivation, and the graded quantity is the unmeasured one.

---

## 3 — Pre-registered predictions (FB1B)

### 3.1 Lift-stage predictions (graded on train, against train's own real labels)

- **FB1B-P1 (lift precision, person stream).** Of accepted (≥ 0.5) `person`-stream pseudo-instances on train frames, **≥ 0.50** match a real train GT Pedestrian cuboid (centroid within 2.0 m). *Derivation (cited, not graded):* the accept band starts at 0.5 — 2.5× the teacher's 0.2 reporting floor — and every accepted instance must additionally be corroborated by a LiDAR residual cluster; the joint gate is strictly more demanding than the teacher's val-demonstrated loose-threshold floor (Pedestrian 0.1424 at 0.2, measured). The graded quantity — precision of the *lifted, gated* pool on train — has never been measured.
- **FB1B-P2 (lift recall, train).** Pseudo-label recall against train GT Pedestrian cuboids lands **no more than 0.05 below** the teacher's own 2D Pedestrian recall on the same train frames (the teach step's raw flags vs train GT, measured by the Lane 1B run itself — not pre-known). *Derivation:* the lift may lose a little to association (a real pedestrian whose points the ground filter ate leaves no cluster); it may not lose a lot — the residual stream carries Pedestrian presence in 0.874 of graded frames (Arm 1), so the cluster side's ceiling is high and a big drop would indict the association step, not the data.
- **FB1B-P3 (pool viability, train).** The accepted pool totals **≥ 500 instances**, of which the `animal` stream contributes **≥ 25**. *Derivation:* Lane 1's val run found 3,646 Pedestrian instances at ≥ 0.2 across 9,929 cuboid-bearing val images (~0.37/image); train carries up to 34,584 camera images, so the naive scaled flag count is ~12,700 before the ≥ 0.5 accept gate and cluster corroboration cut it — the bar sits at ~4% of that naive count, a heavy discount for both cuts. The animal sub-bar is one encounter's worth of teaching (≈ a 0.3 per-frame flag rate over one encounter's frames, the FB-P1 pricing); below it, the animal stream contributes less than a single encounter and the lane's animal route is decorative, whatever the person stream does. Neither count has ever been measured on train.

### 3.2 Detector-movement predictions (graded on frozen val)

- **FB1B-P4 (the movement bar).** After LP with the pseudo-label pool added (Arm 8 discipline, LR 0.0003), Pedestrian distance recall on frozen val **rises ≥ +0.02 over the Run 6 LP baseline of 0.2483** (i.e. ≥ 0.268), with the expected landing inside +0.00…+0.05. Cyclist val delta is reported alongside, no bar set (the teacher has no cyclist stream; Cyclist is the stand-in pair's silent half). *Derivation (cited, not graded):* §R12.4's anchor — Run 0's base-swap Pedestrian +0.144 as the local borrowed-representation scale — discounted ~7× for pseudo-label noise; the band's top mirrors §R12.4 FB-P4's fork (a move above +0.05 reads as generic data volume, not class geometry).
- **FB1B-P5 (no-harm control).** Car IoU recall delta vs the same LP baseline lands **within ±0.02**. **This is a control measurement on the trained detector, not a requirement on the teacher.** No bar in this design asks the teacher anything about cars — the teacher's Car channel was measured dead (0.0311) and is not re-asked. The control exists because the *detector* trains with the pool: if the detector's Car number moves beyond the band, something other than pedestrian class geometry did it (leakage or noise) and the run is invalid as a measurement, regardless of FB1B-P4 (§4, FB1B-K3). *Derivation:* §R12.4's FB-P2 band, applied at the val grade.
- **FB1B-P6 (price bound).** At matched Car recall, Car precision drops **≤ 0.05** vs the LP baseline. *Derivation (cited, not graded):* §R12.4's FB-P5, anchored on Arm 2's measured price (precision 0.450 → 0.232 paid for a recall lift): the fence-break must not pay persistence-scale prices; if it does, the pseudo-labels are noise-shaped.

### 3.3 What grades where — and what never grades

FB1B-P1 / P2 / P3 grade on **train**. FB1B-P4 / P5 / P6 grade on **frozen val**. **No FB1B prediction touches the frozen test.** §R12.4's FB-P3 (an animal candidate within 2.0 m on the test encounter) is **not carried into this design**: Lane 1B produces no test-touching configuration and requests no headline touch. If a future design ever proposes one, it is a new note, new bars, and his word — nothing here pre-authorises it.

---

## 4 — Kill criteria (stated in advance)

- **FB1B-K1 — Lift precision floor.** FB1B-P1 measures **< 0.25** (half its bar) on train: the pseudo-labels are noise-shaped at the source. Stop after the lift, **no training run**; the finding is the association wall, measured at the lift instead of after a training spend.
- **FB1B-K2 — Pool-size floor.** Total accepted pool **< 100 instances**: below any diet that has measurably moved this detector (Arm 8's smallest effective diet was a 437-frame subset; a sub-100-instance pool is an order below that scale). Close without training. (Between 100 and FB1B-P3's 500, the prediction grades MISSED and the lane's continuation is his call on the recorded numbers — no automatic proceed, no automatic kill.)
- **FB1B-K3 — Control break invalidates.** FB1B-P5 lands outside ±0.02 at the val grade: the run is invalid as a measurement, whatever FB1B-P4 says. Lane 1B closes; the movement is recorded as leakage/noise, not as a result.
- **FB1B-K4 — No movement at full price.** FB1B-P4 misses **and** FB1B-P6's price bound breaks at the val grade: Lane 1B closes as the val-scale FENCE REAL pattern. (FB1B-P4 missing with price intact is a plain negative — recorded, lane closes, no second dial without a new design note and his word.)
- **FB1B-K5 — Time-box / queue discipline.** Lane 1B sits **behind the twin and the capstone chain** in the build queue and **does not displace packaging Dec 2–4**. No stage of Lane 1B launches unless it can reach its checkpoint inside its window without touching the packaging block; if the window isn't there, the lane defers **whole** — no partial starts, no stage left mid-flight across packaging. A deferral under this criterion is scheduling, not a grade, and is recorded as such.

Any kill that fires is a **finding, graded and filed** — never a bypass, never a quiet re-tune. One dial per run stands throughout; a killed lane reopens only under a new design note.

---

## 5 — Dependency and queue position

- **No dependency on Lane 1's test touch.** It never fired (the notebook refused on the FAIL grade; no `TEST_TOUCHED.json` exists) and it never fires under this design — Lane 1B contains no test stage at all.
- **No dependency on Lane 2.** Lane 2 remains shelved unrun; this note borrows its machinery as text, not its gate, its predictions, or its status.
- **Internal gates only:** lift grade (FB1B-P1/P2/P3, with FB1B-K1/K2) before any training spend; val grade (FB1B-P4/P5/P6, with FB1B-K3/K4) is the lane's final grade.
- **Queue:** behind the twin and the capstone chain; packaging Dec 2–4 is untouchable (FB1B-K5). Lane 1B starts on his word when its window opens.

---

## 6 — Data / compute estimate (machine time and his time, stated separately)

**Data.** Train split only: 47 drives / 4,323 frames (freeze manifest SHA `ebcf5ccb…`, verified before any run, Lane 1's discipline). Teacher input ≤ 34,584 camera images (4,323 frames × 8 cameras); the lift reads the same frames' LiDAR + the per-date `calib.zip` files. All data already on disk from the Lane 1 shuttle — **no downloads**.

**Seat: his RTX 3050** (the Lane 1 GPU pattern), for the teacher stage and the LP/LP-FT steps alike. **Pod spend: $0** — the pod is not in this lane unless he rules otherwise.

**Machine time (estimates, anchored):**
- Teacher over train cameras, on the RTX 3050: Lane 1's val stage (9,929 images) ran inside its 35–85 min estimate band ⇒ ~0.2–0.5 s/image ⇒ **~2–5 h** for 34,584 images, checkpointed per drive, resumable. (Desk CPU is not a candidate: Lane 1 measured 9.63 s/image there — ~92 h. Stated so it is never proposed.)
- Lift (projection + cluster association + pool gating) over 4,323 frames: CPU geometry of Arm 1 scale — **~1–2 h** on the PC, checkpointed per drive.
- LP training step (frozen features, LR 0.0003, Arm 8 recipe) on the 3050: **~1–3 h**; the LP-FT step, if earned, is a second block of the same order.
- **Total machine: roughly 4–10 h**, nearly all of it unattended and resumable.

**His time: ~30–45 minutes total** — launch the teacher stage, launch the lift, launch each training step, send back three small summaries (pool record, lift grade, val grade). Every stage is a pump: his part is the start, not the duration.

---

## 7 — Fences (standing, non-negotiable)

- **Frozen test untouched — entirely.** Lane 1B reads no test image, no test label, no test statistic at any stage. There is no test stage in this design (§3.3).
- **Pseudo-labels are never ground truth.** They are training data with provenance and confidence attached. No grade anywhere counts a pseudo-label as a real annotation. The lift's own quality is graded only against the train split's **real** cuboids.
- **Teaching enters train-side only** (freeze compliance, §R12.4): borrowed knowledge may change what the detector trains on; it may never change what the detector is graded against.
- **The animal stays n = 1.** One encounter, in the test split this design never touches. The `animal` stream's contribution is counted on train as pool composition (FB1B-P3) — a count of accepted pseudo-instances, never a detection rate, never a nine (the nines file's fence stands).

---

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
