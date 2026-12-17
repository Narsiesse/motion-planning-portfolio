# PID control — plain-words explainer

Study material for the PID control project (programme map
row 6). Read this first, run the notebook second, then come
back to the questions at the end. The questions are yours to
answer in your own words, in your own time — there are no
answers in this file, on purpose.

## The core idea, in plain words first

A path has been planned. The vehicle is supposed to be *on*
it. At any moment it usually is not — it is a little to one
side. That sideways gap is the **cross-track error**.

PID is three ways of reacting to that gap, added together:

- **P — react to how far off you are *now*.**
  Big gap, big steering correction back toward the path.
  Small gap, small correction. It is the plain instinct:
  steer back in proportion to how far off you are.
- **D — react to how *fast* the error is changing.**
  If the gap is closing fast, you are already coming back —
  ease off, or you will shoot past the path and owe a
  correction the other way. If the gap is opening fast,
  something is pushing you off — push back early, before
  the gap is big. D is what stops the correction itself
  from becoming the next problem.
- **I — react to the error that *keeps hanging around*.**
  If a small gap just will not die — the vehicle cruises
  parallel to the path, slightly beside it, second after
  second — P sees only a small error and answers with a
  small correction, forever not quite enough. I adds the
  error up over time. The pile grows until the correction
  is finally big enough to close the gap for good.

Each reaction has a **gain** — a knob (`Kp`, `Ki`, `Kd`)
that sets how much that reaction counts. **Tuning** is
turning those knobs until the measured tracking is good.
There is no formula that hands you the right gains for a
new vehicle; there is a method for finding them (below),
and the gains you find belong to that vehicle, that speed,
that setup — not to PID in general.

One more piece of the picture: the controller does not run
once. It runs many times a second — in the notebook, 20
times a second — measure the error, compute, steer, measure
again. Control is a loop, not a decision.

## Where PID sits in the stack

Top to bottom, a self-driving stack is roughly:

1. **Perception** — what is around the vehicle.
2. **Planning** — decide where to go: the path.
3. **Control** — make the vehicle actually follow that
   path. **PID lives here.**
4. **The vehicle** — steering, throttle, brakes, physics.

Most of this portfolio so far is layer 2: planners that draw
routes and checkers that judge them. This project is the
first one in layer 3, and the join between the layers is
the point: **a plan is a line; control is what the wheels
do about the line.** The gap between the drawn path and the
driven path is tracking error, and it belongs to the
controller, not the planner.

That gap is not new to you. It is the same quantity you
have already met twice in your own work, under other names:

- The **look-ahead follower errors** you measured when a
  follower chased a planned path — how far the driven line
  sat from the planned line is cross-track error, whether
  or not the follower was a PID.
- The **back-up drift** you named — a vehicle in reverse
  wandering off its intended line is the same story with
  the geometry turned around: an error that grows unless
  something keeps measuring and correcting it.

PID is the classic something. Naming it, building it, and
tuning it turns "the follower drifted" from an observation
into a quantity with three knobs you can reason about.

## The tuning method, in plain words

The method is the same discipline as your planner tuning —
nothing here is new except the knobs:

1. **One knob at a time.** Start with P only. Add D and
   change nothing else. Add I and change nothing else.
   If two knobs move in one step, the improvement (or the
   damage) has two suspects and you have learned nothing
   you can use.
2. **Prediction before the run.** Say, in advance, what
   the change should do and *which measure* should move.
   D is judged on the swings; I is judged on the error
   that hangs around at the end. A prediction written
   afterwards is a story, not a prediction.
3. **Measure, do not eyeball.** Three numbers every run:
   RMSE (the typical error), max error (the worst moment),
   and the mean error over the last stretch (the lingering
   offset). A plot can look better while a number got
   worse; the numbers settle it.
4. **Log it.** Setting, the one change made, the
   prediction, the measured result — one row per run. The
   log is what turns knob-turning into tuning: six weeks
   later it says what you tried, what you expected, and
   what happened, without relying on memory.
5. **Run one deliberately bad setting.** A gain far too
   high does not track "even better" — it oscillates,
   each correction overshooting into a bigger error the
   other way. Seeing that failure measured, in a plot you
   produced, is how you learn to recognise it in the wild.

That is the whole art Fridman pointed at in Lecture 4 —
"the art is in the hyperparameter tuning." The art is not
guessing magic numbers. It is this: isolate, predict,
measure, log, repeat.

## What the notebook's plant is — and is not

The simulated vehicle is a kinematic bicycle model at one
fixed speed, in a flat, empty world with no sensor noise,
following a smooth double lane change. One imperfection is
planted: a small constant steering bias, which the
controller cannot see — that bias is what gives the I term
something real to defeat.

Named limits, so the numbers are never over-read: no speed
control, no noise (real derivative terms fight noise and
usually need filtering), no tyre slip or steering lag, and
the error is the vertical gap to the path, which matches
true perpendicular distance only while the path's slope is
gentle. The tuning *method* survives all of that. The
specific gains do not transfer — they were tuned on this
plant, and a different plant starts the log again.

## Explain-back questions

Answer these in your own words when you are ready. Short
is fine. If a question stumps you, that is the finding —
it names the piece to re-study.

1. In one sentence each: what does P react to, what does
   D react to, and what does I react to?
2. The vehicle is cruising parallel to the path, half a
   metre to one side, and staying there. Which term is
   built for exactly this fault, and why can't P fix it
   alone?
3. Why does the tuning walk add D before I — what do you
   learn from the PD stage that you would not learn if
   all three gains went on at once?
4. A run's error plot swings side to side across the path
   and never settles. What is the name of that failure,
   which knob is the first suspect, and which way would
   you turn it?
5. Why is the prediction written *before* the run, and
   what goes wrong with the tuning log if predictions are
   filled in afterwards?
6. Stage 3 is judged by the last-5-seconds error first,
   not the headline RMSE. Why is that the fair measure
   for the I term?
7. Where does PID sit relative to the planner, and in one
   sentence, what is each layer's job?
8. The notebook's tuned gains are moved to a vehicle twice
   as heavy, driving twice as fast. What carries over and
   what has to be done again — and why?
9. What does the planted steering bias stand in for in a
   real vehicle, and why was it put in the plant instead
   of being told to the controller?
10. Connect it back: the look-ahead follower errors you
    measured earlier and the back-up drift you named —
    what single quantity were you looking at in both
    cases, and what would a PID have been doing about it?
