# Hardware Feasibility Appendix — A Rigid-Frame Haul-Truck Loop in Simulation

**Date:** Dec 31, 2026 · **Status: feasibility study. Not deployment.** This appendix maps
the path from a graded simulation loop to the hardware interfaces that loop would need.
It claims no hardware, no vehicle work, and no operational service. Someone still has to
say yes. It is an appendix, graded as a document; it gates nothing.
**Authorship:** Built with AI assistance, openly acknowledged. Every load-bearing decision
and ruling in the underlying record is the author's.

> **Pre-registered completeness prediction.** Every one of the five layers below —
> sensing, drive-by-wire, compute, power, safety — will carry (i) a **named interface**,
> (ii) a **budget** with every figure labelled **[SOURCE]** (external publication or
> datasheet), **[RECORD]** (our own measured or graded record), or **[DESK ESTIMATE]**
> (desk arithmetic, assumptions shown), and (iii) a **named failure mode** with its
> safe-state outcome. At least three of five layers will carry an externally sourced budget
> figure. Three mining stress lines are pre-registered with it: an alternative localization
> path for degraded satellite positioning, mounting and filtration lines for dust and
> vibration, and deep-cold lines for battery chemistry, condensation on optics, and cold
> actuator response. The grade at the bottom is written against this prediction; misses stand.

## Basis of record

| Element | Figure | Class |
|---|---|---|
| Graded simulation legs | **300 m** legs on a **15 m** haul road at **2% cross slope**; both test cells completed the full leg in the latest graded run | [RECORD] |
| Road going forward | A two-way crowned section of **26.25 m** adopted as the standard configuration | [RECORD] |
| Simulation stack | A standard open-source navigation stack with **zone polygons carried as priced cost** in the planner's costmap, and safety authority held by a supervisor that is the sole motion-command publisher by design | [RECORD] |
| Lateral standing | The lateral-stability problem is **not solved**: peak heading deviation 12.7°–14.9° against a 10° bar across the graded line; lateral error inside its 3 m bar. This appendix does not close it | [RECORD] |
| Localization standing | The graded runs run on **ground-truth pose**. No field localization system is part of the graded record; the alternative path in Layer 1 is design-level and labelled as such | [RECORD] |
| Degraded-condition simulation evidence | GPS loss (drift/stale/loss/recovery): **77 steps, 22 waits, 0 hits, resume 0.20 m** — safety paid in waits. Dead reckoning through a satellite outage: **54 steps, 0 waits/hits, max error 0.62 m** — conditional on encoder quality. Pose offset: **0.30 m all pass; larger offsets north only** — direction matters. Obscured-edge weather: **clear 55 steps to snow 113, detected 2.83 m, 0 hits**. Stale map: **corrected 55 moves, 0 hits; naive 4 hits**. Traction / load: **23.0 s baseline to 52.5 s** under the hardest configuration, **0 hits** — time pays for friction. Mixed hazard: **super-additive interaction (+15); naive 1 collision**. Regression **14/14 PASS**, grade **(a)** | [RECORD] grid-simulation process evidence only — **not hardware, field, or equivalence evidence**. Planner-level results: they evidence failure-mode *behaviour*, and do not upgrade the design-level alternative path below |
| Dust programme | A researched fault register and prevention register for dust — inside the machine (cabinet, intake, cooling) and between the machine and the world (airborne clouds, fouled windows) — with scenario families specified for each; researched and specified, not yet built | [RECORD] |
| Operating case | An open pit in a northern setting: walls that occlude satellites, unpaved roads whose dust state follows a dryness calendar, and deep cold of the **−41 °C class** | [RECORD] |

**The platform class.** A rigid-frame haul truck of the largest surface-mining class:
mechanical drive, electronically controlled diesel engine, hydraulic steering and
braking, 24 V electrical system. Trucks of this class are the native platform of
production autonomous haulage — factory-supported autonomy kits exist for the class — so
the feasibility question here is narrower than "can this class be automated." It is:
what interfaces does this programme's graded stack presuppose, and what do they cost in
budgets and failure modes? The contracts below are written for the hostile case — dust,
occlusion, and deep cold — because that is the operating case.

---

## Layer 1 — Sensing

