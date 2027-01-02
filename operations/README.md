# Mining operations — the next chapter

**Status: future work, at design strength.** This chapter is the mining
application of the same stack the rest of this repo grades: a haul-road
loop in simulation, a controller layer above it, and a safety case
around the planner. Everything here is simulation and design. No
hardware claims are made anywhere in this chapter; where a section is
a design rather than a graded result, it says so, and it will be
upgraded only when its runs grade.

## Why mining, and why this shape

The ground truth in this project was measured by hand on a working
yard, by someone who drives heavy trucks for a living. A surface-mine
haul road is the same discipline at larger scale: a closed loop, a
small set of loading and dumping points, mixed traffic, degraded
sensing as a normal condition rather than an exception, and a human
controller whose decisions are the real behaviour layer. The chapter's
arc is the one the work is actually following — single-truck
validation first, then multi-truck coordination — because that is the
order in which the evidence can be earned.

The end goal is a loop that could, in principle, be integrated with
hardware: a model-agnostic retrofit shape — sensing and compute added
to an existing fleet rather than designed into a new vehicle. That
goal disciplines the design now, while everything is still
simulation: contracts are written as if a physical sensor will one
day have to satisfy them.

## The controller layer — decisions before autonomy

Above the fault classes sits the decision layer: what the pit
controller does at 2 AM when the shift stops matching the plan. The
programme's scenario set is built from regular-shift situations, each
written as a complete protocol — isolate, gather evidence, act,
verify:

- An unseen fault code: isolate the truck from the loop, pull the
  fault tree, cross-reference maintenance history — and if it stays
  ambiguous, fail closed and send the truck to the workshop rather
  than guess.
- A dump edge that sloughs in the dark: halt every truck approaching
  it, re-establish the edge, and reopen only after physical
  inspection — shadows hide soft ground.
- A blocked drain ponding water into a soft spot on the grade:
  reroute, flag for the road crew, recheck after weather. The road
  itself is a state that drifts between shifts and must be re-read.
- A loaded tire blowout mid-haul: no hard braking (it yaws the
  truck) — coast straight on engine braking to a safe shoulder,
  clear the lane behind, call maintenance.
- A blast hold that reaches only one radio channel: a hold is not
  real until it is acknowledged. Visual signs at the haul-road
  entries, a timestamped record that every approaching vehicle saw
  it, and unacknowledged traffic fenced out of the area.
- Truck bunching at the crusher after one truck's long refuel broke
  the cycle: re-sequence the remaining trucks to absorb the gap. The
  controller's economic core is that the loading unit never waits.
- Fog rolling in at night on a bench: reduce section speed limits,
  increase following distances, consider pausing non-essential hauls
  — a pre-registered degradation policy, executed rather than
  improvised.
- Loss of braking authority on a loaded descent: the answer is
  prevention — pre-shift checks, grade and speed verification,
  retarder discipline before the truck commits to the ramp. The best
  controllers win the shift before it starts.

**The ninth situation — a derate on the ramp — is specified from
driving practice, and it is the sharpest test in the set.** A truck
reports reduced power and a countdown on the dash. First move: get it
off the active grade to a safe pull-off before it becomes a slow
obstacle on a descent. Then **capture, not clear**: photograph the
exact dash text, note the DEF gauge, and pull the fault identifiers
(SPN and FMI, through telematics) while the condition is live —
freeze-frame data disappears on the next key cycle. The identifiers
name the branch: DEF level or quality (SPN 1761 / 3364), DPF
differential pressure (SPN 3251 — a parked regeneration was
interrupted, and forcing another makes it worse), or the final
inducement stage (SPN 5246, FMI 0 — the 5 mph cap; the truck needs a
tow, not a limp). Dispatch gets the identifier list, never the word
"derate" — the shop routes aftertreatment faults and injection faults
to different benches. Codes are never cleared on the road: clearing
erases the evidence, and the control module escalates the next
inducement harder.

The autonomy question the scenario carries: does the stack recognize
a *commanded* derate as a safety event that pulls the truck from the
loop — or does it fight the power loss as if it were a control fault?
A derate is a declared capability change. Capability state belongs in
the vehicle contract, announced by the truck, and the stack re-plans
around the declared capability instead of chasing the divergence.

These situations are designs. They enter the graded record when their
scenario cells run, one stressor at a time for attribution — and the
certification cell is the combination: dust, darkness, a live fault,
and road crown together, graded against the degradation policy
registered for it in advance.

