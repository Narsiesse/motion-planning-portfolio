# NAVSIM / NavHard — Reproduce the Planner's Collapse, Own the Breakdown


Status in one line: the analysis script in this folder is smoke-tested
on invented data; **no NAVSIM score has been reproduced yet.** The real
evaluation needs the OpenScene data download (with its licence
acceptance) and a session run by Narsiesse — see "Honest status" below.

---

## The story, in plain words

NAVSIM is a public benchmark for planning in self-driving simulation,
built from real driving logs (OpenScene, a redistribution of nuPlan
data). An agent is given a scene, outputs one planned trajectory, and
a scorer rolls that trajectory forward for 4 seconds and grades it.

The famous result this piece reproduces:

- On the older test split (**navtest**, NAVSIM v1), a simple
  privileged, rule-based planner called **PDM-Closed** scores **89.1**
  — close to the human reference of **94.8** on the same split.
  It looks like planning is nearly solved.
- On the harder two-stage version (**navhard**, NAVSIM v2),
  the **same planner collapses to 51.3**.

Same planner. Same kind of data. The harder test cuts its score
almost in half. That collapse — not the headline number — is the
interesting engineering fact, and grading *where* it collapses is
work nobody has published. That is the build-on in this piece
(see "The ownable piece").

## The published numbers to reproduce

These are the targets. They are published figures to check a local
run against — they are **not** results of this project yet.

### navtest (NAVSIM v1, split: navtest, metric: PDMS)

| Agent | PDMS | NC | DAC | TTC | Comfort | EP |
|---|---|---|---|---|---|---|
| PDM-Closed (privileged, rule-based) | **89.1** | 94.6 | 99.8 | 86.9 | 99.9 | 89.9 |
| Human reference (same split) | **94.8** | — | — | — | — | — |

Subscore names, plain words: NC = no at-fault collision,
DAC = drivable-area compliance (staying on the road area),
TTC = time-to-collision safety margin, Comfort = ride smoothness,
EP = ego progress (actually getting somewhere).

### navhard (NAVSIM v2, two-stage pseudo-simulation, metric: EPDMS)

| Agent | EPDMS |
|---|---|
| PDM-Closed | **51.3** |
| LTF | 23.1 |
| ego-MLP | 12.7 |
| Constant velocity | 10.9 |

NavHard structure: Stage 1 runs on real frames; Stage 2 continues
into synthetic (perturbed / generated) frames, which is where the
difficulty comes from. Reported size: 450 Stage-1 + 5,462 Stage-2
observations, ~31 GB of synthetic frames.

The v2 paper also reports a PDM-Closed extended-comfort Stage-1
failure — **EC 36.0** — described as "overlooked in prior benchmarks."
That is a second, quieter collapse inside the headline one, and the
breakdown below is designed to look for exactly that kind of thing.

## Exact protocol (so a reproduction means something)

- **Devkit:** https://github.com/autonomousvision/navsim
- **Branch pinning — this matters:**
  - **navtest work uses the `v1.1` branch** of the devkit.
  - **navhard work uses the `main` branch** (NAVSIM v2).
  - Record the exact commit hash checked out for every run, in the
    run notes. (Commit hash for the eventual real run: TO-VERIFY /
    to be recorded at run time — it is whatever is checked out that
    day, written down, not guessed here.)
- **Evaluator-version warning:** v1.1 vs v2.x scorer drift is a known
  comparability problem. A PDMS from the v1.1 scorer and an EPDMS from
  the v2 scorer are not the same measurement; numbers from different
  devkit versions must never be compared without naming both. Every
  table this project produces must carry its devkit branch + commit.
- **Scoring shape:** evaluation is light. The scorer runs a 4 s
  rollout from **one predicted trajectory per scene** — it is not a
  long closed-loop simulation. The evaluation script emits a
  **per-scene CSV with all subscores**; that CSV is the raw material
  for the breakdown in this folder.
- **Compute:** privileged agents (PDM-Closed, human reference,
  constant-velocity, ego-MLP) need **no GPU** — they do not take
  camera input. The metric cache for navtest is reported at
  ~2–3 GB — **this figure is from a secondary source and is
  UNVERIFIED**; confirm it at download time and correct this line.
- **Data:** OpenScene (2 Hz redistribution of nuPlan). Reported
  navhard synthetic-frame volume ~31 GB (see above).

## Licences

- **Devkit code:** Apache-2.0.
- **Data (OpenScene):** CC BY-NC-SA 4.0, plus the nuPlan
  non-commercial dataset licence terms.
- Consequence, stated plainly: this project is **non-commercial
  analysis**, which is what those licences allow. Nothing here is a
  commercial use, and nothing from the data should be republished
  outside those terms. Accepting the data licence is a step
  Narsiesse does himself at download time.

## Scoping rule

**Reproduce a privileged / released agent and grade it per-scenario;
do NOT attempt to train a competitive sensor model.**