| Element | Commitment |
|---|---|
| **Named interface** | (a) One 360° 64-beam-class lidar, elevated centre mount, primary near/mid-field — the production kit's unit for this class draws **2 A @ 24 V** [SOURCE: production AHS specifications for this truck class]; (b) forward and corner **76.5 GHz scanning radars**, the all-weather channel, **1 A @ 12 V** per unit [SOURCE: production AHS specifications]; (c) cameras behind heated windows for classification and remote viewing; (d) satellite positioning + inertial unit as the primary positioning channel, with the alternative path below; (e) wheel odometry off the vehicle bus. Hardware time sync across all feeds — a named requirement; our own graded history is a record of what unsynchronized or unstarted clocks cost. A **declared filtration state** per truck (intake restriction, cabinet pressure, window fouling, season class) is produced by the truck and read by the supervisor every cycle [RECORD]. |
| **Budget** | Forward detection: the **radar channel alone** holds a truck-sized target at **≥ 120 m** [DESK ESTIMATE: 40 km/h loaded on grade = 11.1 m/s; ≈ 0.35 s latency chain ≈ 3.9 m; ≈ 1.2 m/s² loaded braking on grade ≈ 51 m; total stop ≈ 55 m; 120 m ≈ 2.2× margin — the requirement sits on radar because the dust record says lidar range can fall by **more than half** in extreme dust [SOURCE: peer-reviewed dust-perception record]]. Satellite positioning: production receivers for this class are specified **< 1 m with base-station corrections** [SOURCE: production AHS specifications] — a corrected-coverage figure; the pit floor is not all corrected-coverage. Perception latency ≤ 150 ms [DESK ESTIMATE]. **Simulation-side evidence for the surface-dependence inside this budget [RECORD]:** a graded degraded-condition regression (**14/14 PASS**, grade **(a)**) ran traction / load / trailer at **23.0 s baseline to 52.5 s** under its hardest configuration, **0 hits** — time pays for friction. Its conditions were ice and load, not unpaved mining surfaces: the transfer to this budget's braking figure is an **analogy, labelled as one**, at grid-simulation process evidence class — **not hardware, field, or equivalence evidence**. |
| **Failure mode** | Dust cloud → lidar range collapse and ghost returns; radar carries detection, threshold decisions (slow line, stop line) belong to the controller, safe state is a **held truck**. Window fouling → the documented ladder: clean, validate recovery, slow, pull over [SOURCE: published operator safety record, on-road, mechanism transferred and labelled]. Satellite loss → the alternative path below. No single sensor failure leaves the truck moving on an unobserved path. **Simulation-side evidence for the satellite-degradation lines [RECORD]:** the same regression ran satellite drift/stale/loss/recovery at **77 steps, 22 waits, 0 hits, resume 0.20 m** — safety paid in waits; dead reckoning through an outage at **54 steps, 0 waits/hits, max error 0.62 m** — conditional on encoder quality; and pose offset at **0.30 m all pass, with larger offsets passing north only** — direction matters. **Simulation-side evidence for the perception-degradation lines [RECORD]:** obscured-edge weather ran **clear 55 steps to snow 113, detected 2.83 m, 0 hits**, and a stale-map build ran **corrected 55 moves, 0 hits, against the naive policy's 4 hits**. That evidence is planner-level grid-simulation process evidence, as its own document fences it — **not hardware, field, or equivalence evidence** — and it supports the failure-mode *behaviour* specified here (coast, wait, controlled degradation). It does not upgrade the alternative path below from design-level: the graded record runs on ground-truth pose [RECORD]. |

**Alternative localization path (for degraded satellite positioning).** Pit walls
occlude satellites and reflect their signals; canopy at the pit's edge does the same.

| Element | Commitment |
|---|---|
| **Named interface** | **Surveyed-feature matching**: lidar (radar in dust) matched against a surveyed feature set in the truck's map — bench crests and toes, berm and fence lines, load/dump geometry, and the programme's own zone polygons [RECORD] — fused with inertial and wheel odometry in a dead-reckoning coast, kept current by a delta-only live-map feed whose updates are acknowledged per truck, with a 12-hour staleness bound [RECORD]. |
| **Budget** | Coast holds lateral uncertainty **≤ 1.5 m** for **≥ 120 s** before the safe state is forced [DESK ESTIMATE — lane-share arithmetic on the graded road width; no field figure exists in our record and none is borrowed]. **Standing:** design-level — the graded record runs on ground-truth pose [RECORD]. **Simulation-side evidence, carried at its limit [RECORD]:** the graded degraded-condition regression (grade **(a)**) exercised exactly this behaviour at planner level — satellite loss with wait-and-resume (**resume 0.20 m**, safety paid in waits), dead reckoning through an outage (**max error 0.62 m**, conditional on encoder quality), pose offset (**0.30 m all pass; larger offsets north only**). Those are grid-simulation results about how a planner *behaves* when positioning degrades; they are **not** a graded localization system, and they do **not** move this path off design-level. |
| **Failure mode** | Stale feature set or feature-poor stretch → match confidence falls → creep, then a **controlled stop in place**, reported with its cause. Which channel is carrying positioning is a declared state, never a silent substitution. |

