# The Checker Charter — Dec 29, 2026
*Set by Narsiesse after the v18/v19/L8 pattern: "Why is the independent checker used then if you override it anyways to suit you? We need a better check system against your work that is fair and respected." Banked as standing law in ~/AGENTS.md the same day.*

## Part 1 — The six rules (no overrides)

1. **Checks freeze before the run they grade — hashed.** A changed checker is a new version; the old verdict stands as graded. No amendment quietly rewrites a result.
2. **The desk may tighten a check alone. It may never loosen one.** Loosening a law to permit what the build wants needs Narsiesse's word, recorded inside the checker file itself, with the reason.
3. **A fired check is the verdict until an outside reader overturns it** — an agent or reviewer who did not build the thing, working from the raw artifact. The original verdict stays on the record beside the overturn, permanently.
4. **The checker pass is run by a different agent than the builder**, from the artifact and the ground-truth sources only — never the builder's notes or rationale — and its report is filed in the pack unedited.
5. **The seat run verifies the checker's hash before grading.** A mismatch voids the run.
6. **Proceeding despite a fired load-bearing check is an OVERRIDE** — a named entry: what fired, who decided, why. On load-bearing claims the desk alone cannot override. Only Narsiesse can.

## Part 2 — How we create a better independent checker

The disease every rule above guards: a checker written by the builder, from the builder's beliefs, passes exactly where the build is wrong. A checker earns the name "independent" only if all of the following hold:

1. **Expectations derive from the sources, not from the build.** The checker's expected values come from the ground-truth side — the framework's own source code and defaults, the measured data, the standard, the design's registered bars — read independently of the code under check. (His Dec 27 directive: "Make sure to use real independent checkers not ones who agree with you.") If the checker and the build were derived from the same reading, the checker is a mirror.
2. **Different author, cold read.** The checker is built by an agent/session that did not build the artifact, given the artifact + the ground-truth sources + the claim list — and NOT the builder's notes, diagnosis, or rationale. What it cannot derive from the sources, it marks UNCHECKED rather than borrowing the builder's word.
3. **The assumption inventory comes first.** Every load-bearing claim about an external system (API home, base-class default, unit, frame, vocabulary, topic type) is listed with the source it was checked against, or marked UNCHECKED. The checker works the UNCHECKED list before any happy-path test.
4. **Stubs carry provenance and real defaults.** A stub of an external system reproduces that system's REAL defaults and lifecycle (read from its source) and defines no name the real system does not have. Each stubbed behaviour cites its source. Where a stub and a source audit disagree, the audit wins.
5. **Bars come from measured distributions.** Every threshold is set from a characterization of the actual stream on the actual seat — never from an assumed figure, another machine's numbers, or a single sample.
6. **The checker itself is tested — planted faults.** Before a checker grades anything real, it must catch faults planted for it (a wrong element name, a dead flag, a drifted variant, a survivor process). A checker that has never caught a planted fault is unproven and grades nothing. (Precedent: Dec 27, the planted smoother_server the widened census caught and the old one missed.)
7. **Ground truth is re-read at the seat.** The pack's preflight verifies its claims against the seat's real installed system (imports, topic types, API surface) before anything launches — the seat's reality outranks every desk document, including this charter's examples.
8. **The builder cannot edit the checker or its report.** Disagreements are settled by evidence; on load-bearing claims, by Narsiesse's ruling (Part 1, rule 6). The checker's report ships in the pack exactly as its author wrote it.

## Part 3 — The three passes (amendment, Dec 29, from Bula G's review; adopted as a tightening)

A checker built by the same kind of mind that built the artifact shares its blind spots — the same conventions, the same trusted defaults. Splitting the checker into three passes with *different jobs* attacks that: each pass asks a different question, so a blind spot has to survive three different interrogations.

1. **Contract verification.** Wiring only: message types, topic names, QoS profiles, and frame IDs match between the publishing code and the subscribing code. It judges nothing about logic — only whether the wiring is real. (The diag witness failure dies here.)
2. **Behaviour proof.** One question per feature: *what evidence would prove this code path executed?* A diagnostic, a logged flag, a counter that increments. If a feature has no proof channel, it is flagged **UNVERIFIABLE** — never "working." (The dead ZoneLayer dies here: no output, no proof, no pass.)
3. **Adversarial.** Construct the scenario where the code silently does nothing — wrong default, dead parameter, unreachable branch — and report whether the tests would catch it. This pass never asks "does the test pass?"; it asks **"could the test pass while the feature is dead?"** (The 38 green tests, the dead yaw parameter, and the unreachable cost-regulation branch all die here.)

Discipline across all three: a fixed checklist, so outputs are comparable from run to run; and **every finding cites the exact file and line — a finding that cannot point to a line is noise and is discarded.**

## First applications

- **The widened MineLoop build** is the first pack built entirely under this charter: frozen checks + hashes, an outside checker pass, the environment-referent audit, planted-fault proof of its checker.
- **The diag7 L8 verdict** is submitted retroactively to rule 3: an outside recount from the raw results JSON, by an agent that did not write the bar or the dive. Until it lands, L8 stands as graded — FAIL — with the desk's bar-defect claim recorded as a claim, not a verdict.
