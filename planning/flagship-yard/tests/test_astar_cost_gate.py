"""Cost regression gate — the yard A* planning call.

The golden-output suite in this directory gates on what the planner
*returns*. This gate adds the second half: what the planner *costs*.
It times the standard yard instance (gate (10,35) -> B7 (63,1) on the
226x83 yard, the instance the cost record was built on) and fails the
build if the median call latency drifts past the registered bar.

The bar, and why it is loose: the desk reference is the median of the
100 filed A* samples in the Jan 1 2027 cost record (two runs of 50,
cost-instrumentation yard-cost-run1/2.json): median 19.44 ms on the
desk VM (quiet machine, pure Python). The bar is 3x that median —
58.3 ms. Hosted CI runners vary; a 3x bar cannot trip on machine
variance, and is not meant to. It exists to catch a real regression —
an algorithmic change that makes the standard call several times
more expensive — the same way the golden tests catch a changed path.

The gate also asserts the deterministic output (path cost 672, 748
cells expanded, 55 path cells — the filed reference) before it times
anything: a fast planner returning a different path fails here on
correctness, not on cost.

Reference figures and method: COST-SCHEMA-jan1.md (cost record,
Jan 1 2027) — latency reported as mean + CI + n from filed raw
samples; this gate uses the median of its own fresh samples as the
regression statistic because a median is the sturdiest single number
to compare across machines.

Module location: the test finds yard_core.py under the repo's
planning/ tree (the flagship yard's own copy governs). Set
YARD_CORE_DIR to point at a specific copy (desk runs). Set
YARD_ASTAR_BAR_MS to override the bar (negative-control runs only —
a gate that cannot fail is not a gate, and the override exists so
that can be proven).
"""
import os
import statistics
import sys
import time
from pathlib import Path

import pytest

DESK_MEDIAN_MS = 19.4395          # filed reference, see docstring
BAR_MS = float(os.environ.get("YARD_ASTAR_BAR_MS", 3.0 * DESK_MEDIAN_MS))
WARMUP_CALLS = 5
SAMPLE_CALLS = 25
EXPECTED = {"path_cells": 55, "cost": 672, "expanded": 748}


def _load_yard_core():
    override = os.environ.get("YARD_CORE_DIR")
    if override:
        candidates = [Path(override) / "yard_core.py"]
    else:
        repo_root = Path(__file__).resolve().parents[3]
        candidates = sorted(repo_root.glob("planning/**/yard_core.py"))
    for path in candidates:
        if path.is_file():
            sys.path.insert(0, str(path.parent))
            import yard_core
            return yard_core
    raise AssertionError(
        "cost gate: no yard_core.py found under planning/ — the gate "
        "cannot run without its subject, so it fails rather than skips")


def test_astar_cost_regression_gate():
    yard = _load_yard_core()

    # Correctness first: the filed deterministic reference.
    path, cost, expanded = yard.astar(yard.BLOCKED, yard.START, yard.B7)
    assert (len(path), cost, expanded) == (
        EXPECTED["path_cells"], EXPECTED["cost"], EXPECTED["expanded"]), (
        "yard A* output differs from the filed reference "
        f"(cells={len(path)}, cost={cost}, expanded={expanded})")

    for _ in range(WARMUP_CALLS):
        yard.astar(yard.BLOCKED, yard.START, yard.B7)

    samples_ms = []
    for _ in range(SAMPLE_CALLS):
        t0 = time.perf_counter()
        yard.astar(yard.BLOCKED, yard.START, yard.B7)
        samples_ms.append(1000.0 * (time.perf_counter() - t0))

    median_ms = statistics.median(samples_ms)
    assert median_ms <= BAR_MS, (
        f"yard A* cost regression: median call {median_ms:.2f} ms "
        f"(n={len(samples_ms)}, min {min(samples_ms):.2f}, "
        f"max {max(samples_ms):.2f}) exceeds the bar {BAR_MS:.1f} ms "
        f"(3x the desk median {DESK_MEDIAN_MS} ms, Jan 1 2027 record)")