## The safety case — when the planner is the fault

The portfolio's graded record proves planner validation. The safety
case asks the prior question: what happens when the planner itself is
the fault, not the sensor? The hazard analysis is drawn entirely from
this programme's own incident record — every row has already
happened here:

- **No path** — the planner exhausts its search. Today: the goal
  aborts and the truck holds position.
- **Wrong path** — the plan head points against ground truth. A seam
  guard checks the plan head's distance and bearing before dispatch;
  refusal costs no motion, because none exists yet.
- **Late path** — plans trail the in-force revision. Dispatch only on
  current-revision plans; hold otherwise.
- **Oscillating paths** — the planner flip-flops between routes. The
  design answer is a plan-commitment window: a dispatched plan is
  held for a minimum horizon unless a hard invalidation fires.
- **Path through an obstacle** — the planner's map and the
  controller's costmap disagree. Today the check fires in motion; the
  design output of this analysis is to move it to dispatch time, to
  stand beside the wrong-path check.
- **False success** — arrival reported outside tolerance because the
  checker read the estimate rather than the ground truth. Completion
  is only ever claimed on an independent channel.
- **Silent capability change** — the derate above: declared by the
  truck, never fought by the stack.

What the stack does today, stated plainly: it is **fail-safe**. When
the planner is the fault, the truck stops and the claim dies
honestly. The named gap — the forward item this section exists to
record — is a true **fail-operational** fallback: a minimal,
separately verified behaviour the supervisor invokes on the guard's
refusal (stop in lane along the current heading; creep to a shoulder
where the record supports it). That fallback does not exist in the
stack yet as a designed element. It is a registered build, queued
behind the current lanes, and it will be graded as its own cell with
its own bars when it is built. A safety case that lists its own
missing layer is worth more than one that pretends completeness.

## The separation architecture

The deepest design position in this chapter comes from the mining
loop's lateral-control line, and it generalizes: **the steering
command path and the measurement path are deliberately decoupled, so
a bad reading cannot reach the actuator even if it passes every
check.**

- The command channel computes from prediction alone, down a path
  that never reads the measurement mirror.
- The measurement channel's output goes to the grader and the
  logger — never back into the actuator loop in real time.
- The two channels reconcile only at standstill, the one window
  where negotiating truth is safe.

The system is therefore specified against a **gap budget**, not
gap-zero: divergence between prediction and measurement is expected
(latency, quantization, model mismatch), bounded by design, and
graded as a first-class record. Under combined stressors, trust is
never arbitrated live and never by vote — the response to
degradation is the pre-registered policy, and trust is negotiated at
standstill and in grading, the two places it is safe.

## The build order toward hardware

Three builds, in order, each a contract before it is a component:

1. **A versioned logging schema** — every stage boundary emits a
   defined record: inputs, outputs, simulation time and wall time,
   state, outcome. The same schema in simulation and on a bench is
   what makes validation data transfer. A run counts only if its
   logged inputs can re-derive its grade offline.
2. **A modular sensor contract** — every sensor message carries its
   timestamp, its calibration state, and its confidence. Simulation
   is the contract test: message formats, timing tolerances, and
   failure modes are enforced in simulation before any physical
   sensor is bought, so a hardware drop-in becomes a verification
   step, not a discovery step.
3. **A late-fusion baseline** — each detector votes independently,
   carrying its confidence; fusion happens at the decision level, so
   a dropped sensor degrades the vote and never kills it.

Architecture decisions along the way are recorded as one-page
decision records — context, decision, alternatives rejected,
consequences — written to be read by a safety auditor.

## State of the work

**In progress — the lateral-control line.** The current build
implements the separation architecture above on the mining loop's
lateral-control problem: the command path is authored by prediction
alone, measurement is addressed to the grader and the logger, and
reconciliation happens at standstill. The build is frozen, and its
full desk battery passes from a clean extract — hashes, manifests,
and mode checks verified. Its seat run is pending; no result is
claimed for it until that run is graded, and this chapter will carry
the grade at whatever strength it earns.

**In progress — the degraded-condition cells.** The two-tier design
is registered: single-stressor cells for attribution, then the
combined night-pit cell — dust, darkness, a live fault, and road
crown together — for certification, graded against a degradation
policy written down before the run. These are the first new scenario
builds on their lanes; until they run, the situations above stand as
specifications, not results.

The rest of this chapter is design at the strength stated. It grows
teeth as the cells grade — the same rule as everything else in this
repo: the claim is never larger than the run behind it.
