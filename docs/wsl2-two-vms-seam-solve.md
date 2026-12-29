# Two virtual machines, one wall: running a ROS 2 Nav2/Gazebo stack on a Mac VM and on WSL2

This project runs the same ROS 2 Jazzy + Nav2 + Gazebo simulation stack on two
virtualized seats:

- **Seat A** — Ubuntu 24.04 in a UTM virtual machine on an Intel Mac.
- **Seat B** — Ubuntu 24.04 under WSL2 on a Windows PC (RTX 3050 GPU).

The Mac VM worked. The WSL2 seat, for days, did not — not because the stack was
wrong, but because of how WSL2 networking treats DDS traffic. This page is the
record of what the wall actually was, how it was measured, the fix that held,
and the proof that the fix held. It is written so another engineer who hits the
same wall can skip the days we spent on it.

## Problem

On the WSL2 seat the ROS graph would come up and then starve. Nodes started,
the simulator loaded, and then large DDS samples never arrived where they were
needed — the robot's pose never crossed, so no diagnostic could get past its
first gate. The symptom class was always the same: *everything looks alive,
nothing flows*. Small messages crossed; big ones silently didn't.

That failure mode is dangerous precisely because it is quiet. DDS over UDP has
no error to show you when a fragmented datagram is dropped — the subscriber
simply never sees the sample, and every downstream check reports a different,
misleading verdict.

## What we measured

Research into WSL2's networking found the mechanism, and our own runs matched
it: **WSL2 mirrored networking drops IP-fragmented UDP, with an effective
ceiling of 1472 bytes per datagram.** Any DDS sample larger than that — a
costmap, a map, a large state message — is fragmented by the sender and dropped
by the path. Samples under the ceiling cross fine, which is why the graph
*looked* healthy while starving.

Two candidate levers were considered and set aside on evidence:

- Tuning the default (Fast DDS) transport inside WSL — measured insufficient;
  the drop is in the network path, not the middleware's settings.
- `ROS_LOCALHOST_ONLY` — on Jazzy this is not the lever that governs discovery
  scope; it does not do what its name suggests here.

## The fix

Pin DDS to loopback, and make discovery localhost-only through the mechanisms
that actually govern it on Jazzy:

- Use **Cyclone DDS** as the RMW implementation (`rmw_cyclonedds_cpp`).
- Point `CYCLONEDDS_URI` at a Cyclone configuration that binds the network
  interface to **loopback only**.
- Set `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` so discovery stays on the
  machine.
- Do **not** set `ROS_LOCALHOST_ONLY`, and do **not** set
  `FASTDDS_BUILTIN_TRANSPORTS` overrides inside WSL.

If every participant lives on the same host — which is exactly the case for a
single-machine simulation seat — loopback is not a compromise. It removes the
mirrored-network path from the equation entirely.

## The proof

A fix is a claim until it is measured. Two measurements closed this:

1. **A loopback probe.** 50 samples sent across the DDS graph on the WSL2
   seat: **50/50 received** under the Cyclone loopback recipe. The control —
   the same probe under the previous Fast DDS setup — received **0/50**.
2. **Cross-seat agreement.** The full Nav2 stack was then brought up on the
   WSL2 seat and run against the same world the Mac VM had already diagnosed.
   The WSL2 seat reproduced the Mac VM's verdict **cell-for-cell** — the same
   2 lethal cells at the robot's position in the same map. Two independent
   seats, one running on a hypervisor VM and one on WSL2, agreeing exactly on
   a diagnostic outcome is the strongest evidence either seat is telling the
   truth.
3. **The seat then did the whole job.** On Dec 29, 2026 the WSL2 seat ran
   the bench's full staged drive end to end for the first time — a
   4,623.6 m road leg, a yard entry, and a back-in, six of seven registered
   bars passing on an independent recount. The one miss was itself a
   measurement finding: the 120-second dock dwell held its position with
   **0.000 m** of excursion across 240 ground-truth samples, and the bar
   that failed was found to be grading the arrival against a nominal
   coordinate instead of the hold — a defect in the test, reported as one.
   A seat that can be trusted is a seat whose misses you can also trust.

## A second trap, same week: CUDA inside WSL

While this seat was being set up, a separate failure appeared: the first CUDA
call from PyTorch segfaulted. The cause was not the Windows driver. Installing
`nvidia-cuda-toolkit` with apt had pulled Ubuntu's `libnvidia-compute-*`
packages into WSL, and their `ptxjitcompiler` library **shadowed the Windows
driver-store JIT compiler** — so the first real CUDA call loaded the wrong
library and died.

The fix was removal, not installation: take the distro `libnvidia-compute-*`
packages back out, and plain `torch.cuda.is_available()` returns True, served
by the Windows driver as WSL intends. The rule this taught is absolute:

> **Never install a Linux NVIDIA driver inside WSL. The Windows driver is the
> only driver.**

## Rules we now run by

- **Cold-boot ritual before ROS work on WSL:** `wsl --shutdown`, close the old
  terminal windows, open a fresh terminal, re-enter the distro explicitly
  (`wsl -d Ubuntu-24.04` — plain `wsl` can land in a different distro), and
  census the process table before launching anything.
- **Readiness means the service answers**, not that a port is listening.
- **Judge a run by its artifacts** — the results files it writes — not by what
  the screen looked like while it ran.
- **A gate that fires is a finding, not an obstacle.** Every block above was
  the system reporting a real defect; none of them were bypassed.
- When two seats disagree, believe the measurement, not the seat you like
  more. When they agree cell-for-cell, you have ground truth.

---

*Built with AI assistance, openly credited — the method is the point: state
the claim, measure it, grade it, and publish the misses alongside the passes.*
