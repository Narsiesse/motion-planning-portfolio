# BIB Fence-Break — Lane 2 DESIGN NOTE: camera flags → LiDAR pseudo-labels → detector movement

**Date:** Dec 1, 2026. **Status: DESIGN ONLY.** Nothing in this note is a build. No run is authorised by this note; Lane 2 starts only through the dependency gate in §5, on his word.

**Design source:** `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` §R12.4 (the fence-break experiment), Lane 2 as written there. This note does not redesign §R12.4 — it specifies the lift §R12.4 names, pre-registers the lift-stage predictions §R12.4 does not carry (FB2-P1…FB2-P6 below), and states the kill criteria and cost in advance. §R12.4's own predictions (FB-P2…FB-P5) remain the headline-grade predictions and are carried in §3.3, not replaced.

**The question Lane 2 answers.** Lane 1 asks whether trap appearance crosses to the road camera. Lane 2 asks the money question: can that teaching **move the LiDAR detector** — do camera-space animal/person flags, lifted into LiDAR 3D space as pseudo-labels on the train split only, measurably move the frozen-val stand-in numbers (Pedestrian, with Cyclist reported) when the detector is trained under Arm 8 discipline with those pseudo-labels added?

**Banked framing (his, Nov 29–30):** Pedestrian and Cyclist are the animal's measurable stand-ins. The animal itself stays an n = 1 case study — candidate counts, never a rate, never a nine.

---

## 1 — The lift, in plain steps

The lift turns a 2D teacher box on a train-split camera image into a 3D pseudo-label in that frame's LiDAR space. Five steps, in order:

1. **Teach (train cameras only).** The Lane 1 teacher — MegaDetector-family, same weights, same standard operating point (confidence 0.2 reporting floor) — runs over CADC **train-split camera frames only**: 47 drives / 4,323 frames, up to 8 cameras per frame. No val image and no test image is read by this step, ever. Only the `animal` and `person` output streams are carried forward. The `vehicle` stream is **not** used: trap teaching contains no cars, and Car is the leakage control (§R12.4) — feeding vehicle flags into training would contaminate the control.
2. **Project the LiDAR content into the camera.** For each flagged image, the frame's LiDAR points are carried into that camera's frame with the CADC calibration (§2) — the same transform chain Lane 1 verified in the opposite direction (cuboids → image). Each point lands as a pixel + a depth.
3. **Associate clusters to boxes (box-first, per §R12.4).** The Arm 1 residual machinery (the ground-filter / height-above-ground cluster stream — the stream that already carries the signal: residual presence Car 0.813 · Pedestrian 0.874 · animal 12 of 19 graded frames) produces candidate clusters for the frame. A cluster is associated to a teacher box when the cluster's centroid, projected into the camera, falls **inside the box** (equivalently: the centroid lies inside the box's LiDAR-frame frustum). A flagged box with no associated cluster produces **no** pseudo-label — the LiDAR side must corroborate the camera side; that joint requirement is the false-positive filter, because the residual stream alone runs at 106.0 false clusters/frame (Arm 1) and a bare 2D flag alone is a cooked-camera guess.
4. **Write the pseudo-label.** An associated cluster becomes one pseudo-instance: a 3D box fitted to the cluster (centroid + cluster extents, ground-referenced), carrying (a) its **class** — the stand-in mapping: teacher `person` → **Pedestrian**, teacher `animal` → **Pedestrian** (there is no Animal class in the detector's head; the animal stream enters through its stand-in, per the banked framing); (b) its **confidence** — the teacher's box confidence, carried verbatim; (c) its provenance (drive, frame, camera, teacher class) so every pseudo-label can be audited back to the flag that made it.
5. **Gate the pool (ST3D triplet, adopted in §R12.4 from §R4 — no hand-tuned middle).** Teacher confidence **≥ 0.5 → accept** into the training pool; **≤ 0.2 → reject**; **0.2–0.5 → ignore band** (counted and reported, never trained on). The gate is applied exactly once, before any training run, and its counts are part of the build record.

**Then, training (Arm 8 discipline, per §R12.4):** from the Run 0 base (the nuScenes PointPillars base of record), LP first at the frozen LR 0.0003, then LP-FT one block deeper only if the LP step earns it — one dial per run, every decision on frozen val. The pseudo-label pool enters as additional Pedestrian-class positives on train frames, alongside the train split's real labels, unchanged.

**Validation of the lift itself (before any training):** the train split is labelled, so lift quality is measured **against the train split's own real cuboids** — pseudo-label precision and stand-in recall on train (FB2-P1, FB2-P2). This costs no test touch and no val touch; it is the cheapest honest grade the lift can get, and it gates the training spend (kill criteria K3/K4, §4).

---

## 2 — Calibration dependencies (named, real)

The lift stands or falls on CADC's per-date calibration — the same artefacts Lane 1's verified projection code reads (`fencebreak_lane1.py: load_calib`, drawcheck-verified visually Nov 30):

- **`<data_root>/<date>/calib.zip`** — one per CADC date; the build stops `CALIB_NOT_FOUND` if absent, same named-stop discipline as Lane 1.
  - **`calib/extrinsics.yaml`** → field **`T_LIDAR_CAM00` … `T_LIDAR_CAM07`** (4×4 each): the LiDAR→camera pose per camera. Lane 2 uses it in both directions — its rotation/translation carry LiDAR points into the camera frame for the containment test (step 2/3), exactly as Lane 1's `project_box` does (`pc = (p − t) @ R`, depth = camera-frame z).
  - **`calib/00.yaml` … `calib/07.yaml`** → fields **`camera_matrix.data`** (the 3×3 pinhole **K**), **`image_width`**, **`image_height`** (1280×1024): projection of the centroid into pixels and the in-image test.
- **Frame alignment:** annotation frame *i* ↔ image file *i* in every camera of the same drive (CADC's synchronised layout; spot-verified in Lane 1, re-verified by this build's own drawcheck-equivalent before the lift runs — a projected-cluster overlay on one train frame, read by eye).
- **Stated limits (carried from Lane 1):** lens distortion is ignored (CADC's coefficients are mild; the association test is a containment test, not a pixel-exact match — a centroid near a box edge is the known soft spot, and edge cases fall out through the confidence gate, not through silent inclusion). The cluster box is a fitted extent, not a surveyed cuboid — pseudo-label box noise is a named cost the training step must tolerate, and FB2-P5's price bound is where it shows up if it can't.

---

## 3 — Pre-registered predictions

### 3.1 Lift-stage predictions (new in this note; graded on train / frozen val — never on test)

- **FB2-P1 (lift precision, person stream).** Of accepted (≥ 0.5) `person`-stream pseudo-instances on train frames, **≥ 0.50** match a real train GT cuboid (Pedestrian class, centroid within 2.0 m). *Derivation:* the accept band starts at 0.5 — 2.5× the teacher's 0.2 reporting floor (§R12.4's ST3D gate) — and every accepted instance must additionally be corroborated by a LiDAR cluster (step 3); Lane 1's Step 0 bars (Car ≥ 0.30 / Pedestrian ≥ 0.10 at IoU 0.3, threshold 0.2) are the teacher's demonstrated road floor at the *loose* threshold, and the joint gate is strictly more demanding than either side alone.
- **FB2-P2 (lift recall, stand-ins).** Pseudo-label recall against train GT Pedestrian cuboids lands **no more than 0.05 below** the teacher's own 2D Pedestrian recall as measured by Lane 1 Step 0 on val. *Derivation:* the lift may lose a little to association (a real pedestrian whose points the ground filter ate leaves no cluster); it may not lose a lot — the residual stream carries Pedestrian presence in 0.874 of graded frames (Arm 1), so the cluster side's ceiling is high and a big drop would indict the association step, not the data.
- **FB2-P3 (the movement bar, frozen val).** After LP with the pseudo-label pool added (Arm 8 discipline, LR 0.0003), Pedestrian distance recall on frozen val **rises ≥ +0.02 over the Run 6 LP-baseline of 0.2483** (i.e. ≥ 0.268), with the expected landing inside +0.00…+0.05. Cyclist val delta is reported alongside, no bar set (the teacher has no cyclist stream; Cyclist is the stand-in pair's silent half). *Derivation:* §R12.4's anchor — Run 0's base-swap Pedestrian +0.144 as the local borrowed-representation scale — discounted ~7× for pseudo-label noise; the band's top mirrors §R12.4 FB-P4's fork (a move above +0.05 reads as generic night-data volume, not class geometry).
- **FB2-P4 (leakage control, frozen val).** Car IoU recall delta vs the same LP baseline lands **within ±0.02**. *Derivation:* §R12.4's FB-P2 band, applied at the val grade where Lane 2's decisions are made. A move beyond the band = leakage or noise; the run is invalid regardless of FB2-P3.
- **FB2-P5 (price bound, frozen val).** At matched Car recall, Car precision drops **≤ 0.05** vs the LP baseline. *Derivation:* §R12.4's FB-P5, anchored on Arm 2's measured price (precision 0.450 → 0.232 paid for a recall lift): the fence-break must not pay persistence-scale prices; if it does, the pseudo-labels are noise-shaped.
- **FB2-P6 (pool viability, animal stream).** Accepted `animal`-stream pseudo-instances across the 47 train drives number **≥ 25**. *Derivation:* a floor, stated as one: FB-P1's bar (≥ 8 flagged of 26 frames) prices one real encounter at roughly a 0.3 per-frame flag rate; 25 accepted instances ≈ one encounter's worth of teaching — below that, the animal stream contributes less than a single encounter and the lane's animal route is decorative, whatever the person stream does.

### 3.2 What grades where

FB2-P1 / FB2-P2 / FB2-P6 grade on **train** (lift quality, against train's own real labels). FB2-P3 / FB2-P4 / FB2-P5 grade on **frozen val** (detector movement, decisions per §R12.4). No FB2 prediction touches the frozen test.

### 3.3 The headline predictions (carried from §R12.4, unchanged)

If — and only if — the val grade earns it and he orders it, the single frozen-test headline touch grades §R12.4's predictions under that section's protocol (combined with Lane 1's Step 1, once, ever): **FB-P2** (Car/Pedestrian/Truck deltas within ±0.02 vs the LP baseline), **FB-P3 — the fence-break criterion** (≥ 1 candidate within 2.0 m of the animal in the 26 visible frames, from the standing 0), **FB-P4** (Pedestrian delta −0.01…+0.03), **FB-P5** (Car precision drop ≤ 0.05 at matched recall). Lane 2's build does not run that touch itself; it produces the configuration that the headline would grade.

---

## 4 — Kill criteria (stated in advance)

- **K1 — FB-P1 fails.** Lane 2's animal route is dead before it starts (§R12.4, verbatim). Lane 2 does not run. See §5 for this design's disposition.
- **K2 — Lane 1 Step 0 mechanics FAIL.** A teacher that finds nothing sane on val is a broken pipeline, not a fence. Lane 2 does not run on a broken pipeline.
- **K3 — Lift precision collapses.** FB2-P1 measures **< 0.25** (half its bar) on train: the pseudo-labels are noise-shaped at the source. Stop after the lift, **no training run**; the finding is the PARTIAL outcome's association wall, measured at the lift instead of after a training spend.
- **K4 — Pool too thin.** Total accepted pool (both streams) **< 100 instances**: below any diet that has measurably moved this detector (Arm 8's smallest effective diet was a 437-frame subset; a sub-100-instance pool is an order below that scale). Close without training.
- **K5 — Control breaks at the val grade.** FB2-P4 lands outside ±0.02: the run is invalid as a measurement, whatever FB2-P3 says. Lane 2 closes; the movement is recorded as leakage/noise, not as a result.
- **K6 — No movement at full price.** FB2-P3 misses **and** FB2-P5's price bound breaks at the val grade: Lane 2 closes as the val-scale FENCE REAL pattern. (FB2-P3 missing with price intact is a plain negative — recorded, lane closes, no second dial without a new design note and his word.)

Any kill that fires is a **finding, graded and filed** — never a bypass, never a quiet re-tune. One dial per run stands throughout; a killed lane reopens only under a new design note.

---

## 5 — The dependency gate

**Lane 2 does not run unless Lane 1 passes both of its steps:** Step 0 mechanics PASS (pooled Car recall ≥ 0.30 AND pooled Pedestrian recall ≥ 0.10 on val, Lane 1's pre-stated bars) **and** FB-P1 PASS (teacher flags animal presence in ≥ 8 of the 26 visible frames of 2019_02_27/0079). Both grades come from Lane 1's own summaries; Lane 2's build refuses to start without them on file, the same guard style as Lane 1's test-touch guard.

**If FB-P1 fails:** per §R12.4, the experiment stops at Lane 1 — cheaply, by design. This note is then **shelved unrun, kept as the record of the intended build** (not deleted, not quietly repurposed). The PARTIAL outcome is void (PARTIAL requires FB-P1 to hold). BIB's road line stays where §R12.4's FENCE REAL outcome puts it: residual + sequence (Arms 1–3, Arm 9 Seat 1); the trap pool's remaining value is taxonomy and priors. Nothing in this note — no prediction, no estimate — is re-graded or re-used as evidence of anything; the FB2 predictions lapse with the design.

**If Step 0 fails:** FB-P1 never grades, the gate never opens, same shelving — with the finding recorded as a pipeline result, not a fence result.

---

## 6 — Data / compute estimate (machine time and his time, stated separately)

**Data.** Train split only: 47 drives / 4,323 frames (freeze manifest SHA `ebcf5ccb…`, verified before any run, Lane 1's discipline). Teacher input ≤ 34,584 camera images (4,323 frames × 8 cameras); the lift reads the same frames' LiDAR + the per-date `calib.zip` files. All data already on disk from the Lane 1 shuttle — **no downloads**.

**Machine time (estimates, anchored):**
- Teacher over train cameras, on the RTX 3050: Lane 1's val stage (9,929 images) is estimated at 35–85 min ⇒ ~0.2–0.5 s/image ⇒ **~2–5 h** for 34,584 images, checkpointed per drive, resumable. (Desk CPU is not a candidate: Lane 1 measured 9.63 s/image there — ~92 h. Stated so it is never proposed.)
- Lift (projection + cluster association + pool gating) over 4,323 frames: CPU geometry of Arm 1 scale — **~1–2 h** desk or PC, checkpointed per drive.
- LP training step (frozen features, LR 0.0003, Arm 8 recipe): **~1–3 h** on the pod or the 3050; the LP-FT step, if earned, is a second block of the same order.
- **Total machine: roughly 4–10 h**, nearly all of it unattended and resumable.

**His time: ~30–45 minutes total** — launch the teacher stage, launch the lift, launch each training step, send back three small summaries (pool record, lift grade, val grade). Every stage is a pump: his part is the start, not the duration.

---

## 7 — Fences (standing, non-negotiable)

- **Frozen test untouched.** Lane 2 reads no test image, no test label, no test statistic at any stage. The single combined headline touch belongs to §R12.4's protocol and Lane 1's once-only guard; Lane 2's val grade only decides whether that touch is worth requesting — his word still gates it.
- **Pseudo-labels are never ground truth.** They are training data with provenance and confidence attached. No grade anywhere — not the lift grade, not the val grade, not the headline — counts a pseudo-label as a real annotation. The lift's own quality is graded only against the train split's **real** cuboids.
- **Teaching enters train-side only** (freeze compliance, §R12.4): borrowed knowledge may change what the detector trains on; it may never change what the detector is graded against.
- **The animal stays n = 1.** One encounter, 26 visible frames. Candidate counts are existence measures — never a rate, never a nine (the nines file's fence stands).
- **The residual-stream control stands:** the pipeline control of §R12.4 (residual animal presence, 12 of 19, re-measured untouched) applies to any headline configuration Lane 2 produces — if it moves, the pipeline leaked and the grade is invalid.

---

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
