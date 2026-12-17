Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# AutoE2E CAPSTONE — RunPod setup prep (Nov 27, 2026)

The complete setup instruction set for the capstone run of
record, written the night before so nothing is left to
discover mid-setup (his Nov 27 rule: every prep, zero
delay). Companion to `autoe2e-capstone-build-note.md` —
read its Nov 27 change record first: **run of record =
rented A100 (RunPod), full protocol, both arms; the Colab
PAYG leg is cut; the 3050 reproduces the 110-sample
slice.** Predictions C1–C5 stand there as amended.

**Status: PREP ONLY. No account, no deposit, no booking.
Booking happens only on his word at the moment.**

## Prices — re-verified Nov 27, 2026, ~15:30 EST (20:30 UTC)

RunPod Pods, on-demand, USD per GPU-hour, billed per
second. Primary source: RunPod's own GPU pages
(runpod.io/gpu-models/a100, /a100-pcie, /l4 — page
content dated Nov 12, 2026, crawled Nov 27, 2026):

| GPU | Community Cloud | Secure Cloud |
|---|---|---|
| A100 80GB PCIe | $1.19/hr | $2.09/hr |
| A100 80GB SXM | $1.39/hr | $2.19/hr |
| L4 24GB (fallback reference) | $0.44/hr | $0.69/hr |

(SXM Secure $2.19 is corroborated by RunPod's own
AI-server-cost guide and two independent price trackers
checked Nov 15 and Nov 23, 2026. L4 Secure $0.69 is
corroborated by a Nov 19, 2026 verification against
RunPod's official rate card, which documents the Secure
L4 rise from $0.59 to $0.69 on Nov 19.)

**Changes vs the Nov 26 check (A100 80GB $1.39/hr;
L4 $0.39–0.49/hr) — flagged:**

- **A100:** the Nov 26 figure of $1.39/hr is exactly
  today's Community SXM rate — unchanged for that tier.
  But the Nov 26 figure carried no tier or form-factor
  label, and the full current spread is **$1.19–$2.19/hr**
  depending on tier and form factor. Budget by tier, not
  by the single number.
- **L4:** Community $0.44/hr sits inside the Nov 26
  range. Secure $0.69/hr is **above** it — the Secure L4
  price rose on Nov 19, before the Nov 26 check was
  recorded; the Nov 26 range appears to have captured
  Community / "from" pricing only.
- Either A100 form factor passes the notebook's BF16
  gate (A100 = compute capability 8.0, native BF16).
  PCIe Community at $1.19/hr is the cheapest compliant
  seat; SXM's extra bandwidth buys nothing this
  single-GPU, batch-5 workload can measure. Secure costs
  ~75% more for an SLA this campaign does not need —
  but tier choice is an approval point (below), not a
  prep decision.

## Prerequisites — all stated up front

- **A RunPod account** (his; created at booking time if
  none exists). Sign-up is free; money moves only at the
  deposit step.
- **Funds — APPROVAL POINT 1.** RunPod runs on prepaid
  credit, billed per second while a pod runs. Per
  RunPod's billing terms, deposited credit is
  non-refundable — so the deposit is sized to the
  campaign, not padded: a first deposit covering the
  setup + probe + first sessions (order of $25–40 at
  Community rates) proves the route before any larger
  top-up. Deploying a pod requires at least one hour of
  credit for the chosen configuration.
- **Pod shape:** 1 × A100 80GB; a PyTorch template on
  Ubuntu 24.04 with Jupyter (the notebook's §1 requires
  `python3.12` on PATH and builds its own venv — an
  Ubuntu 24.04 template ships Python 3.12 as its system
  Python; the notebook checks and stops loudly if not).
- **Disk — measured, not guessed.** The desk census
  (`capstone-desk-check/capstone_census.json`) totals
  the full data side: shards 7.2 GiB + frame pools
  4.5 GiB = **11.7 GiB** for all 117 partitions, plus
  the repo, two checkpoints (~GBs), the venv, and the
  small results tree. A **50 GB network volume** is
  comfortable, persists while the pod is stopped
  (storage is billed at a small monthly rate while it
  exists — pennies at this size), and doubles as the
  campaign's home between sessions.
- **The notebook file:** `autoe2e-capstone.ipynb` from
  this folder (workspace copy canonical; staged to the
  builds-nov27 Drive folder with the rest of tomorrow's
  files). One file, ~nothing else — the notebook clones
  the pinned repo and downloads everything else itself,
  verifying hashes as it goes.
- **Time shape:** no wall-clock promise exists (C5).
  The first session measures per-partition pace on the
  A100 and every later ETA is recomputed from that
  measurement. Sessions are bounded with the notebook's
  own knobs (§7: `ARMS_THIS_SESSION`,
  `MAX_PARTITIONS_THIS_SESSION`, `TIME_BUDGET_MIN`).

## The one adaptation the pod needs (pre-checked)

The notebook is written against Colab's layout: every
path is an absolute `/content/...` (venv
`/content/e2e-env`, repo `/content/auto_e2e`, results
`/content/capstone_results`). A RunPod pod has no
`/content`. The fix is one command, run once per pod,
before opening the notebook — make `/content` a symlink
onto the network volume, so the notebook runs
**unmodified** and the results tree lives on persistent
storage:

```
mkdir -p /workspace/capstone && ln -s /workspace/capstone /content
```

(Assumes the volume is mounted at `/workspace`, RunPod's
default mount point — confirm in the pod's terminal with
`df -h` before running it; if the mount differs, point
the symlink at the real mount. This is the only
layout assumption in this prep, and it is checkable in
ten seconds at setup.)

## Setup steps, in order

1. **Account + deposit** — APPROVAL POINT 1 (above).
   His word, his amount, at the moment.
2. **Deploy the pod** — APPROVAL POINT 2: GPU = A100
   80GB; tier = Community or Secure (price table above);
   template = PyTorch / Ubuntu 24.04 with Jupyter;
   attach the 50 GB network volume. Confirm the deploy
   screen's hourly rate matches the table before
   clicking deploy — availability varies by region, and
   a region change is fine (nothing in the protocol is
   region-sensitive).
3. **Open the pod's Jupyter** (the pod page's Connect →
   JupyterLab link) and **upload `autoe2e-capstone.ipynb`**
   — drag-and-drop into the Jupyter file browser.
4. **Terminal in Jupyter:** run the `/content` symlink
   command above; confirm with:

   ```
   ls -la /content && python3.12 --version && nvidia-smi -L
   ```

   Expected: Python 3.12.x; one A100 listed.
5. **Open the notebook and Run all.** §1 builds the
   venv; §2's gate must print the A100's name and
   **BF16 GATE PASSED** — if it stops there, the pod is
   the wrong shape; stop the pod and re-deploy, nothing
   else proceeds. §3–§5 download and hash-verify both
   checkpoints and run Fix A with its in-session proof;
   §6 probes one batch; §7 starts the driver. Watch the
   first `=== RUN … ===` line and the first unit's wall
   time — that number is the campaign's first measured
   pace (feeds C5's ETA).
6. **Bounding a session** (optional): before running §7,
   set its knobs — e.g. `TIME_BUDGET_MIN = 240` for a
   four-hour bite. The driver stops cleanly between
   units and says why.
7. **End of every session, no exceptions:** run §9,
   **download `capstone_outputs.zip`** from the Jupyter
   file browser, THEN stop the pod (Stop halts compute
   billing; Terminate also releases the pod — the
   volume and the downloaded zip are the campaign's
   memory, the pod itself is disposable).
8. **Next session:** new pod (same volume), steps 3–5;
   upload the saved `capstone_outputs.zip` to `/content`
   before Run all — §1 restores it and the driver SKIP-
   prints every finished unit by name before running
   only what is missing.

## The 3050 slice route (after — or seeding — the A100 run)

Amended C3 compares the two machines on the 110-sample
slice. The slice is exactly the census's first two
partitions — verified at the desk Nov 27 from
`capstone_census.json`: partition order 0 = 10 samples,
order 1 = 100 samples, 10 + 100 = **110**, the scoped
subset of every earlier session. So the slice run is
the same notebook with one knob: in §7 set

```
MAX_PARTITIONS_THIS_SESSION = 2
```

and run both arms. The pack zip from the slice run can
also **seed** the A100 run (step 8 above): the A100
driver validates and SKIP-prints those four units, and
the amended-C3 slice comparison (identical UID digests;
pooled ADE @ 3 s within 0.01 per arm) falls out of the
campaign's own paperwork.

**The one open item for the slice leg (flagged, not
hidden):** the notebook targets a Linux `/content`. On
his Windows PC the slice needs one of two shapes —
(a) **WSL2 Ubuntu on the PC** (recommended): the
notebook runs byte-identical to the pod run, `/content`
created at the WSL root, Jupyter launched from WSL;
whether WSL2 is already installed on his PC is not on
record — a two-minute check at setup (`wsl --status`
in PowerShell); or (b) a local-port pass retargeting
paths to `C:\content`, the treatment the stateful
notebook got — a code change, however small, between
the slice and the run of record, which is exactly what
amended C3 wants to avoid. Recommendation: (a). Pace
expectation from the record: the stateful scoped eval
took ~89 minutes for one arm on the 3050; two arms is a
long, resumable evening, not a sitting.

## What could still bite (named in advance)

- **Region availability:** the chosen A100 tier may be
  unavailable in a given region at deploy time. The fix
  is a different region, not a different plan.
- **Template drift:** if the template's Python is not
  3.12, §1/§2 stop loudly before any money burns on
  evals. Pick an Ubuntu 24.04-based template.
- **A stopped pod still bills storage** for its volume
  until the volume is deleted — by design here (the
  volume is the campaign's home); delete it only after
  the final summary and zip are safely in the workspace.