**Mounting and filtration (dust and vibration).** Sensor heads in **pressurized
enclosures** (filtered intake, pressure held at **≥ 25 Pa** with alarm on loss [SOURCE:
pressurized-enclosure standard]), per-sensor cleaning nozzles and air curtains with
post-clean validation [RECORD], vibration-isolated mounts with a named inspection
cadence, dust-tight connectors [RECORD]. Pressurization loss beyond a stated dwell →
the affected sensors are declared degraded and the fouling ladder owns the truck's speed.
Intermittent faults that come and go with weather, washing and vibration are dispositioned
as *suspect dust/vibration*, never as *no fault found*, in dust season [RECORD].

**Cold line — condensation on optics.** Heated sensor windows, sealed enclosures, and a
**pre-start optical self-check** (the same return-density instrument that detects fouling
detects frost and condensation film). A film at cold start withholds readiness until the
heating cycle clears it and the check re-reads clean; a film forming en route enters the
fouling ladder. Heating draw is carried in Layer 4's estimate [DESK ESTIMATE]; no sourced
figure for condensation clearing time on this sensor class was found, and none is invented.

## Layer 2 — Drive-by-wire

| Element | Commitment |
|---|---|
| **Named interface** | The truck class's **SAE J1939 networks**: engine requests via the standard torque/speed command message at its **10 ms update rate** [SOURCE: J1939 documentation summaries]; retarder and service-brake coordination through their controllers. Steering through an electro-hydraulic interface added **in parallel with** the stock steering path; service brake through electronically controlled proportional valves with the stock pedal path intact and an independent backup chain. A drive-by-wire supervisor enforces command timeout — silence expires commands, it never holds them [SOURCE: production drive-by-wire kit practice]. |
| **Budget** | End-to-end, sensor-to-actuation-pressure, **≤ 850 ms**, of which the actuation share is ≤ 500 ms [DESK ESTIMATE — composed of bus/supervisor cycle ≈ 50 ms class and warm-oil hydraulic valve response ≈ 100–300 ms class, both desk estimates: no sourced valve-response figure for this truck class was found, and none is invented]. Engine-command continuity is a monitored quantity: silence releases the request after ~2 missed update periods [SOURCE: J1939 summaries]. **Bench evidence at this interface class [RECORD — virtual-bus bench, not a vehicle]:** a graded bench programme at this boundary returned estop propagation **0.004 s**, drop-burst command zeroing **0.230 s**, an 11,045-frame clean bus run, and a 428/428-frame zero-gap join; disarm budgets in the latest packs were derived from actuator constants rather than inherited. It proves the interface class's behaviour is understood and graded; it proves nothing about a physical truck. |
| **Failure mode** | Command-stream interruption → engine released to idle by the protocol's own silence rule, watchdog expires the last command, hydraulic authority returns to the stock manual path, controlled stop. Bus degradation is detected by frame-gap/reject monitoring before the truck moves on stale commands. No failure in this layer has "keep driving" as its safe state. |

**Cold line — actuator response in extreme cold.** The hydraulic fluid is part of the
interface: an **arctic-grade synthetic fluid** plus reservoir heating and a warm-up
procedure are fitted equipment, and a cold-soak self-check (commanded small-signal
response read back) gates readiness. Pump start-up viscosity limit **≈ 1,000 cSt**
[SOURCE: low-temperature hydraulics practice record]; standard mineral oil reaches
**≈ 5,000+ cSt at −30 °C — do not operate** [SOURCE: Canadian cold-weather hydraulics
guide]; a synthetic arctic grade stays usable to **≈ −35…−40 °C** [SOURCE: hydraulic
fluid engineering guide]. At the −41 °C design ambient, readiness is declared on
*measured oil state*, not elapsed time [DESK ESTIMATE as a requirement choice].
Cold-soaked hydraulics — pump cavitation, sticking valves, late and uneven actuator
response [SOURCE: practice record] — are answered by refusal: no readiness, and a working
truck that loses hydraulic temperature re-enters the warm-up state with its speed
authority withdrawn.

## Layer 3 — Compute

