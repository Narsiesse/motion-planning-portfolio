Family: Localization — the adopted v5 estimator (the KNOW layer) · Relatives: Python `python/localization-run2-v5.py`; C++ this folder; the v1–v7t ladder is held in the in-house archive; Questions `docs/questions-list-nov13.md`, the Nov 14 localization-lesson section · Map: ../../MAP.md

---
# Localization v5 — C++ port

The ADOPTED FROBI localization configuration ("until a physical
measurement is done in situ, v5 is the best localization
estimate"), ported from Python to C++17. A faithful port of the
S5 configuration — same estimator, same knobs, same grading —
not a redesign.

**Python twin:**
`../../layers/localization-run2-v5/localization-run2-v5.py`

## What the build is

Truth is the wide exit line (174 poses). The estimator starts
known at the dock and dead-reckons on noisy odometry (+1% scale,
0.03 m/tick) and gyro (bias 0.03°/tick, noise 0.15°). Mode C
corrections, all on: GPS-style fix every 25 ticks (σ 1.5 m, gain
0.5) with course-over-ground heading on straights; per-landmark
fixes (σ 0.3 m relative) with distance-weighted gains; bearing-
pair resection; the staging row at 30 m range (σ 0.8); the fence
line as a cross-track landmark; and v5's knob — the two-line
driveway corridor (both edges as lines, heading from the rates
of the two ranges). The trailer belief at the gate post is
graded two ways: the follow model, and the hitch angle (fifth-
wheel articulation sensor, σ 0.5°). Graded worst of 10 seeds
(11, 22, …, 111). Bar: max position error < 1.0 m — unmet in
both builds, on the record in both.

## Match status: EXACT

The Python build's noise comes from `random.Random(seed)` —
CPython's Mersenne Twister (MT19937, `init_by_array` seeding)
plus its `gauss()` (Box–Muller with a cached spare). The port
reimplements that generator (`PyRandom` in the .cpp), so both
builds consume the **identical noise stream, draw for draw**:
the first values of `Random(11).random()` and
`Random(11).gauss(0, 1)` agree bit-for-bit between the two
builds, and every graded statistic below matches the Python
build at every digit either build prints (per-seed values agree
to within print rounding, < 5×10⁻⁷, at full precision;
pair-fix and corridor-fix counts are identical per seed).

No noise was tuned. The numbers below are what the port ran.

## Target vs actual (worst of 10 seeds)

S5, mode C — the headline:

| measure | Python (target) | C++ (actual) |
|---|---|---|
| max position error | 1.42 m | 1.42 m |
| mean position error | 0.30 m | 0.30 m |
| final position error | 0.07 m | 0.07 m |
| max heading error | 7.4° | 7.4° |
| pair fixes (worst run) | 69 | 69 |
| corridor fixes (worst run) | 1 | 1 |

Full precision, worst seed (33 in both): max 1.423883 m,
mean 0.296238 m, final 0.069335 m, heading 7.416483°.

The rest of the table reproduces identically:

| run | Python | C++ |
|---|---|---|
| S4 (v4 config) max / mean / final / heading | 1.84 / 0.31 / 0.12 m / 7.0° | 1.84 / 0.31 / 0.12 m / 7.0° |
| Mode A max / mean / heading | 4.96 / 1.95 m / 6.2° | 4.96 / 1.95 m / 6.2° |
| Mode B max / mean / heading | 4.50 / 1.58 m / 6.7° | 4.50 / 1.58 m / 6.7° |
| Integrator check (noise zeroed) | 0.000 m / 0.000° PASS | 0.000 m / 0.000° PASS |

Payoff at the gate post (tape face):

| measure | Python | C++ |
|---|---|---|
| true trailer clearance | +1.01 m | +1.01 m |
| believed, follow-model trailer | +0.58 m (off −0.43) | +0.58 m (off −0.43) |
| believed, hitch trailer | +0.88 m (off −0.13) | +0.88 m (off −0.13) |

## What is ported, what is data

Ported line by line: the estimator (`run_mode`), the
Gauss–Newton bearing-pair resection, the fence/corridor line
corrections, `trailer_follow`, and the rectangle-distance
judges behind the post payoff (`pose_rects` / `rect_poly` /
`rect_dist` equivalents).

Taken as data, not re-derived: the truth trajectory (the wide
line's 174 poses and its trailer poses), the landmark table,
the fence and driveway segments, and the post face. These are
outputs of the Python build's module chain (map → tuned builds
→ behaviour layers); a script loaded that chain and dumped the
values at full double precision into `v5_data.h`. Both builds
grade against the same inputs — what makes the comparison a
port check rather than two different studies.

Not ported: the matplotlib chart (the Python build keeps the
picture; this port prints the numbers, plus a per-seed
verification block the Python build does not print).

One implementation difference, stated: the resection's 3×3
solve uses Gaussian elimination here where the Python build
uses numpy's LAPACK solve. The graded results above agree to
print precision regardless.

## Build and run

On this machine:

```
g++ -std=c++17 -O2 -Wall -o localization-v5 localization-v5.cpp
./localization-v5
```

On the Mac:

```
clang++ -std=c++17 -O2 localization-v5.cpp -o localization-v5
./localization-v5
```

Files: `localization-v5.cpp` (the port), `v5_data.h`
(generated input data — do not hand-edit), this README.
