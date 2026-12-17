# FROBI checker tests - the feasibility build.
#
# One quadrant of the yard, grass as no-drive. A parked combo
# (PC) standing on the road leaves no way through, and the
# planner's "no path" IS the answer - the truck waits. With PC
# parked off the road, the route to the stop point in front of
# the target bay is 20 steps, cost 208, and the straight
# back-up into the bay is part of the checked result. The
# build's checker must pass the real route and catch a
# doctored total, a jumping route and an angled back-up.
import pytest

from conftest import run_script

SCRIPT = "frobi-feasibility.py"


@pytest.fixture(scope="module")
def output(tmp_path_factory):
    workdir = tmp_path_factory.mktemp("frobi-checker")
    return run_script(SCRIPT, workdir)


def test_scenario_a_no_path_is_the_answer(output):
    # PC on the road blocks the only way south and grass is
    # no-drive, so there is no route - and that is correct.
    assert "Scenario A - PC on the road. Route found: False" in output
    assert "Scenario A: planner said no path: True" in output


def test_scenario_b_route_numbers(output):
    assert "Scenario B - PC parked. Route found: True" in output
    assert "Total cost: 208" in output


def test_checker_passes_the_real_route(output):
    assert (
        "Scenario B: route check PASS - OK - 20 steps, total 208"
        in output
    )


def test_checker_passes_the_straight_backup(output):
    assert (
        "Back-up: straight check PASS - OK - straight back, "
        "5 steps, no angle, no drift" in output
    )


def test_checker_catches_doctored_total(output):
    # The real route reported at 218 instead of 208 must FAIL.
    assert (
        "Doctored total: route check FAIL - reported total 218, "
        "measured total 208" in output
    )


def test_checker_catches_jumping_route(output):
    assert (
        "Jumping route: route check FAIL - step 1 jumps from "
        "(2, 10) to (4, 10) - not one cell" in output
    )


def test_checker_catches_angled_backup(output):
    # A back-up that drifts sideways ends beside the bay, not
    # in it - the straight check must FAIL it.
    assert (
        "Angled back-up: straight check FAIL - ends at (15, 1), "
        "not (14, 1)" in output
    )
