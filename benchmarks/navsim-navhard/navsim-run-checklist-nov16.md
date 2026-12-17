# NAVSIM / NavHard — Single-Pass Run Checklist (for Narsiesse's own session)


Written 2026-11-16, from the staged `README.md`, the staged notebook
(`navsim-navhard-showpiece.ipynb`), and the `breakdown.py` smoke-test
record (`SMOKE_TEST.md`) in this folder. This is the checklist for the
real evaluation session — the session only Narsiesse can run, because
step 4 (accepting the data licence) is his personally.

**Honest status, stated before anything else: no NAVSIM score has
been reproduced by this project yet.** The numbers 89.1 (navtest) and
51.3 (navhard) that appear below are the *published targets* from the
NAVSIM papers, carried in the README. They are what a successful run
is checked against. They are not results of this project, and nothing
in this checklist should be read as implying a run has happened.

What *has* run, verified 2026-11-16: `breakdown.py` on a 10-scene
synthetic fixture — every group mean and the worst-decile pick matched
hand-computed values exactly (`SMOKE_TEST.md`). That proves the
analysis script, not the evaluation.

---

## Before the session (pre-flight)

- [ ] **Venue:** a Colab session (the staged notebook's route:
      download the `.ipynb` without opening it, then in Colab use
      File > Upload notebook, pick the file, Run all) — or a local
      Python environment with git. **No GPU is needed** for
      PDM-Closed: it is a privileged agent and takes no camera input.
      A CPU runtime is the right choice.
- [ ] **Disk room:** check the session's free disk *before*
      downloading. The navhard synthetic frames are reported at
      ~31 GB, on top of the base OpenScene data and the metric cache.
      If the session cannot hold all of it, do the navtest pass
      (Pass A) first and treat navhard as a second sitting — do not
      half-download navhard.
- [ ] **This checklist open beside the notebook.** Every ⚠ TO-VERIFY
      below is a step where the checklist deliberately does *not*
      give a command, because the real command has to be copied from
      the devkit's own documentation in the session. Guessing those
      commands in advance is how a reproduction quietly becomes a
      different measurement.

## The two passes — branch discipline

One sitting, two pinned checkouts. The scorer changed between
NAVSIM versions, so the branch *is part of the result*:

| Pass | Split | Devkit branch | Published target (NOT our result) |
|---|---|---|---|
| A | navtest (NAVSIM v1, metric PDMS) | `v1.1` | PDM-Closed **89.1** (human reference 94.8) |
| B | navhard (NAVSIM v2, metric EPDMS) | `main` | PDM-Closed **51.3** |

A PDMS from the v1.1 scorer and an EPDMS from the v2 scorer are not
the same measurement. Every table produced must carry its branch +
commit. Never compare numbers across the two passes without naming
both devkit versions.

---

## Pass sequence (run for Pass A, repeat for Pass B)

### Step 1 — Clone the pinned branch, record the commit

- [ ] `git clone --branch <BRANCH> https://github.com/autonomousvision/navsim`
      (`<BRANCH>` = `v1.1` for Pass A, `main` for Pass B.)
- [ ] `cd navsim && git rev-parse HEAD` — **write the commit hash
      into the run notes** (template at the bottom of this file).
- [ ] ⚠ **TO-VERIFY:** install the devkit by following *that
      branch's own README* in the repo you just cloned. The branch's
      documentation is the authority — do not use install commands
      from memory, including any in the staged notebook.

### Step 2 — Download the OpenScene data

- [ ] ⚠ **TO-VERIFY:** the exact download location and instructions
      for the branch you pinned — take them from the branch's
      documentation at run time, not from this checklist.
- [ ] Download the OpenScene data (2 Hz redistribution of nuPlan)
      for the split this pass targets.
- [ ] Set the data-root path in the notebook's data cell
      (`OPENSCENE_DATA_ROOT`).
      ⚠ **TO-VERIFY:** the exact variable names / folder layout the
      devkit expects for this branch — confirm from the branch docs.

### Step 3 — Accept the data licence — NARSIESSE PERSONALLY

- [ ] **This step is his, by hand, not delegable and not scriptable.**
      The OpenScene data is under **CC BY-NC-SA 4.0 plus the nuPlan
      non-commercial dataset licence terms**. Wherever the download
      flow presents the licence, Narsiesse reads and accepts it
      himself, in the session, before any data is used.
- [ ] Consequence to keep in view: this project is non-commercial
      analysis, which is what those licences allow. Nothing from
      the data gets republished outside those terms.

### Step 4 — (Pass B only) Download the navhard synthetic frames

- [ ] Download the navhard Stage-2 synthetic frames. Reported size:
      **~31 GB**; reported structure: 450 Stage-1 + 5,462 Stage-2
      observations. (Reported figures from the README's research
      record — confirm the real size when the download lands and
      note it in the run notes.)
- [ ] ⚠ **TO-VERIFY:** exact frame-download location/instructions
      and where the frames belong in the data layout — from the
      `main` branch documentation at run time.

### Step 5 — Build the metric cache

- [ ] ⚠ **TO-VERIFY:** the exact cache-building command/step for
      this branch — from the branch documentation. Do not substitute
      a remembered command.
- [ ] ⚠ **TO-VERIFY:** the real metric-cache size. The README
      carries "~2–3 GB for navtest" from a **secondary source,
      unverified**. Measure the built cache, write the real figure
      in the run notes, and flag the README line for correction at
      the joint review.
- [ ] Set the cache-root path in the notebook (`METRIC_CACHE_ROOT`).

### Step 6 — Smoke scope first: PDM-Closed on a small subset

