# Day 8 footprint tests - the circle / inflation build.
#
# The planner moves a point; a vehicle is not a point. Before
# planning, the grid is inflated by the vehicle's radius, so a
# cell only counts if the WHOLE circle fits there. A point fits
# the narrow gap (15 steps); the circle does not - after
# inflation the gap is closed and the answer is no path. In
# the wide gap the circle fits, through the middle (15 steps).
import pytest

from conftest import run_script

SCRIPT = "day8-circle-footprint.py"


@pytest.fixture(scope="module")
def output(tmp_path_factory):
    workdir = tmp_path_factory.mktemp("day8")
    return run_script(SCRIPT, workdir)


def test_point_fits_narrow_gap(output):
    assert "Scenario A - point, narrow gap. Path found: True" in output
    assert "Scenario A - Steps: 15" in output


def test_circle_cannot_fit_narrow_gap(output):
    assert (
        "Scenario B - circle radius 1, narrow gap. Path found: False"
        in output
    )
    assert "After inflation, the gap is closed." in output


def test_circle_fits_wide_gap(output):
    assert "Scenario C - circle radius 1, wide gap. Path found: True" in (
        output
    )
    assert "Scenario C - Steps: 15" in output
    assert "Scenario C - Goes through (10, 5): True" in output


def test_footprint_checks_pass(output):
    # The second pair of eyes: every step of each found route
    # must clear every obstacle by more than the radius.
    assert (
        "Scenario A (point, narrow gap): footprint check PASS"
        in output
    )
    assert "Scenario C (circle, wide gap): footprint check PASS" in output
