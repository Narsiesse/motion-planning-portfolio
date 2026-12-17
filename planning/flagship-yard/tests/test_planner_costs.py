# Planner cost tests - the Days 19-23 cost-change build.
#
# The build's lesson in one line: the planner finds the
# CHEAPEST route by the prices you set, not the shortest.
# Grass priced 0 -> the shortcut wins (15 steps, cost 178).
# Grass priced 10 -> the longer road wins (21 steps, cost 214).
# Grass priced 5 -> a third route wins (15 steps, cost 208).
# The build's own checker must also catch a doctored total
# and a route that jumps two cells in one step.
import re

import pytest

from conftest import PYTHON_DIR, run_script

SCRIPT = "days19-23-cost-change.py"


@pytest.fixture(scope="module")
def default_output(tmp_path_factory):
    """One run of the script as staged (grass 0 and grass 10)."""
    workdir = tmp_path_factory.mktemp("costs-default")
    return run_script(SCRIPT, workdir)


@pytest.fixture(scope="module")
def grass5_output(tmp_path_factory):
    """One run with the script's own documented one change:
    GRASS_PRICE set to 5 (the exercise printed at the end of
    the build itself). Only the knob line is touched - the
    planner, checker and yard are the staged code, unchanged.
    """
    workdir = tmp_path_factory.mktemp("costs-grass5")
    source = (PYTHON_DIR / SCRIPT).read_text()
    knob = "GRASS_PRICE = 10  # the one change: 0 in Scenario 1, 10 in 2"
    assert knob in source, "GRASS_PRICE knob line not found as expected"
    changed = source.replace(
        knob, "GRASS_PRICE = 5  # the one change: 0 in Scenario 1, 10 in 2"
    )
    variant = workdir / SCRIPT
    variant.write_text(changed)
    import os
    import subprocess
    import sys

    env = dict(os.environ, MPLBACKEND="Agg")
    proc = subprocess.run(
        [sys.executable, str(variant)],
        capture_output=True,
        text=True,
        cwd=str(workdir),
        env=env,
        timeout=180,
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def test_grass_free_shortcut_wins(default_output):
    # Scenario 1: grass costs nothing, so the diagonal shortcut
    # across the grass is the cheapest route there is.
    assert "TOTAL: 15 steps, cost 178" in default_output


def test_grass_10_road_wins(default_output):
    # Scenario 2: at 10 a cell the shortcut is priced out and
    # the planner takes the road - 6 steps longer, 104 cheaper
    # than the shortcut re-priced at the same prices.
    assert "TOTAL: 21 steps, cost 214" in default_output
    assert (
        "Scenario 1 route (the shortcut): 15 steps, cost 318"
        in default_output
    )


def test_grass_5_third_route_wins(grass5_output):
    # At 5 a cell neither the shortcut nor the road is best:
    # a third route threads the yard for 15 steps, cost 208.
    assert "Scenario 2: cost check PASS - OK - 15 steps, total 208" in (
        grass5_output
    )


def test_checker_catches_doctored_total(default_output):
    # The road route reported with the shortcut's total (178)
    # must FAIL: the checker re-adds every step itself.
    assert (
        "Doctored total: cost check FAIL - reported total 178, "
        "measured total 214" in default_output
    )


def test_checker_catches_jumping_route(default_output):
    # A route that hops two cells in one step must FAIL -
    # a truck cannot jump a cell.
    assert re.search(
        r"Jumping route: cost check FAIL - step 1 jumps from "
        r"\(2, 2\) to \(4, 2\) - not one cell",
        default_output,
    )
