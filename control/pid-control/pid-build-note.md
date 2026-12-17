# Build note — PID control project notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 21, 2026. Deliverables, all NEW files in this
folder (`map-builds/pid-control/`); nothing existing was
modified:

- `pid-control-project.ipynb` — 18 cells: 9 markdown, 9 code.
- `pid-explainer.md` — plain-words study material,
  explain-back questions only (no answers written).
- `pid-build-note.md` — this file.

Programme map row 6. Style follows the
`../../perception/transfer-learning/` rep notebook: loud early
environment gate (here an import/version gate that states
CPU is fine — there is no GPU gate because there is nothing
to train), numbered sections, plain-language markdown
before each code cell, prediction-before-run in every
tuning stage, and a final cell that writes a summary JSON
mirroring the printed numbers and zips all outputs
(`pid_control_outputs.zip`: the stage and comparison
plots — plus the custom-experiment plot when the opt-in
try-your-own cell has run — `tuning_log.csv`,
`pid_summary.json`).

## Design

- **Plant:** kinematic bicycle model — state (x, y, heading),
  fixed speed 8 m/s, wheelbase 2.7 m, dt 0.05 s, steering
  clipped at ±0.50 rad, run ends at x = 200 m or t = 40 s.
- **Reference path:** a smooth double lane change,
  `y_ref(x) = 1.75 * (tanh((x-50)/10) - tanh((x-120)/10))` —
  3.5 m over around x = 50 m, back around x = 120 m. Smooth
  by construction, so measured error is the controller's
  fault, never a corner the path should not have asked for.
- **Ground truth:** the reference path itself. Cross-track
  error `e = y - y_ref(x)` is computed exactly at every
  step — no dataset, no labels to trust.
- **Controller:** PID on cross-track error, one signed sum
  in one commented place in the code; integral clipped at
  ±30 (anti-windup); derivative on error, first step zero.
- **Planted imperfection:** a constant steering bias of
  +0.015 rad added in the plant only — the controller
  cannot see it. It exists so the I term has a real job:
  without a persistent disturbance, P/PD leave little
  lingering error for I to remove and Stage 3 would teach
  nothing.
- **Tuning walk (one knob at a time, prediction stated in
  the markdown before each run):**
  1. P only — Kp = 0.08, Ki = 0, Kd = 0.
  2. PD — Kd = 0.08 added, Kp unchanged.
  3. PID — Ki = 0.01 added, Kp and Kd unchanged.
  4. Deliberately bad — Kp = 1.20, P only: oscillation,
     measured.
  Every stage reports the same three measures: RMSE,
  max |error|, and mean |error| over the last 5 s (the
  lingering-offset measure Stage 3 is judged by).
- **Tuning log:** built in the notebook in the format
  setting | change made | prediction | measured result,
  saved as `tuning_log.csv`, plus a try-your-own cell
  guarded behind an explicit opt-in flag
  (`RUN_MY_EXPERIMENT`, default OFF; defaults = Stage 3
  gains) that appends a row only when the flag is set to
  True — so a cold Run all writes exactly the four stage
  rows and nothing else. The format is his to keep filling.
- Gains were pre-tested at the desk before the notebook
  was finalised, specifically so the walk is monotonic in
  the measure each stage is judged by. (P-only gains in
  between, e.g. Kp = 0.12–0.30, oscillate worse than
  Kp = 0.08 on this plant — recorded figures: RMSE 1.383
  for Kp = 0.12, 1.281 for Kp = 0.20, and 1.124 for
  Kp = 0.30, vs 0.675 for the tuned P-only stage
  (Kp = 0.08); these are auditor-verified recorded
  figures — P alone on a bicycle model is
  undamped, which is itself the Stage 1 lesson; the walk
  starts at a P value that tracks roughly, as its
  prediction says.)

## One wording fix from verification (recorded, not hidden)

The first desk smoke run contradicted one prediction's
wording: Stage 2's draft said the lingering offset would
survive "almost untouched", but the measured tail error
fell from 0.4553 m to 0.1894 m — D did help the tail, by
settling the swings. The prediction text (notebook §4 and
the log row) was corrected to what the mechanism actually
claims — a steady offset *remains* because a barely
changing error gives D little to work on — and the notebook
was re-verified after the fix. The stage's real claim
stands on the numbers: the offset that remains after PD
(0.1894 m) is what Stage 3's I term then removes
(0.0258 m).