| Element | Commitment |
|---|---|
| **Named interface** | One ruggedized industrial compute platform in a sealed, pressurized enclosure (the dust discipline of Layer 1 extends to the cabinet — cabinet dust build-up, hot-running systems and corroding connections are a documented failure family for this truck class [RECORD]), vehicle-powered with transient protection, vehicle-bus ports down to Layer 2 and sensor I/O up to Layer 1 [SOURCE: industrial compute platform datasheet]. It hosts the already-graded simulation stack. A physically separate safety controller owns Layer 5 — the autonomy computer never supervises itself. |
| **Budget** | Platform envelope **−40…+70 °C**, sealed to IP67, **6.8 Grms** vibration, 248 TOPS at 75 W module power [SOURCE: platform datasheet]. **The cold line, stated exactly:** the design ambient is the **−41 °C class** [RECORD] — **one degree below the platform's rated floor**. The contract therefore requires enclosure heating and cold-start preconditioning rather than adopting the envelope as sufficient. **Inherited debt, named:** no site temperature was ever logged in our record — the thermal envelope is a **requirement choice, labelled as such** [DESK ESTIMATE as a requirement choice], here as in the companion shuttle appendix. |
| **Failure mode** | Summer heat → load shed in a fixed order, then a controlled stop rather than a mid-leg degradation. Cold soak below the rated floor → no self-start of the drive function; readiness only after heating and self-check inside the envelope. Compute hang → owned by the Layer 5 watchdog. Cabinet pressurization loss → declared-state detection and a *suspect dust* disposition, acted on as a trend before the first communications error [RECORD]. |

## Layer 4 — Power

| Element | Commitment |
|---|---|
| **Named interface** | The truck's **24 V electrical system** through an **ignition-controlled, isolated DC-DC converter** onto a dedicated autonomy bus (compute, sensors, cleaning and pressurization, heating, drive-by-wire, safety controller). Isolation is the contract's core: the autonomy bus can fail or be switched off without touching the stock truck, and the truck remains a truck. A **heated, insulated battery enclosure** for the bus's ride-through capacity is part of the interface; battery temperature and charge state are declared states. |
| **Budget** | Autonomy-bus draw **≈ 400 W continuous, ≈ 800 W peak** [DESK ESTIMATE, composed of: compute ≤ 75 W [SOURCE: platform figures]; production-class lidar 48 W and radars ≈ 12–25 W [SOURCE: production AHS specifications]; cameras, cleaning, pressurization, and the heating loads ≈ 150–250 W [DESK ESTIMATE]. **Inherited debt, named:** composed draws are desk estimates unless sourced for this vehicle class — two unit draws are sourced above; the composition around them remains an estimate]. At 24 V: ≈ 17 A continuous on a fused dedicated branch. |
| **Failure mode** | Brownout beyond ride-through → *announced* shutdown; the safety controller sees the heartbeat die and executes the Layer 5 stop while command timeouts expire. Total bus loss → engine requests released by protocol silence, stock manual paths intact; the worst case for the vehicle is "the kit is off." |

**Cold line — battery chemistry.** Sealed lead-acid delivers **≈ 70–75% of rated capacity
at 0 °C and ≈ 40–50% at −18 °C** [SOURCE: manufacturer-data summaries]; chamber testing
without temperature-compensated charging reads **1–2% at −40 °C**, and a military test
record reads **≈ 10% at −35 °C, practically zero at −40 °C** [SOURCE: cold-chamber and
military test records]. The spread is the finding: **an unheated lead-acid bank at
−41 °C is not a power source, it is a load** — so ride-through is sized on the heated
enclosure's held temperature, not on nameplate capacity [DESK ESTIMATE as a requirement
choice]. Charge state is held high by procedure: a charged electrolyte freezes near
**−60 °C**, a discharged one near **−7 °C** [SOURCE: standard reference table]. A
cold-soaked bus announces its state and the drive function does not start; a bank found
frozen is removed from service, never charged frozen.

## Layer 5 — Safety

Supervised operation is this programme's frame: zones identified before any operation, a
controller watching the fleet whose job is exception handling, feasibility first. In this
world the safety layer is the zone system, the stop devices, and the control room, with
the truck's own chain as the last link. It is architecturally separate from Layer 3 and
is non-negotiable.

