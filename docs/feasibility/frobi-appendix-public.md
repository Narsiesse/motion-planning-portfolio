# Hardware Feasibility Appendix — A Measured Shuttle Loop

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
> figure. The grade at the bottom is written against this prediction; misses stand.

## Basis of record

| Element | Figure | Class |
|---|---|---|
| Measured loop length | **10,903.5 m**, driven and adopted Dec 25, 2026 | [RECORD] |
| Graded simulation loop | **9,987.4 m** as built and graded; model metres never upgrade the measured claim | [RECORD] |
| Loop shape | Two sites joined by a public-road leg of ≈ 5.1 km each way; yard stages 787.4 m inside the graded model | [RECORD] |
| Final loop-legs check | **All 20 bars true** (yard pull-out/exit stages, zero lethal incursions) | [RECORD] |
| Ground truth | Yard geometry measured by calibrated pace (0.902 m/step on a taped cord) and tape — a hand-built survey net, not map data | [RECORD] |
| Localization standing | Worst-case error 1.42 m against a 1.0 m bar — **a real miss, standing**; this appendix does not close it | [RECORD] |
| Degraded-GPS / localization simulation evidence | GPS loss (drift/stale/loss/recovery): **77 steps, 22 waits, 0 hits, resume 0.20 m** — safety paid in waits. Dead reckoning through a GPS outage: **54 steps, 0 waits/hits, max error 0.62 m** — conditional on encoder quality. Pose offset: **0.30 m all pass; larger offsets north only** — direction matters. Regression **14/14 PASS**, grade **(a)** | [RECORD] grid-simulation process evidence only — **not hardware, field, or equivalence evidence** |
| Operating case | Night operation on a posted-50 km/h corridor (driven median ≈ 46.5 km/h), with two signalized intersections, one roundabout (traverse ≈ 28 km/h), a lit pedestrian crosswalk, trail crossings, bus stops, and a pressure-plate gate at each end of the loop | [RECORD] |
| Ambient temperature | **1–11 °C** on four dated occasions, Nov 29–Dec 20, 2026, day and night — including **2 °C at the end of a night gate leg** and **4 °C during the day film** — the measurement car's own display, incidental to other recordings | [RECORD] dated point readings only — **not a logged series**; late autumn/early winter only, nothing below freezing |

**The platform class.** A Class 7 straight truck on air brakes, diesel, automatic
transmission — the class of vehicle that works this kind of corridor. The sensing contract
is written for the night case, because the night case is the operating case: the route
record holds true-night footage (median frame brightness 38.3), unlit yards, lit crossings,
and low-sun glare on the day runs. The footage independently underwrites those cases:
night frames lit only by streetlight pools and headlights, with genuinely dark stretches
and snow on the verges; the day film shows the same route in winter daylight — snow banks
at the edges, bare asphalt in the travelled lanes. No sensor in the contract may be
vision-only.

---

## Layer 1 — Sensing