Training a sensor agent is explicitly out of scope: a multi-GPU
effort and a different species of project. The value here is
reproduction + measurement + breakdown, done carefully — the same
bounded-problem discipline as the rest of the portfolio: understand
the existing code, run it, test the result, explain it.

## What this build does

1. **Reproduce (notebook, staged):** run PDM-Closed evaluation —
   first on a small subset as a smoke scope, then on the full split —
   on navtest (v1.1 branch) and on navhard (main branch), and compare
   the aggregate against 89.1 and 51.3 above.
2. **Break down (`breakdown.py`, smoke-tested):** load the per-scene
   CSV the evaluator emits and produce aggregate-vs-breakdown tables
   plus the worst-decile scene list.
3. **Check independently (`kinematic_check.py`, scaffold only):** a
   kinematic-feasibility pass over emitted trajectories that does not
   trust the scorer — curvature, curvature-rate, and acceleration
   against stated limits under a stated simple vehicle model.

## The ownable piece: the breakdown nobody published

The public leaderboards (Hugging Face, for v1 and v2) publish only
the **aggregate** score. Nobody has published the taxonomy of the
89.1 → 51.3 collapse:

- Which **manoeuvre classes** lose the most score?
- Which **intersection / scene types**?
- Which **Stage-2 perturbation directions** in navhard kill the
  score — is the collapse spread evenly, or concentrated?
- Does the extended-comfort failure (EC 36.0) cluster in particular
  scene types?

`breakdown.py` is built for exactly those questions: it groups the
per-scene scores by whatever manoeuvre / scene-type metadata the
per-scene CSV carries, and lists the worst decile of scenes so the
failures can be inspected one by one, not just averaged away.

Honest limit: which grouping columns the real evaluator CSV actually
contains is **TO-VERIFY** at run time. If the CSV carries no
manoeuvre/scene-type column, the breakdown needs a join against
scene metadata — that join is future work, to be designed with the
real CSV in hand, not invented here.

## Files in this folder

| File | What it is | Status |
|---|---|---|
| `README.md` | This file | Written, staged |
| `navsim-navhard-showpiece.ipynb` | Colab notebook: setup, pinned clone, eval runs, breakdown cells | Scaffold — code cells syntax-checked; eval commands TO-VERIFY at run time |
| `breakdown.py` | Per-scene CSV → aggregate, group breakdown, worst decile | **Smoke-tested** on synthetic data (see `SMOKE_TEST.md`) |
| `synthetic_per_scene_scores.csv` | 10 invented scenes, structure only | Test fixture — NOT NAVSIM data |
| `smoke_output/` | CSV outputs from the smoke test | Generated by the smoke test |
| `SMOKE_TEST.md` | Hand-computed expectation vs actual output | Recorded, all matching |
| `kinematic_check.py` | Independent kinematic-feasibility check | Scaffold only — input format TO-VERIFY |

## Honest status

**Runs today (verified by the builder, 2026-11-16):**

- `breakdown.py` runs locally and its group means match
  hand-computed values exactly on the synthetic fixture
  (`SMOKE_TEST.md`).
- The notebook is valid JSON and every code cell parses as Python.
- `kinematic_check.py` parses, and its curvature function returns
  zero violations on a straight-line sanity input.

**Does NOT run yet — needs Narsiesse's session:**

- The actual NAVSIM evaluation. It needs:
  1. the OpenScene data download, with the data licence accepted
     by Narsiesse himself;
  2. hard-disk room for the data + metric cache (~2–3 GB cache
     figure unverified; ~31 GB navhard synthetic frames reported);
  3. a Colab (or local) session to clone the pinned devkit branch,
     build the metric cache, and run PDM-Closed — no GPU needed
     for this privileged agent;
  4. the exact evaluator script paths and per-scene CSV column
     names confirmed from the devkit at run time (marked TO-VERIFY
     in the notebook wherever they appear).
- No NAVSIM score — not 89.1, not 51.3, not any other — has been
  reproduced by this project yet. Those numbers above are the
  published targets.

## TO-VERIFY list (collected)

- Exact evaluator / evaluation script path inside the devkit for
  both branches, and its exact command-line flags.
- Exact name and column layout of the emitted per-scene CSV,
  including whether it carries any manoeuvre / scene-type column.
- Metric-cache size for navtest (~2–3 GB is secondary-source,
  unverified) and the exact cache-building step.
- The small-subset / mini split name and how to select it in the
  v1.1 and v2 tooling (the notebook calls this the smoke scope).
- Exact commit hashes checked out at run time (record, don't guess).
- Emitted-trajectory file format, for `kinematic_check.py`, and the
  true sampling timestep (the scaffold assumes 0.5 s by default).
- Human-reference subscores on navtest (only the 94.8 aggregate is
  carried here; the rest were not in the research facts).
