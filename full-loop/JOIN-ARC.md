# The CAN join arc — public record

Simulation and bench work only: a virtual CAN bus, a software actuator
model, and the Nav2 stack in simulation. This is the record of joining
them — what was predicted, what ran, and what the grading convicted,
including the runs that blocked. Misses stand.

## The bench (ML-Join-0)

A kernel bench for the virtual CAN interface: **14 bars, all PASS** — the
bus carries frames clean, at rate, with the failure modes the bench was
built to expose absent. This is the foundation the joins stand on, and it
is bench evidence, labelled as such.

## Join-1 and Join-1B

Join-1 **blocked at birth**: the join node died on an executor defect (a
global spin against the stack's own executor) before any stage drove. The
bus itself carried 164 of 164 frames clean — the failure was in the join,
not the wire, and the record says which.

Join-1B, with the defect fixed: **15 of 18 bars.** All three misses were
convicted on the raw record as instrument artifacts — a frame-asymmetry
reading, an actuator slew measurement, and a checker crash in its own
graph query. The bus ran clean: 11,045 frames. No re-run was taken; the
corrected instruments were carried forward at the same bar values.

## Join-2 — the fault run

Fault injection against the joined stack: **all 7 bars PASS.** A
drop-burst on the bus zeroed in 0.230 s; an emergency stop propagated in
0.004 s. The predictions registered before the run were confirmed by it.

## Join-3 — the drive probe

The joined stack asked to drive, in simulation, against derived time
budgets.

- The original run **blocked at the drive probe**: the probe coasted
  22.158 m, and a stillness budget inherited from a smaller plant fired
  before the drive could start. The budget had never been re-derived for
  the joined plant — the criterion was not moved to rescue the run; the
  budget was re-derived from the actuator constants instead.
- **Fix1:** the re-derived budget was proven by a convicting check (the
  old budget fails the same stop by 0.017 s; the derived one holds). The
  run then ended **BLOCKED_DRIVE_ABORT** — convicted as endpoint
  overshoot: binary commands crossed the approach window inside one
  control cycle, and a rotate fired into a still-decaying actuator. The
  collision check that stopped it was correct.
- **Fix2:** the approach-scaling distance was set against the documented
  constraint it interacts with — the local costmap's extent, which prunes
  the plan the approach law reads. Graded **DIAGNOSTIC_BAR_MISS: 30 of 37
  bars hold**, and the run's question was answered yes — the overshoot is
  ended: all 12 road segments and 4 yard drives succeeded, the yard was
  reached for the first time, and the bench gate passed with zero
  missed-rate warnings. Seven bars fired and stand as fired.
- **Fix3:** ran, and blocked on a return segment — the controller's
  collision-ahead check aborted the leg while the truck was already in
  motion. Detection in motion is the weakest posture a check can have;
  the hazard analysis this record later produced names it as such, and
  its design output is to move that check to dispatch time.
- **Fix4:** **30 of 37 bars hold**; blocked. Its record carries the seam
  guard's first live conviction: a from-rest dispatch whose plan head
  pointed against ground truth (87.7° off) was refused before any motion
  existed — detection at latency zero, the strongest posture in the
  table.
- **Fix5:** the run ended mid-mission, at the fifth road segment.
- **Fix6:** **29 of 37 bars hold**; blocked on the first return segment.
  A heading-frame defect in the evidence chain was convicted from the
  raw record and repaired in fix7.
- **Fix7:** **36 of 37 bars — the first completed run of the lineage.**
  The loop closed end to end and the mission finished. The one fired
  bar is heading integration over each leg, and it fired on every leg —
  exactly as the prediction registered before the run said it would, if
  the mechanism behind it was live.

**In progress — the heading-integration repair (fix8).** The fired bar's
mechanism was convicted at the desk on Jan 1, 2027, from fix7's filed
record: the seat machine's virtual clock steps backward by roughly
1.6 s every half-minute or so, and the replay integrated the duplicated
intervals twice — duplicated time, priced as distance. The live system
and the 0.25 m bound were both acquitted by the same evidence: with the
clock corrected, clean legs read 0.005–0.100 m. Two legs of the record
carry clock-step events inside the live record itself; no correction
can reproduce those at the bound, and the repair registers them as
record casualties rather than averaging them away. The repair build —
a clock-corrected replay with a clock census and per-stage returns —
is in build; its seat run is pending, and this page will carry its
grade when it lands, at whatever strength it earns.

## What the arc is evidence of

The joined system has now driven the full loop once, graded 36 of 37,
with the one fired bar convicted to a clock in the evidence chain
rather than to the truck. Above that single result, the arc is
evidence of the method: every block was convicted to a mechanism from
the raw record before the next fix was built, no criterion was loosened
to pass a run, and the blocked runs are published at the same size as
the passing ones.