| Element | Commitment |
|---|---|
| **Named interface** | (a) One 360° lidar, roof-centre, primary near/mid-field; (b) forward camera pair (signal state, sign class) + corner cameras for the yard; (c) forward 77 GHz radar, the all-weather channel; (d) dual-antenna RTK GNSS + IMU fused with lidar landmark matching against the hand-surveyed ground-truth net; (e) wheel odometry off the vehicle bus. Hardware time sync (PTP/PPS) across all feeds — a named requirement; our own graded history is a record of what unsynchronized timestamps cost. |
| **Budget** | Forward detection of a truck-sized target at **≥ 60 m** [DESK ESTIMATE: 50 km/h = 13.9 m/s; ≈ 0.25 s latency chain ≈ 3.5 m; ≈ 3.0–3.5 m/s² service braking ≈ 28–32 m; total stop ≈ 32–36 m; 60 m ≈ 1.7× margin]. Practice: campus-shuttle designs use 16-line 360° lidar in the 50 m class for short-range work, 70–150 m class where range governs [SOURCE: ITM Web of Conf. 80, 03010 (2025); research-platform specs]. RTK receiver accuracy 1 cm + 1 ppm [SOURCE: receiver-class datasheets] — a receiver figure; our system-side standing is the 1.42 m miss above. Yard near-field ≥ 10 m all-around [DESK ESTIMATE: stop ≈ 4 m from detection at ≤ 15 km/h]. Perception latency ≤ 100 ms [SOURCE: campus control-layer practice, ITM 2025]. |
| **Failure mode** | GNSS degradation near structures → coast on lidar landmarks + IMU + odometry; uncertainty over threshold → **controlled stop before the gate**, never a guess through it. **Simulation-side evidence for these lines [RECORD]:** a graded degraded-condition regression (**14/14 PASS**, grade **(a)**) ran GPS drift/stale/loss/recovery at **77 steps, 22 waits, 0 hits, resume 0.20 m** — safety paid in waits; dead reckoning through a GPS outage at **54 steps, 0 waits/hits, max error 0.62 m** — conditional on encoder quality; and pose offset at **0.30 m all pass, with larger offsets passing north only** — direction matters. That evidence is grid-simulation process evidence, as its own document fences it — **not hardware, field, or equivalence evidence**. Lidar fouling (spray, freezing rain) → return-density detection → controlled stop. Camera glare/fog → radar + lidar carry detection; signal reading degrades to stop-and-creep. No single sensor failure leaves the vehicle moving on an unobserved path. |

## Layer 2 — Drive-by-wire

| Element | Commitment |
|---|---|
| **Named interface** | The truck class's **SAE J1939 CAN bus (250 kbit/s)** [SOURCE: J1939-11] — engine requests via TSC1 (PGN 0) at its standard 10 ms update [SOURCE: J1939-71 summaries], telemetry read back on the same bus. Steering and air service-brake actuation, absent factory electronic control on this class, go through a retrofit actuator layer: steering actuator on the stock gearbox with software slew limits; proportional air valves on the service brake with an independent spring-brake backup chain [SOURCE: published heavy-duty retrofit architecture]. A drive-by-wire supervisor of the production-kit class enforces **50 Hz command/report with a 10 Hz command timeout** [SOURCE: Dataspeed kit documentation] — silence expires commands; it never holds them. |
| **Budget** | End-to-end command latency ≤ 250 ms [DESK ESTIMATE, composed of: forwarding ≤ 20 ms [SOURCE: Dataspeed]; brake/accelerator actuation < 30 ms, steering < 175 ms [SOURCE: New Eagle, vendor-measured on a different delivered platform — class evidence, not this truck]]. Engine-command continuity is a monitored quantity: the engine drops a TSC1 request after ~2 missed update periods [SOURCE: J1939-71 summaries]. **Bench evidence at this interface class [RECORD — virtual-CAN bench, not a vehicle]:** a graded bench programme at this boundary returned estop propagation **0.004 s**, drop-burst command zeroing **0.230 s**, an 11,045-frame clean bus run, and a 428/428-frame zero-gap join. It proves the interface class's behaviour is understood and graded. It proves nothing about a physical truck, and says so. |
| **Failure mode** | Command-stream interruption → engine released to idle by the protocol's own silence rule, DBW watchdog expires the last command, spring-brake backup defaults the truck to a **full stop on power loss** [SOURCE: retrofit architecture]. Bus degradation is detected by frame-gap/reject monitoring before the vehicle moves on stale commands. No failure in this layer has "keep driving" as its safe state. |

## Layer 3 — Compute