- [ ] ⚠ **TO-VERIFY:** the small-subset / mini split name and how
      to select it in this branch's tooling (v1.1 and v2 differ).
      Find it in the branch docs; write the real name into the run
      notes.
- [ ] ⚠ **TO-VERIFY:** the exact evaluation script path inside the
      devkit and its exact command-line flags for this branch. Open
      the branch's scripts/docs in the session and copy the real
      command into the notebook's evaluation cell, with branch +
      commit written beside it. The staged notebook's eval cell is
      an empty placeholder until this is done — deliberately.
- [ ] Run PDM-Closed on the smoke subset. The point is not the
      score; it is proving the pipeline end to end and producing a
      first per-scene CSV, cheaply.
- [ ] Confirm the run emitted a **per-scene CSV**. Record its exact
      path in the run notes.
- [ ] ⚠ **TO-VERIFY:** the emitted CSV's exact name and column
      layout. Print its columns. Specifically check: does it carry
      any **manoeuvre / scene-type column** (candidates the analysis
      looks for: `manoeuvre`, `maneuver`, `scene_type`,
      `scenario_type`, `scenario`, `intersection_type`)? If it does
      not, the per-manoeuvre breakdown needs a join against scene
      metadata — that join is designed *after* seeing the real CSV,
      not before. Record which case this is.

### Step 7 — Full split: PDM-Closed on navtest / navhard

- [ ] Run the same evaluation command on the full split for this
      pass (navtest in Pass A, navhard in Pass B).
- [ ] Record the full-split per-scene CSV path in the run notes.
- [ ] **Aggregate sanity check before any breakdown:** load the CSV
      and compare its mean main score against this pass's published
      target (89.1 / 51.3). If it does not land on the target
      (allowing for scorer-version notes recorded with the run),
      **stop and troubleshoot the run** — a breakdown of a wrong run
      is worthless. Do not proceed to Step 8 on a failed sanity
      check.

### Step 8 — The breakdown pass (`breakdown.py`)

`breakdown.py` is smoke-tested and ready (see `SMOKE_TEST.md`). Run
it on the real per-scene CSV from Step 7:

- [ ] `python3 breakdown.py --input <per_scene_csv_from_step_7> --output-dir <run_output_dir>`
- [ ] If the CSV's grouping column has a name the script does not
      auto-detect, name it explicitly:
      `python3 breakdown.py --input <csv> --group-col <column_name> --output-dir <run_output_dir>`
- [ ] If the main score column is not recognised, name it:
      add `--score-col <column_name>`.
- [ ] Read the three outputs: `aggregate.csv`,
      `breakdown_by_<group>.csv`, `worst_decile.csv`.
- [ ] Work the notebook's §7 questions, in his own words:
  - Is the navtest → navhard collapse spread evenly, or
    concentrated in a few manoeuvre / scene classes?
  - Which single class loses the most, and by how much vs its
    navtest score?
  - Does the published extended-comfort weakness (EC 36.0, navhard
    Stage 1) cluster in particular scene types?
  - Open 3 worst-decile scenes one by one: what is happening in
    each — collision, off-road, no progress, or comfort?

### Step 9 — Independent kinematic check (scaffold — adapt, don't force)

- [ ] ⚠ **TO-VERIFY:** the emitted-trajectory file format from the
      real evaluation, and the true sampling timestep.
      `kinematic_check.py` currently assumes a 0.5 s default and an
      unverified input format. Adapt its *loader only* — not its
      stated limits — once the real format is known.
- [ ] Until that format is confirmed, this step is a placeholder.
      The scorer-independent check is part of the piece's design,
      but nothing about it has run against real NAVSIM output yet.

---

## Collected TO-VERIFY list (all flagged inline above)

1. Devkit install steps for the checked-out branch (branch README is
   the authority).
2. Exact evaluation script path and command-line flags, per branch.
3. Exact name and column layout of the emitted per-scene CSV —
   including whether it carries a manoeuvre / scene-type column.
4. Metric-cache size for navtest (~2–3 GB is secondary-source,
   unverified) and the exact cache-building step.
5. The small-subset / mini split name and selection mechanism, per
   branch.
6. Data-path variable names / expected folder layout, per branch.
7. Navhard frame download location and layout (reported ~31 GB,
   450 Stage-1 + 5,462 Stage-2 — confirm at download).
8. Exact commit hashes checked out at run time (record, don't
   guess).
9. Emitted-trajectory file format and true sampling timestep, for
   `kinematic_check.py`.
10. Human-reference subscores on navtest (only the 94.8 aggregate is
    carried in the README; the subscores were not in the research
    facts).

## Run-notes template (fill in during the session)

```
Date:
Pass:            A (navtest) / B (navhard)
Devkit branch:
Commit hash:
Data root:
Metric cache root:
Cache size measured:
Smoke split name used:
Eval command (exact, as run):
Smoke per-scene CSV path:
Full-split per-scene CSV path:
CSV columns:
Grouping column present? (name, or NONE)
Aggregate main score:        (target: 89.1 / 51.3 — published)
Sanity check passed?         yes / no (if no, stop before breakdown)
breakdown.py output dir:
```

## What this checklist does not do

- It does not train, or prepare to train, a sensor model. The
  scoping rule stands: reproduce a privileged / released agent and
  grade it per-scenario.
- It does not fill in any TO-VERIFY command in advance. Those are
  copied from the devkit's own documentation, in the session, by
  the person running it.
- It does not report any score as reproduced. After the session,
  the run notes — not this checklist — are where a reproduced score
  would first honestly exist.
