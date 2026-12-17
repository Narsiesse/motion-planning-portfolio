# Contribution statement (Nov 16, 2026)

> Staged Nov 16, 2026, for packaging (Dec 2–4). This is the packaging form of his AI-method statement (`bio-ai-method-statement-nov13.md`), shaped to the disclosure format the Autoware ecosystem's contribution policy asks for, so the same statement serves the repo README, a cover-letter line, and any future pull-request description in that ecosystem. His verbatim lines are used where they fit; his tone ruling governs throughout: SHOW the work, assertive — this is a method statement, not an apology and not an argument.

His principle, verbatim (Nov 13): **"I do not apologize for using AI as a tool to be more productive and learn how to be a junior MPE."**

---

## The statement

### How this work was made

I directed this project; AI tools did the typing. I set every problem, supplied the ground truth from a real yard I work in, chose among the options the AI proposed — and killed the ones that were wrong. *"I showed that I knew how to use AI to my advantage, not as a crutch."*

**Disclosure (tool and extent).** AI assistance (Muse) was used substantially throughout: code generation for the planners, checker, follower, behaviour layer, localization estimator, C++ ports, and tests, working from my specifications and my yard measurements. Design decisions, scenario rules, acceptance criteria, and every keep/kill call were mine. Per-change records in this repo name the assistance used on each change.

**Verification statement.** Nothing in this repo is here because an AI produced it; it is here because it was checked:

- Every planner output is graded by an **independent checker** — separate code that re-adds costs and judges footprint, articulation, grass, and curb. The planner never grades its own work.
- The included planner builds are covered by an automated suite of **16 pytest tests**, all passing, including negative tests (doctored totals, jumping routes) kept as regression guards — a failure once caught stays caught.
- Randomized runs use **named seeds**, so any result can be re-run and re-graded digit for digit; the headline builds were independently re-run and reproduced exactly before being filed.
- The C++ ports were verified against their Python twins — exact matches, one byte-for-byte.
- Failures stay on the record next to their fixes, including the ones that were mine.

**Explainability.** I can explain the work — what each build does, why a change was made, what its test showed, and where its limits are. That is the standard I trained to: *"This is what you want a junior MPE to do: spend time where it is needed, not random or obsessed with the cheapest path."*

### Why this is stated up front

This is a proven way of working, not a shortcut. GM's engineers used generative design the same way in 2018 and got a seat bracket 40% lighter and 20% stronger — the AI proposed, the engineers chose and validated. Wharton professor Ethan Mollick used AI the same way writing *Co-Intelligence* — AI generated sample paragraphs for ideas, he used none of them word-for-word, decided the final text himself, and states the AI's contribution openly in the book.

*"Even if there were better or shorter paths… I got there my way."*

---

## Where this statement goes at packaging

- **Repo README** — the "How I work" section (the staged README already holds an [AUTHOR'S WORDS NEEDED] slot for it).
- **Pull-request descriptions** in ecosystems whose contribution policies ask for it (Autoware's policy requires: disclosure of the tool and extent of AI use, a verification statement, and the ability to explain every line — the three sections above map onto those three asks directly).
- **Cover letter** — the one-line form already drafted in `cover-letter-nov16.md`: he directs AI assistance openly, verifies every result himself, and can explain the work line by line.

## Source and status notes

- Drawn from `bio-ai-method-statement-nov13.md` (draft wording + his Nov 13–14 verbatim lines + sources verified Nov 13: Mollick, *Co-Intelligence*, Penguin 2024; GM + Autodesk generative design, 2018).
- Autoware policy shape per the Nov 15 presentation research (`presentation-plan-nov15.md`): disclose substantial AI use (tool + extent) in the PR description; add a verification statement (what was generated, self-review, tests run; generated tests must fail without the change); be able to explain every line unaided.
- **One mapping note, stated honestly:** Autoware's "generated tests must fail without the change" applies to tests submitted with a code change in a PR. This repo's suite is a golden-output regression suite over its own builds — a different, stated mechanism. If this statement is ever pasted into an Autoware PR, that PR's own tests carry their own fail-without-the-change check; this statement does not claim the repo suite does that job.
- Nothing here is published. The statement ships only where he points it, at packaging, after his rewording.