| Element | Commitment |
|---|---|
| **Named interface** | One ruggedized automotive compute of the Jetson AGX Orin Industrial class, sealed IP67 enclosure, vehicle-powered with ISO 7637-2 transient protection, CAN FD/J1939 ports down to Layer 2 and GMSL/PoE sensor I/O up to Layer 1 [SOURCE: Advantech REX-52N datasheet]. It hosts the already-graded ROS 2 simulation stack. A physically separate safety controller owns Layer 5 — the autonomy computer never supervises itself. |
| **Budget** | Module power 15–75 W configurable; the industrial platform delivers 248 TOPS at 75 W without throttling across **−40…+70 °C**, IP67, 6.8 Grms vibration [SOURCE: Advantech REX-52N]. **Site temperature is supported only by point readings** — ambient temperature at the route was incidentally recorded by the measurement car's own display on four dated occasions, **1–11 °C across Nov 29–Dec 20, 2026**, day and night, including **2 °C at the end of a night gate leg** and **4 °C during the day film**. Dated point readings are not a logged series — late autumn/early winter only, nothing below freezing, no other season — and they do not support a site thermal range, so the contract still adopts the platform's full envelope as the requirement [DESK ESTIMATE as a requirement choice] instead of borrowing a climate figure. The debt narrows; it does not close. |
| **Failure mode** | Thermal overload → load shed in a fixed order, then a controlled stop in the yard rather than a mid-leg degradation. Compute hang → owned by the Layer 5 watchdog, not the computer. Cold soak below the rated floor → the drive function does not self-start; a human starts the truck and autonomy announces readiness only after its own thermal self-check. |

## Layer 4 — Power