| Element | Commitment |
|---|---|
| **Named interface** | (a) The **autonomous operating zone** as fenced authority: autonomy enabled only inside the surveyed zone set, with segregated crossings, caution polygons at creep speed, and positive-communication entry [RECORD]. (b) **Personal stop devices**: everyone inside the zone carries a stop transmitter that stops all autonomous machines in the area — production practice for this class, at **919 MHz** [SOURCE: production AHS record]. (c) The **control-room stop path** on an independent link — the human exception-handler is part of the interface [RECORD]. (d) An **independent on-truck safety controller**: watchdogs on the compute heartbeat and the command stream, authority over the drive-by-wire enable line and the backup brake chain. (e) **Communications loss → controlled stop**, the production pattern [SOURCE: industry explainer record]. |
| **Budget** | On-truck stop chain **≤ 100 ms** [DESK ESTIMATE — to be bench-measured before any vehicle step, not claimed as measured]; message-path bench reference **0.004 s** on the virtual bus [RECORD]. Watchdog heartbeat declaration ≤ 500 ms [DESK ESTIMATE]. Zone authority fenced in the safety controller: the Layer 1 design-speed envelope on haul roads, creep speeds inside caution polygons [RECORD]. The live-map data the safety layer trusts carries a **12-hour staleness bound** with per-truck acknowledgement [RECORD]. The production stop-device pattern is published without a latency figure; none is invented here. |
| **Failure mode** | Any single failure — compute, bus, sensor, communications, power — resolves to one safe state: autonomy disengaged, commands expired, truck stopped, zone state reported. An unannounced person in the zone is the top-severity arrival — the incident record concentrates exactly where manual traffic crosses the autonomous route [RECORD]. The watchdog's own failure drops the enable line; it cannot fail silently into permission. The most local human authority wins any override conflict, and the event is logged. **Simulation-side evidence for the compounding-fault shape of this cell [RECORD]:** a graded mixed-hazard build (grade **(a)**) ran two hazards arriving together: the interaction was **super-additive (+15)**, the naive policy took **1 collision**, and the waiting policy bought back margin at **0 collisions** — hazards compound, and the safe state's price is time. Grid-simulation process evidence only — **not hardware, field, or equivalence evidence**. |

---

## Completeness grade — against the pre-registered prediction

| Layer | Interface | Budget | Failure mode | Verdict |
|---|---|---|---|---|
| 1 Sensing | ✔ — incl. alternative localization path and mounting/filtration as their own contract elements | ✔ (sourced production figures + dust record; 2 desk estimates with arithmetic) | ✔ | **COMPLETE** |
| 2 Drive-by-wire | ✔ | ✔ — the composed latency is a **desk estimate in full**; no sourced valve-response figure for this class exists in the pass | ✔ — incl. the cold-actuator line | **COMPLETE on elements, weakest on sourcing** |
| 3 Compute | ✔ | ✔ — design ambient sits **1 °C below the platform's rated floor**, stated, with a heating contract | ✔ | **COMPLETE, miss standing** (no measured site temperature exists in the record — inherited debt) |
| 4 Power | ✔ | ✔ — composed draw is a **desk estimate** around two sourced unit draws (inherited debt) | ✔ — incl. the battery-chemistry line | **COMPLETE on elements, weakest on sourcing** |
| 5 Safety | ✔ | ✔ (production pattern sourced; on-truck chain desk-estimated) | ✔ | **COMPLETE** |

Mining stress lines: alternative localization **met** (own contract element, standing
labelled design-level); dust/vibration mounting and filtration **met**; the three cold
lines — battery chemistry, condensation on optics, cold actuator response — **met**, one
in each layer they touch. Sourcing sub-prediction (≥ 3 of 5 layers with an externally
sourced budget figure): **met — all five layers touch sourced figures**, with the honest
note that Layers 2 and 4's headline budgets remain desk estimates. **Overall: COMPLETE
against the pre-registered bar, with three misses standing:** the thermal envelope is a
requirement choice, not a measured site range; the composed power draw and command
latency are desk estimates; and the alternative localization path is design-level — the
graded record runs on ground-truth pose, and nothing here upgrades that.

This appendix is not a deployment plan, a procurement list, or evidence that any hardware
exists, was purchased, or was fitted. It is the interface map a supervised feasibility
conversation starts from — the path shown, the destination unclaimed.

---

**Amendment — Dec 31, 2026.** At the author's catch, the graded degraded-condition
simulation evidence (the GPS loss, GPS EKF, and localization builds; the weather and
stale-map builds; the traction build; the mixed-hazard build) is now cited behind the
lines it supports — the alternative localization path and Layer 1's satellite-degradation
lines, Layer 1's perception-degradation lines, the surface-dependence inside Layer 1's
budget, and Layer 5's compounding-fault lines — with the matching citation added to the
basis of record. The evidence is carried at its own class — planner-level grid-simulation
process evidence, not hardware, field, or equivalence evidence — its trades stand, and
the traction transfer is labelled an analogy. The citations support failure-mode
behaviour only: the alternative path remains design-level, because the graded record
runs on ground-truth pose. No budget, grade, or other layer changed.
