# Behaviour layer on Run 2 — the wait driver, already inside (instalment 2)

## Whose words govern

His, Nov 13, 23:17 — the second instalment of the wait-driver decision tree:

> If the wait driver has entered the yard and an exit driver is on the way out, the entry driver waits for the exit driver to make the first left turn and straightens out pointing perpendicular to the avenue. Then the entry, if safe, moves forward slightly to anticipate the exit driver's combo will come close to entry driver's trailer. Then once exit driver passes by entry driver, the entry driver moves forward more to make more room for exit driver's wide left turn to exit out gate, and also the entry driver adjusts his forward path — veers right more — if it is safe and possible to avoid exit driver. Then once safe, entry driver resumes his yard turn to park in a bay designated by the shipper.

His test language for it (23:21): which is a fail or a success, the condition running, and the fallback. All four are scored below in his terms.

Instalment 1 (the driver still AT the gate: pause, confirm no exit in progress, wait or enter) is the gate-hold case the earlier builds solved. This build is the next case in his tree: the entry driver is **already inside**.

## The staging

- The enterer is stopped at **entry step 14, (105.3, 61.1)** — the very pose the recorded collision frame caught him at, in the yard past the gate.
- The exit rig drives the **wide (encounter) line** out of B7 to the target 100 ft out.
- Context the scan adds: sitting still **anywhere on entry steps 13–26 gets touched** by the wide line (first touches from t=164 down to t=132). The whole descent from the gate is the band the exit combo sweeps. Step 27 is the first clear pose, at 0.06 m.

## What ran

**Baseline — the old way (frozen at step 14):** the exit trailer reaches him at **t=146. FAIL.** Same spot as the recorded frame, new line.

**His choreography:**
- **t=90** — the exit rig straightens north on its east-side leg (exit step 90, (129.3, 37.0), heading 78°, perpendicular to the avenue). The creep opens.
- **Creep** — 12 steps forward down his descent, at a driver's pace (1 step per 3 ticks), every step gated: at least 0.30 m of air at that moment, or he holds.
- **t=128** — the exit rig is committed into its wide left (heading past 150°): passed by. The **advance + veer** opens.
- **Advance** — the full 10 steps, with the veer: his remaining line shifts **1.2 m right of his heading**, ramped in over 8 steps, every shifted pose checked for air and for corners off the road. Done at t=149.
- **Resume** — he drives the veered line to STOP. The veer is held to the end, so his final stop is (68.2, 45.1) — 1.2 m right of the plain STOP point.

**Result: minimum separation 0.41 m at t=135, no touch, no corner off the road. PASS.**

**The follower** (the project's Days 17–18 driver, look-ahead 2) then drove the choreographed path *in lockstep with the choreography clock* — it may only aim where the choreography has reached, so the wait, the creep and the advance all bind it:
- 205 ticks, **reached STOP: yes**; biggest error **2.49 m**; final error **0.52 m**.
- The driven rig, re-checked against the exit rig on the same clock: **minimum separation 0.21 m at t=135, no touch, nothing off the road. PASS** — and the finding, stated plainly: the follower's tracking error ate half the plan's margin at the closest moment. The plan passes at 0.41 m; driven, 0.21 m.

## His four terms, scored

- **Condition running:** the exit combo never touches the entry rig — checked at every tick, both rigs as full rectangles.
- **Success:** the exit rig cleared the gate, the enterer was never touched, he repositioned only when the gate said safe, and he resumed to STOP. Met, in the plan and driven.
- **Fail:** any touch. The frozen baseline is the portrait (t=146); this build's first attempt is the second portrait (t=132, below).
- **Fallback:** a refused step means he does not move — the hold is inside every gate. It fired in the first attempt's advance (five refusals ended it). Never squeeze past, never back out blind — his ladder from the first tree stands behind it (city horn, highway horn, both stop, walk over).

## The build's own history (knobs turned, his beats never changed)

- **Attempt 1 — FAIL, kept on the record.** The pass was judged on the exit *tractor* reaching the enterer, and the creep was capped at 8 steps. He was stranded mid-band when the trailer sweep arrived: **touch at t=132**. A driver judges the pass by the whole combo, and the band is 14 steps long — the cap was the build's invention, not his.
- **Attempt 2 — invalid, caught before it counted.** The creep ran uncapped at full speed and ate the whole route, so the advance and the veer never fired; and the follower check mapped the follower's marks back by path index alone, teleporting the driven rig to STOP and "passing" it with a meaningless 24.86 m. Both caught on review and rebuilt.
- **Attempt 3 — the standing run.** Creep pace 1 step per 3 ticks, advance 1 per 2; the pass fires when the exit rig commits into its wide left (heading ≥ 150°) or its trailer centre passes west of the wait spot — whichever comes first. The follower runs gated, in lockstep.

The knobs are the paces and the pass trigger — build parameters. His five beats and their order were never touched.

## Limits

- One staging (step 14), one sync (the exit starts as the enterer waits). The scan says the band is steps 13–26; other wait spots in the band are the same problem at different times, not yet run.
- The enterer starts already inside, per his premise. Getting him *to* step 14 under traffic is instalment 1's ground.
- "Parks in the designated bay" is run as far as STOP — the back-in to a bay is the entry build's own last segment, not re-run here.

## Q&A

**Q1. Why stage the enterer at step 14?**
Because that is where the recorded collision caught him — the same pose, a new line, and his own choreography as the fix. The scan also showed the whole descent (steps 13–26) is the swept band, so step 14 is not a cherry-picked worst case; it is the middle of the real problem.

**Q2. What does the creep actually buy him? His trailer is still behind him in the band.**
Time and drag. Every step forward drags his trailer 1 m further south behind him, and the sweep crosses each pose at a known time — creeping at a driver's pace from t=90, he is through the band's south end before the trailer sweep reaches it. The proof is the trace: frozen, he is touched at t=146; creeping on his beats, the closest the combo ever gets is 0.41 m.

**Q3. The follower's biggest error is 2.49 m but the pass still held at 0.21 m. How?**
The biggest error happens on the turns of his own path, where nothing is near him. At the one moment that matters — t=135, the closest approach — the driven rig happened to be tracking close, and the margin shrank from 0.41 m to 0.21 m instead of vanishing. That is luck's share, and it is reported as such: on another day the same error could eat the whole 0.41 m. The margin a plan needs is bigger than the follower's error at the meeting point, not bigger than its biggest error anywhere.

**Q4. What is this scenario, in one line?**
The waiting driver is not a parked obstacle — he is a driver. Given his own beats (wait for the straighten, creep, advance, veer, resume), the same meeting that produced the recorded collision passes with air to spare, in the plan and under the follower.

## The driver's note — the plan's margin is not the driven margin (Nov 14)

The staged run passed pose-perfect: closest separation 0.41 m, no
touch. Then the follower drove the same plan (look-ahead 2, from
Days 17–18) and the driven rig came within 0.21 m — the tracking
error ate half the plan's margin at the closest moment. His
Days 17–18 lesson, now measured inside an encounter: judge a plan
by the clearance the DRIVEN rig keeps, not the clearance the
drawn line promises. A plan that passes on paper by less than the
follower's known error has not passed.