| Element | Commitment |
|---|---|
| **Named interface** | The truck's 24 V electrical system, tapped through an **ignition-controlled, isolated DC-DC converter** onto a dedicated autonomy bus (compute, sensors, DBW, safety controller). Isolation is the contract's core: the autonomy bus can fail or be switched off without touching the stock truck, and the truck remains a truck. Input practice for this equipment class: 9–36 VDC ignition-controlled, cranking range 6–9 V [SOURCE: NEXCOM in-vehicle platform]. |
| **Budget** | Autonomy-bus draw ≈ 200 W continuous, ≈ 400 W peak [DESK ESTIMATE, composed of: compute ≤ 75 W [SOURCE]; lidar + radar ≈ 25–40 W [DESK ESTIMATE, class-typical]; cameras inside a 60–80 W platform PoE budget [SOURCE: platform specs]; DBW + steering actuator intermittent [DESK ESTIMATE — no sourced figure exists for this class's retrofit, and none is invented]. At 24 V: ≈ 8 A continuous — a fused dedicated branch. **Cranking ride-through**: converter + hold-up carries the compute through a start crank dipping toward 6–9 V [SOURCE: NEXCOM] without reboot. |
| **Failure mode** | Brownout beyond hold-up → *announced* shutdown; the safety controller sees the heartbeat die and executes the Layer 5 stop while DBW timeouts expire the last commands. Total autonomy-bus loss → engine requests released by protocol silence, spring brakes apply, stock steering (never disconnected by the retrofit) remains. The worst case for the vehicle is "the kit is off." |

## Layer 5 — Safety

Supervised operation is this programme's frame: a safety driver aboard, corridors
identified before any operational implementation, feasibility first. This layer is
architecturally separate from Layer 3 and is non-negotiable.

| Element | Commitment |
|---|---|
| **Named interface** | An independent safety controller holding: (a) hardwired e-stop at the safety driver's position; (b) a remote override (supervised stop) path on an independent link; (c) watchdogs on the compute heartbeat and the Layer 2 command stream; (d) direct authority over the spring-brake backup chain and the DBW enable line. The safety driver is part of the interface: pedal or wheel input disengages autonomy — override thresholds on pedal position / steering torque sustained 20–100 ms [SOURCE: production DBW kit documentation]. |
| **Budget** | E-stop chain (switch → safety controller → brake backup) **≤ 100 ms** [DESK ESTIMATE — an order inside the ≤ 100 ms control-response practice [SOURCE: ITM 2025]; a figure to be bench-measured before any vehicle step, not claimed as measured]. Bench reference for the message path: 0.004 s estop propagation on the virtual bus [RECORD]. Watchdog heartbeat declaration ≤ 500 ms [DESK ESTIMATE]. Autonomy authority fenced in the safety controller to the surveyed loop and its envelope (≤ 50 km/h road, ≤ 15 km/h yard) [RECORD]. |
| **Failure mode** | Any single failure — compute, bus, sensor, power — resolves to one safe state: autonomy disengaged, commands expired, spring brakes applied, truck stopped, safety driver in manual control of a stock truck. The watchdog's own failure drops the enable line (it cannot fail silently into permission). Driver input always wins over autonomy, by hardware path, and the event is logged. |

---

## Completeness grade — against the pre-registered prediction

| Layer | Interface | Budget | Failure mode | Verdict |
|---|---|---|---|---|
| 1 Sensing | ✔ | ✔ (2 desk-estimate ranges, 3 sourced figures) | ✔ | **COMPLETE** |
| 2 Drive-by-wire | ✔ | ✔ (sourced core, one composed estimate) | ✔ | **COMPLETE** |
| 3 Compute | ✔ | ✔ — site temperature fenced at its true strength (dated point readings only), platform envelope adopted and labelled | ✔ | **COMPLETE, miss standing, narrowed** (four dated point readings, 1–11 °C, Nov 29–Dec 20, 2026 — but no logged site temperature series exists in the record) |
| 4 Power | ✔ | ✔ — the composed draw is a **desk estimate in full** | ✔ | **COMPLETE on elements, weakest on sourcing** |
| 5 Safety | ✔ | ✔ (bench record + desk-estimate hardware chain) | ✔ | **COMPLETE** |

Sourcing sub-prediction (≥ 3 of 5 layers with an externally sourced budget figure):
**met — 4 of 5** (Layers 1, 2, 3, 5). **Overall: COMPLETE against the pre-registered bar,
with two misses standing:** no logged site thermal series (dated point readings only),
and a fully desk-estimated power draw. Both are named so any successor document inherits
them as known debts.

This appendix is not a deployment plan, a procurement list, or evidence that any hardware
exists, was purchased, or was fitted. It is the interface map a supervised feasibility
conversation starts from — the path shown, the destination unclaimed.

---

**Amendment — Dec 31, 2026.** At the author's catch, Layer 1 now cites the graded
degraded-GPS simulation evidence (the GPS loss, GPS EKF, and localization builds) behind
its GNSS-degradation and localization-offset lines, with the matching citation added to the
basis of record. The evidence is carried at its own class — grid-simulation process
evidence, not hardware, field, or equivalence evidence — and its trades stand. No budget,
grade, or other layer changed.

---

**Amendment 2 — Dec 31, 2026.** A temperature hunt across the author's shared vehicle
screen images, truck dash photos, and route footage narrowed the thermal debt. Four dated
ambient point readings were recovered from the measurement car's centre-screen status bar
(all displayed in °C, all verified legible; cabin climate setpoints were not counted):
**11 °C** — Nov 29, 2026, afternoon; **1 °C** — Dec 18, 2026, morning; **2 °C** — Dec 20,
2026, 3:10 AM, night, at the end of an outbound gate leg; **4 °C** — Dec 20, 2026,
afternoon, inside the day-film window. Truck dash photos carried no ambient field, and the
forward footage carries no temperature overlay. The debt is therefore narrowed wherever it
stood: ambient temperature at the route *was* incidentally recorded on four dated
occasions, day and night — but these are point readings, not a logged series, covering late
autumn/early winter only, nothing below freezing and no other season. They do not support
the compute layer's thermal envelope, which remains an adopted, labelled requirement
choice. **The debt narrows; it does not close.** The same hunt confirmed the day/night
footage independently underwrites the lighting and surface cases, now stated above. No
budget, grade, or other layer changed.