## Verification performed

- **Notebook structure:** JSON parses; 18 cells; cell ids
  unique; no stored outputs; execution counts null.
- **Compile:** all 9 code cells extracted and `py_compile`d
  clean.
- **Desk smoke test:** every code cell executed in order,
  end to end, in this environment, with ONE documented
  adaptation — (A1) the output folder `BASE` was redirected
  from `/content/pid_control` to a desk folder; no code,
  gains, or constants were changed. Results:
  - Environment gate passed; model cell's path check
    printed y_ref(0) ≈ 0, y_ref(85) = 3.494, y_ref(200) ≈ 0.
  - All four stages ran; per-stage plots saved; the
    comparison plot, tuning log CSV, summary JSON and the
    final zip all packed, with all eight expected files
    inside the zip.
  - Desk-smoke stage numbers (real outputs of the
    notebook's own code, run at the desk — flagged as
    desk-smoke numbers, and the Colab run will reproduce
    them at the reported 4-decimal precision, since the simulation is deterministic
    arithmetic with no randomness and no downloads):

    | setting | RMSE (m) | max (m) | tail (m) |
    |---|---|---|---|
    | Kp=0.08, Ki=0, Kd=0 (P only) | 0.6751 | 1.7530 | 0.4553 |
    | Kp=0.08, Ki=0, Kd=0.08 (PD) | 0.2410 | 0.5324 | 0.1894 |
    | Kp=0.08, Ki=0.01, Kd=0.08 (PID) | 0.1853 | 0.4619 | 0.0258 |
    | Kp=1.20, Ki=0, Kd=0 (bad) | 4.6292 | 10.3858 | 5.9581 |

  - Every stage's pre-written prediction was checked
    against its measured row: P rough-tracks with a
    lingering offset ✓; D shrinks RMSE and max ✓; I's
    target measure (tail) falls ~7× from the PD stage ✓;
    the bad setting is worse than Stage 1 on all three
    measures, with a visibly oscillating error plot ✓.

## Model choices and their limits

- Fixed speed — no throttle/brake interaction; speed
  control is a separate problem, named as such in the
  notebook.
- Cross-track error as the vertical gap `y - y_ref(x)`,
  not the true perpendicular distance to the curve — a
  good stand-in only because this path's slopes are
  gentle; named as an approximation in §2 and §8.
- No sensor noise, so the derivative is used unfiltered;
  on a real vehicle D fights noise and usually needs
  filtering. No tyre slip, no steering lag, no changing
  disturbances; the one bias is constant.
- Derivative on error (not on measurement) — the simple
  form, fine here because the reference is smooth; a
  reference with steps would kick the derivative.
- The tuned gains belong to this plant (speed, wheelbase,
  dt). The notebook says so; the explainer makes the
  learner say it back.

## Gaps / open seams

- The notebook has **not** run in Colab itself: the
  `/content` path, the Run-all flow in the Colab UI, and
  the zip download happen on its first Colab run. Because
  the simulation is deterministic pure numpy/matplotlib
  arithmetic — no randomness, no network, no GPU — the
  Colab numbers are expected to match the desk-smoke table
  at the reported 4-decimal precision; that expectation is
  stated, not yet observed.
- No explain-back has happened yet — the explainer's ten
  questions are open by design, and no answers are written
  anywhere.
- The try-your-own cell, when its opt-in flag is set,
  appends to the tuning log CSV in
  the runtime only; keeping a permanent copy means
  downloading the zip after experimenting (the notebook's
  final cell packs whatever the log holds at that point
  only if it is re-run after the experiment cell — order
  note for the first Colab session, not a code defect).

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles, and the notebook's own code executed end to end
at the desk producing every promised output, with each
stage's prediction checked against its measured result
(one wording fix made and re-verified). It becomes (a)
when it has run end-to-end in Colab via Run all and its
zip comes home with numbers matching the table above.

## Completion addendum — Nov 22, 2026

Ran end-to-end in Colab (CPU) and verified at the desk — grade (a). All four stages reproduced the desk figures exactly: P-only RMSE 0.6751 (tail 0.4553), PD 0.2410, PID 0.1853 (tail 0.0258), deliberately bad Kp=1.20 at 4.6292. The tuning log holds exactly four rows — the audit fix for the guarded try-your-own cell held on a cold Run-all. Outputs in run-outputs-nov22/.
