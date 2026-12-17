# BIB #37 — Runtime Distribution Monitoring — BUILD NOTE (measurement + watchdog spec)

**Date:** Dec 1, 2026. **Status: BUILT; the drift measurement was desk-run end-to-end on the real existing per-frame output file (see Grade). The watchdog itself is a spec + backtest — there is no deployed runtime yet, and this note does not claim one.**
**Governing source:** §R14 entry #37 in `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` — "Runtime distribution monitoring (drift detection; MMD / KS watchdogs) … MISSING. Seat: Arm 7's runtime cousin. Cheapest test: two-sample drift statistics (MMD/KS) between train features and per-date test features from Run 0's existing outputs — Arm 1 already found the symptom by hand (worst date 2018_03_07, Car 0.152); this prices it as a measurement. Desk work."
**Deliverable:** `bib-runtime-monitoring.ipynb` (6 cells, 4 code) + `edge-case-freeze-manifest-nov27.csv` (package copy, SHA-256 verified below) + `rm37_summary.json` (the desk run's output, in this folder).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cell before any statistic runs:**

- The **pack folder** sits as ONE folder containing: `bib-runtime-monitoring.ipynb` · `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`).
- **Source files (must be reachable from the notebook's folder; the setup cell searches upward and stops by name if absent):**
  - Arm 1 per-frame table: `files/edge-case-gap/desk-run-b/edge-case-gap-per-frame.csv` (1,353 frozen-test frames)
  - Arm 1 summary (per-date Car recall, for the correlation check): `files/edge-case-gap/desk-run-b/edge-case-gap-summary.json`
- **Train-reference mode (optional, currently unavailable — stated plainly):** a per-frame TRAIN-partition feature table is **not among the verified existing outputs**. If one is ever produced, set the environment variable `TRAIN_FEATURES_CSV` to its path and the notebook's reference becomes the train partition. Until then the notebook runs in the labelled **proxy mode** (below). Setting `STRICT_TRAIN = True` in the setup cell without that file raises the named stop `TRAIN_FEATURES_NOT_FOUND`.
- **Python:** Python 3 + **numpy** (verified available at the desk: numpy 1.26.4). No torch, no GPU, no downloads.
- **Time:** seconds to a minute (the MMD is O(n²) on ≤ 1,353 frames per date pair). **His time ~5 min:** run the cells, send back `rm37_summary.json`.

**Steps (run the cells top to bottom, one at a time):**

1. Run the **setup cell** — it must print `FREEZE OK` with the split `train 47 / val 14 / test 14`, the per-frame path it found, and the MODE line. Read the MODE line: if it says proxy, the results are proxy-labelled, full stop.
2. Run the **machinery cell** — it must print `MACHINERY SELF-TEST OK` (KS of a sample against itself = 0, MMD² of a sample against itself ≈ 0, a shifted sample scores large, Spearman of reversed ranks = −1).
3. Run the **measurement cell** — prints the per-date drift table (MMD² vs pooled rest, KS per feature, Arm 1 Car recall alongside) and the Spearman sign check.
4. Run the **watchdog backtest cell** — prints the alarm verdict per date, RM37-P1…P5, whether RM37-K1/K2 fired, and writes `rm37_summary.json`. Send that file back.

**Named stops:** `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `PER_FRAME_NOT_FOUND` · `ARM1_SUMMARY_NOT_FOUND` · `TRAIN_FEATURES_NOT_FOUND` (strict mode only).

---

## Design / change record

Arm 1 found the drift symptom by hand: 2018_03_07 reads Car recall 0.1515 against a pooled 0.4679 (Pack 1 / #23 prices that gap). This pack asks the watchdog question: **would a statistic watching the input stream have seen that date coming, without looking at any labels?** Two parts:

- **The measurement.** Two-sample drift statistics between each test date's per-frame detector-output features and a reference, computed from Arm 1's existing per-frame table (features: `points`, `clusters`, `kept_total`, `cluster_fp` — 1,353 frames: 200 on 2018_03_06, 100 on 2018_03_07, 1,053 on 2019_02_27). Statistics: per-feature two-sample Kolmogorov–Smirnov, and multivariate MMD² (RBF kernel on standardised features, fixed bandwidth 1.0 in standardised space — stated, not tuned per date).
- **The reference, honestly labelled.** §R14's cheapest test says "between train features and per-date test features." No train-partition per-frame feature table exists among the verified outputs (searched: Arm 1's outputs are test-only; Run 0's summaries are per-date grade tables, not per-frame features). So the desk measurement runs in **proxy mode**: each date vs the pooled remaining test dates (leave-one-date-out reference). Proxy mode prices whether the statistic *ranks* the known bad date first and whether the alarm rule behaves; it is **not** a train-vs-world drift claim, and every output of the notebook carries the proxy label. The notebook is wired for train-reference mode (`TRAIN_FEATURES_CSV`) the moment such a table exists.
- **The watchdog spec** (the runtime cousin's contract, defined here, backtested below):
  - **ALARM** iff MMD² > **0.15** AND KS > **0.30** on at least **2** of the 4 features. **WARN** iff MMD² > 0.15 alone, or any single KS > 0.50. Otherwise OK.
  - **Alarm semantics — degrade loudly, never silently:** on ALARM the system (a) keeps running at reduced confidence, (b) raises a human-visible flag on every output produced under drift, (c) logs the statistic values with the batch id, and (d) never auto-recalibrates, auto-retrains, or quietly widens its thresholds. Silence under drift is the failure this seat exists to prevent.
  - **Seat:** Arm 7's runtime cousin. There is no deployed runtime yet; this pack is the measurement + the spec a runtime would implement, wired to existing outputs.
- **Frozen split fence:** train 47 / val 14 / test 14; manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1`. This build reads only already-produced test outputs — re-slicing/statistics on records, no new test touch.

## Pre-registered predictions (registered in the notebook)

- **RM37-P1** — In proxy mode, 2018_03_07 ranks **most-drifted** of the 3 test dates by MMD².
- **RM37-P2** — 2018_03_07's MMD² exceeds the next-highest date's by a factor **≥ 2**.
- **RM37-P3** — Spearman(MMD², Arm 1 per-date Car recall) **≤ −0.5** across the 3 dates (n = 3 — a sign check, not a significance claim).
- **RM37-P4** — KS on `points` for 2018_03_07 vs rest **> 0.50**, and the largest single-feature KS of any date/feature pair.
- **RM37-P5 (backtest)** — the registered alarm rule fires on 2018_03_07 and on **no other** test date in proxy mode.

## Kill criteria

- **RM37-K1** — 2018_03_07 does NOT rank most-drifted by MMD² → the statistic does not see the one drift event we know happened; the watchdog premise fails on its only ground truth — record it, do not ship the spec.
- **RM37-K2** — the alarm rule fires on a majority of dates in proxy mode → thresholds unusable as registered (alarm fatigue by construction); re-derive before any runtime use.

**Neither kill fired** (desk run, below).

## Desk-check results — actually run here, Dec 1, 2026

- **Notebook validity + syntax:** `nbformat.validate` passes (6 cells); all **4 code cells py-compile clean**.
- **Machinery self-tests (synthetic, seeded):** KS(sample, itself) = 0.0 exactly; MMD²(sample, itself) < 1e-9; a +2σ-shifted sample scores KS > 0.5 and MMD² above the same-distribution pair; Spearman([1,2,3],[3,2,1]) = −1.0 exactly. All asserted in-notebook.
- **End-to-end desk run on the real file** (`files/edge-case-gap/desk-run-b/edge-case-gap-per-frame.csv`, 1,353 frames; output in `rm37_summary.json` in this folder), proxy mode:
  - **2018_03_07** (100 frames): MMD² **0.3347** · KS points **0.8827**, clusters 0.4142, cluster_fp 0.5801, kept_total 0.1485 · Arm 1 Car recall 0.1515.
  - **2018_03_06** (200 frames): MMD² 0.0992 · KS points 0.4355, clusters 0.0560, kept_total 0.2093, cluster_fp 0.0913 · Car recall 0.5025.
  - **2019_02_27** (1,053 frames): MMD² 0.0991 · KS points 0.5509, clusters 0.1674, kept_total 0.1307, cluster_fp 0.1787 · Car recall 0.5502.
  - Drift rank by MMD²: **2018_03_07 ≫ 2018_03_06 ≈ 2019_02_27** (0.3347 vs 0.0992 — a factor of **3.4×**).
  - **Spearman(MMD², Car recall) = −1.0** (the drift ordering is exactly the reverse of the recall ordering — on n = 3 dates, a sign check only; note the 2nd/3rd MMD² values differ by only 0.0001, so the −1.0 rests on a near-tie and is reported that way).
  - **Watchdog backtest (proxy):** 2018_03_07 → **ALARM** (the only ALARM) · 2019_02_27 → WARN (single-feature KS on points 0.5509 > 0.50 — a drive-mix artefact of the proxy reference, recorded, not hidden) · 2018_03_06 → OK.
  - **Verdicts: RM37-P1 HELD · P2 HELD · P3 HELD · P4 HELD · P5 HELD. RM37-K1 not fired · RM37-K2 not fired.**
- **Freeze pin:** package manifest SHA-256 re-verified = `ebcf5ccb…a6a1`; split counted 47/14/14 in-notebook.
- **Unverified path, flagged as required:** a train-partition per-frame feature table — **does not exist among the verified outputs**; that is why the measurement is proxy-labelled and why `TRAIN_FEATURES_NOT_FOUND` is a named stop in strict mode rather than a silent substitution.

**What the measurement prices:** on the one drift event this programme knows happened, an MMD/KS watchdog over cheap per-frame output features would have fired its loud alarm on exactly that date and no other — at 3.4× the runner-up's drift statistic. That is the backtest the watchdog spec stands on until a real runtime (Arm 7's seat) exists to watch.

