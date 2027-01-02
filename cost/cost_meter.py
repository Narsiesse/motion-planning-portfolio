"""cost_meter.py — shared cost instrumentation for VRG run records.

Instrument first, decorate second (adopted method, Jan 1 2027): every
planner call, detector forward pass and checker evaluation gets timed
where it runs, and the raw samples are filed in the same results JSON
as the pass/fail grade — never in a separate notebook, never as
aggregates only, so any percentile in the block can be recomputed
from the filed samples.

Interface (three lines):
    meter = CostMeter(warmup={"stage": n_warmup_calls})
    with meter.time("stage"): ...        # or meter.call("stage", fn, ...)
    results = merge_cost_block(results, meter.cost_block())

Timing: time.perf_counter around the region. GPU honesty: if torch
with CUDA is importable AND a stage is timed with gpu=True, the meter
calls torch.cuda.synchronize() immediately before and after the timed
region, so the wall time brackets completed GPU work; peak GPU memory
comes from torch.cuda.max_memory_allocated with
reset_peak_memory_stats at stage start. Where CUDA is absent the
block says so and every number is CPU-only — stated, not implied.

Warm-up: the first `warmup[stage]` timed calls of a stage are
discarded from the samples; the discard count is recorded in the
block (warmup_discarded), so a reader can see exactly what was thrown
away and why the filed n is what it is.

CPU memory: tracemalloc peak per stage. tracemalloc's peak counter
cannot be reset in place, so the meter restarts tracemalloc at stage
boundaries — outside every timed region — via stage_memory(). The
peak therefore covers that stage's warm-up + timed calls and nothing
else; the block records this posture.
"""
import time
import tracemalloc

# Instrument version (COST-ADDENDUM-2, Jan 1 2027 — schema/instrument
# version-skew item). ANY change to this module's timing, sampling, or
# block shape bumps this constant. Cost blocks are comparable only
# within one instrument version, or across versions joined by a filed
# migration note in COST-SCHEMA-jan1.md. The version is stamped into
# every cost block (cost_block) and into every merged results dict
# (merge_cost_block), so a block can never travel without it.
INSTRUMENT_VERSION = "cost_meter-1.0.0"

try:  # CUDA support is opportunistic; absence is a recorded fact.
    import torch
    _CUDA = bool(torch.cuda.is_available())
except Exception:
    torch = None
    _CUDA = False


def _percentile(sorted_samples, q):
    """Linear-interpolation percentile (numpy default method),
    computed from the raw samples so it is always recomputable."""
    n = len(sorted_samples)
    if n == 0:
        return None
    if n == 1:
        return sorted_samples[0]
    rank = q * (n - 1)
    lo = int(rank)
    hi = min(lo + 1, n - 1)
    frac = rank - lo
    return sorted_samples[lo] * (1.0 - frac) + sorted_samples[hi] * frac


class CostMeter:
    def __init__(self, warmup=None):
        self._warmup = dict(warmup or {})
        self._seen = {}        # stage -> calls observed (incl. warm-up)
        self._samples = {}     # stage -> [seconds, ...] kept samples
        self._gpu_stages = set()
        self._peak_cpu = {}    # stage -> tracemalloc peak bytes
        self._peak_gpu = {}    # stage -> torch peak bytes

    # -- timing ------------------------------------------------------
    def time(self, stage, gpu=False):
        """Context manager: `with meter.time('astar'):` times the body."""
        return _TimedCall(self, stage, gpu)

    def call(self, stage, fn, *args, gpu=False, **kwargs):
        """Time one call of fn and return its result."""
        with self.time(stage, gpu=gpu):
            return fn(*args, **kwargs)

    def _record(self, stage, dt, gpu):
        seen = self._seen.get(stage, 0) + 1
        self._seen[stage] = seen
        if gpu:
            self._gpu_stages.add(stage)
        if seen <= self._warmup.get(stage, 0):
            return  # warm-up call: timed, discarded, counted in block
        self._samples.setdefault(stage, []).append(dt)

    # -- memory ------------------------------------------------------
    def stage_memory(self, stage):
        """Context manager bracketing one stage's calls: restarts
        tracemalloc on entry (outside any timed region) so the peak
        read on exit belongs to this stage alone, and resets the CUDA
        peak counter when the stage is a GPU stage."""
        return _StageMemory(self, stage)

    def _begin_stage_memory(self, stage, gpu):
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        tracemalloc.start()
        if gpu and _CUDA:
            torch.cuda.reset_peak_memory_stats()

    def _end_stage_memory(self, stage, gpu):
        _current, peak = tracemalloc.get_traced_memory()
        self._peak_cpu[stage] = peak
        if gpu and _CUDA:
            self._peak_gpu[stage] = int(torch.cuda.max_memory_allocated())

    # -- reporting ---------------------------------------------------
    def cost_block(self):
        stages = {}
        for stage in sorted(set(self._samples) | set(self._peak_cpu)):
            samples = self._samples.get(stage, [])
            srt = sorted(samples)
            stages[stage] = {
                "n_calls": len(samples),
                "warmup_discarded": min(self._seen.get(stage, 0),
                                        self._warmup.get(stage, 0)),
                "mean_latency_ms": (round(1000.0 * sum(samples) / len(samples), 4)
                                    if samples else None),
                "p95_latency_ms": (round(1000.0 * _percentile(srt, 0.95), 4)
                                   if samples else None),
                "peak_cpu_traced_bytes": self._peak_cpu.get(stage),
                "peak_gpu_bytes": self._peak_gpu.get(stage),
                "raw_samples_s": [round(s, 6) for s in samples],
            }
        return {
            "instrument": "cost_meter.py (perf_counter; raw samples filed, "
                          "percentiles recomputable from them)",
            "instrument_version": INSTRUMENT_VERSION,
            "cuda_available": _CUDA,
            "cpu_only": not _CUDA,
            "gpu_timing_posture": (
                "torch.cuda.synchronize() brackets gpu=True stages"
                if _CUDA else
                "no CUDA on this machine (torch absent or no device): "
                "all timings are CPU wall time via perf_counter"),
            "cpu_memory_posture": "tracemalloc peak per stage; tracemalloc "
                                  "restarted at stage boundaries, outside "
                                  "timed regions; peak covers the stage's "
                                  "warm-up + timed calls",
            "stages": stages,
        }


class _TimedCall:
    def __init__(self, meter, stage, gpu):
        self._meter = meter
        self._stage = stage
        self._gpu = bool(gpu and _CUDA)

    def __enter__(self):
        if self._gpu:
            torch.cuda.synchronize()
        self._t0 = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._gpu:
            torch.cuda.synchronize()
        dt = time.perf_counter() - self._t0
        if exc_type is None:
            self._meter._record(self._stage, dt, self._gpu)
        return False


class _StageMemory:
    def __init__(self, meter, stage):
        self._meter = meter
        self._stage = stage
        self._gpu = False

    def gpu(self):
        self._gpu = True
        return self

    def __enter__(self):
        self._meter._begin_stage_memory(self._stage, self._gpu and _CUDA)
        return self

    def __exit__(self, exc_type, exc, tb):
        self._meter._end_stage_memory(self._stage, self._gpu and _CUDA)
        return False


def merge_cost_block(results, block):
    """Merge a cost block into a run's results dict (the same dict the
    VRG harness writes to JSON), under the top-level key 'cost'. The
    instrument version is stamped here as well as in cost_block(), so
    even a hand-assembled block cannot enter a results file unstamped;
    a block carrying a different version keeps its own stamp (the skew
    is then visible in the record, never silently overwritten)."""
    stamped = dict(block)
    stamped.setdefault("instrument_version", INSTRUMENT_VERSION)
    merged = dict(results)
    merged["cost"] = stamped
    return merged