## Grade

**(a) for the proxy-mode drift measurement only** — pure desk arithmetic/statistics on an existing output file, run end-to-end here on the real file named above, output in hand (`rm37_summary.json`). The grade does **not** extend to: the train-reference claim (unmeasured — no train feature table exists), or the watchdog as a running system (it is a spec + backtest; no runtime exists). Those parts are design-grade, honestly (b)-at-best, and are labelled as such wherever they are cited.

## Limits

- Proxy mode's reference is other TEST dates, not the train partition. The moment a train-partition per-frame feature table is produced (a by-product of any future Arm 1-style train run), the same notebook runs in train-reference mode and the proxy label comes off. Until then, every number here is proxy.
- n = 3 dates. RM37-P3 is a sign check on three points and rests partly on a near-tie (0.0992 vs 0.0991); it cannot carry a significance claim and does not try to.
- Features are detector-output summaries (points / clusters / kept / FP counts), not raw sensor statistics — drift in scene mix moves them just as drift in weather does. That bundling is the same limit as Pack 1's, stated in both places.
- The 2019_02_27 WARN shows the single-feature KS leg can fire on drive-mix alone; the ALARM leg (MMD² + ≥ 2 hot features) did not. A runtime implementation should keep that two-key shape.
- No deployed runtime exists; nothing in this pack monitors anything live.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule

---

## Completion — Dec 3, 2026 (build wave)

**Item:** strict mode's train feature table (repo-completeness-dec3 #64: "strict mode still needs the train feature table").

**Gate, named: `TRAIN_FEATURES_NOT_FOUND` — the inputs do NOT exist at this desk, and no table was fabricated.** Checked Dec 3, 2026: (1) the only per-frame feature table in the workspace is Arm 1's **test** table (`files/edge-case-gap/desk-run-b/edge-case-gap-per-frame.csv`, 1,353 frames, test drives only); (2) Arm 1's producer `edge-case-gap.py` is test-hardwired (its main loop selects `partition == "test"`) and needs onnxruntime + the CADC tree — neither exists on this VM; (3) no per-drive train per-frame CSVs exist anywhere under `files/` or `hidden_files/` (searched). The producer is a train-partition variant of Arm 1's main loop at a seat with onnxruntime + the CADC tree; that spec is written in the generator's docstring.

**What was written:**

- **`code/train_features.py`** — the table generator in its honest form: (a) the **contract + validator** — a candidate table is accepted only if every row is a TRAIN drive in the freeze manifest (47 drives / 4,323 frames), columns match Arm 1's table (`date, drive, frame, points, kept_total, clusters, cluster_fp`), and each drive's row count equals the manifest's frame count; stops by name: `PARTITION_FENCE` / `FEATURE_TABLE_SCHEMA` / `FEATURE_TABLE_INCOMPLETE` / `TRAIN_FEATURES_NOT_FOUND`; (b) the **assembler** (`--from-per-frame-dir`) concatenating per-drive `<date>_<drive>.csv` producer outputs into `train_features.csv`, validated before writing is trusted (missing source → `TRAIN_PER_FRAME_SOURCE_NOT_FOUND`); (c) the **strict consumer** (`strict_drift` / `--strict-run`): KS + MMD² of each test date against the TRAIN reference under the registered alarm rule, writing `rm37_strict_summary.json`; (d) the default no-argument route is the gate itself, exit 2. Verified: **no `train_features.csv` exists in this package** — the validator refuses the real Arm 1 test table as a train table (`PARTITION_FENCE`, first row 2018_03_06/0006 is a test drive), so re-slicing test rows can never pass as train.
- **Notebook wiring (strict mode consumes the table when it exists):** the setup cell now auto-detects a validated `train_features.csv` beside the notebook (or `TRAIN_FEATURES_CSV`, or `RM37_STRICT=1` to force strict) — with strict forced and no table, the pre-existing named stop fires unchanged (verified by execution). A new strict cell between the measurement and backtest cells validates + consumes the table via the generator and recomputes the drift table against the train reference; in proxy mode it is a labelled no-op. All other notebook cells are byte-unchanged except one line in the backtest cell (the summary's `mode` field now reports `train-reference-strict` when strict ran, instead of always claiming proxy).
- **`run_all.py`** — one command, tee'd to `run-output/run_log.txt`: logs the strict gate by name, validates the table first if present (a validation stop is fatal), executes the notebook headlessly, copies the summary artefact(s) to `run-output/`. At this desk it stops `STOP: NOTEBOOK_EXECUTION_FAILED` at the nbconvert stage (no jupyter/nbconvert on this VM — a desk-seat fact, per the Dec 3 automation standard); the same cells were executed directly at build time (below).

**Smoke evidence (desk, Dec 3, 2026):**

- `python3 code/train_features.py --smoke` → **SMOKE PASS** — fixture assembly validated (10 rows / 2 drives against a fixture manifest); planted test-drive row → `STOP: PARTITION_FENCE`; **the real Arm 1 test table refused as train** → `STOP: PARTITION_FENCE (row 2018_03_06/0006 is not a train drive)`; strict consumer on a labelled synthetic fixture: unshifted date WARN (not ALARM), planted +3σ date **ALARM**, MMD² 0.1466 vs 0.7781; missing source → `TRAIN_PER_FRAME_SOURCE_NOT_FOUND`.
- `python3 code/train_features.py` (no args) → `STOP: TRAIN_FEATURES_NOT_FOUND … Nothing was fabricated.` (exit 2).
- Notebook regression: all cells executed in order at the desk in proxy mode → `FREEZE OK`, `MACHINERY SELF-TEST OK`, per-date table identical to the note's desk run (2018_03_07 MMD² 0.3347, Spearman −1.0), backtest ALARM only on 2018_03_07, RM37-P1…P5 all True, and the rewritten `rm37_summary.json` is **identical** to the shipped summary.
- `RM37_STRICT=1` with no table → setup cell stops `STOP: TRAIN_FEATURES_NOT_FOUND` (strict mode requires a train-partition per-frame feature table…).
- All Python files `py_compile` clean; notebook nbformat-valid (7 cells).

**Grade: (b)** for the generator + strict wiring — pieces checked (validator, assembler, strict consumer, gate, and notebook wiring all executed on labelled synthetic fixtures; proxy regression byte-identical), seam untested: the real strict measurement cannot run until the producer pass creates the train table at a seat with onnxruntime + the CADC tree. The pre-existing proxy-mode measurement keeps its grade (a) of record, untouched. The strict gate name of record is **`TRAIN_FEATURES_NOT_FOUND`**.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse
