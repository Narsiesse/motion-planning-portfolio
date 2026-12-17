#!/usr/bin/env python3
"""
CommonRoad drivability-checker audit -- starter code.

What this does, in plain words:
  1. Loads one CommonRoad scenario (an XML planning problem: road network,
     obstacles, and a goal region).
  2. Builds one simple baseline trajectory for the ego vehicle
     (drive straight at constant speed -- deliberately naive).
  3. Hands that trajectory to the OFFICIAL CommonRoad Drivability Checker
     and breaks its answer into separate verdicts instead of one pass/fail:
       - collision with an obstacle?
       - collision with another ego solution / road boundary (road compliance)?
       - kinematically feasible for the vehicle model (could a real car
         actually drive this)?
       - goal reached?
  4. Classifies the outcome into the audit's failure types:
       PASS / COLLISION / KINEMATIC_INFEASIBLE / GOAL_MISS /
       ROAD_NONCOMPLIANT / CHECKER_UNAVAILABLE / LOAD_ERROR
     (TIMEOUT is part of the audit taxonomy for batch planner runs; a single
     starter run has no planner loop to time out, so it is scaffold-only.)
  5. PROPOSED second layer (runs here for feasibility only): re-checks the
     same trajectory against the checker's TRUCK parameter set
     (VehicleType.TRUCK, kinematic single-track). Question it asks:
     "a trajectory that is feasible for the Ford Escort parameter set --
     does it stay feasible for a truck?" A straight line passes for both;
     the layer only starts to bite on curves. Full solution-level truck
     re-grading is scaffold-only (see README).

Verified locally on 2026-11-16 (see smoke_run.log / README status):
  commonroad-io==2024.3 + commonroad-drivability-checker==2025.4.0
  (+ commonroad-clcs for TR1 cost, + triangle for the boundary check).
  WARNING, verified the hard way: commonroad-io 2026.1 is NOT compatible
  with drivability-checker 2025.4.0 -- importing commonroad_dc fails with
  ModuleNotFoundError: No module named 'commonroad.geometry.shape'.
  Pin commonroad-io==2024.3.

Usage:
  python3 audit_starter.py [scenario.xml]
  With no argument: searches for a scenario XML bundled anywhere in the
  installed commonroad packages; if none is found (none was bundled in the
  versions tested), constructs the minimal built-in scenario below
  (one straight lanelet, one planning problem, goal at the far end).

Licence note: CommonRoad tooling is BSD-3-Clause. The road-boundary check
uses the third-party Triangle library (pip package `triangle`), which is
free for research but NOT for commercial products without a licence.
If `triangle` is not installed, the boundary verdict is reported as
UNAVAILABLE instead of crashing the whole audit -- that is deliberate:
one missing optional check must not hide the other verdicts.
"""

import argparse
import glob
import json
import os
import sys

# ---------------------------------------------------------------- imports
# Everything CommonRoad-related is imported defensively: if a package is
# missing, the script still runs and reports CHECKER_UNAVAILABLE with the
# exact import error, instead of dying with a traceback the reader has to
# decode.

IMPORT_ERRORS = {}

try:
    import numpy as np
except Exception as exc:  # pragma: no cover
    IMPORT_ERRORS["numpy"] = repr(exc)
    np = None

try:
    from commonroad.common.file_reader import CommonRoadFileReader
    from commonroad.common.solution import (
        CostFunction,
        PlanningProblemSolution,
        Solution,
        VehicleModel,
        VehicleType,
    )
    from commonroad.scenario.state import KSState
    from commonroad.scenario.trajectory import Trajectory
except Exception as exc:
    IMPORT_ERRORS["commonroad-io"] = repr(exc)

try:
    import commonroad_dc.feasibility.feasibility_checker as feasibility_checker
    from commonroad_dc.feasibility import solution_checker
    from commonroad_dc.feasibility.vehicle_dynamics import VehicleDynamics
except Exception as exc:
    IMPORT_ERRORS["commonroad-drivability-checker"] = repr(exc)


# ------------------------------------------------------- scenario loading

def find_bundled_scenario():
    """Return a scenario XML bundled with the installed packages, or None."""
    try:
        import commonroad
        import commonroad_dc

        roots = [
            os.path.dirname(commonroad.__file__),
            os.path.dirname(commonroad_dc.__file__),
        ]
    except Exception:
        return None
    for root in roots:
        for path in sorted(glob.glob(os.path.join(root, "**", "*.xml"), recursive=True)):
            return path
    return None


def build_minimal_scenario():
    """Construct the smallest honest CommonRoad planning problem in memory.

    One straight lanelet (100 m long, 3.5 m wide), ego starts at x=10 m
    driving at 8 m/s, goal is a 10 m x 3 m region centred at x=50 m to be
    reached between time steps 40 and 60. No obstacles -- the point of this
    scenario is to prove the checker pipeline end to end, not to be hard.

    Why x=10 and not x=0: with the ego centred at x=0, its front bumper
    sticks out past the start of the lanelet and the official boundary
    check (correctly) reports a boundary collision. Verified locally.
    """
    import numpy as np
    from commonroad.common.util import Interval
    from commonroad.geometry.shape import Rectangle
    from commonroad.planning.goal import GoalRegion
    from commonroad.planning.planning_problem import PlanningProblem, PlanningProblemSet
    from commonroad.scenario.lanelet import Lanelet, LaneletNetwork
    from commonroad.scenario.scenario import Scenario, ScenarioID
    from commonroad.scenario.state import InitialState, KSState

    dt = 0.1
    scenario = Scenario(
        dt, scenario_id=ScenarioID.from_benchmark_id("ZAM_Audit-1_1_T-1", "2020a")
    )
    xs = np.array([0.0, 50.0, 100.0])
    lanelet = Lanelet(
        left_vertices=np.column_stack([xs, np.full_like(xs, 1.75)]),
        center_vertices=np.column_stack([xs, np.zeros_like(xs)]),
        right_vertices=np.column_stack([xs, np.full_like(xs, -1.75)]),
        lanelet_id=100,
    )
    scenario.add_objects(LaneletNetwork.create_from_lanelet_list([lanelet]))

    initial_state = InitialState(
        time_step=0,
        position=np.array([10.0, 0.0]),
        orientation=0.0,
        velocity=8.0,
        acceleration=0.0,
        yaw_rate=0.0,
        slip_angle=0.0,
    )
    goal_state = KSState(
        time_step=Interval(40, 60),
        position=Rectangle(
            length=10.0, width=3.0, center=np.array([50.0, 0.0]), orientation=0.0
        ),
    )
    goal_region = GoalRegion(state_list=[goal_state], lanelets_of_goal_position={100: [100]})
    planning_problem_set = PlanningProblemSet(
        [PlanningProblem(1, initial_state, goal_region)]
    )
    return scenario, planning_problem_set, "built-in minimal scenario (1 straight lanelet)"


def load_scenario(path_arg):
    """Load (scenario, planning_problem_set, source_description)."""
    if path_arg:
        scenario, planning_problem_set = CommonRoadFileReader(path_arg).open()
        return scenario, planning_problem_set, f"file: {path_arg}"
    bundled = find_bundled_scenario()
    if bundled:
        scenario, planning_problem_set = CommonRoadFileReader(bundled).open()
        return scenario, planning_problem_set, f"bundled with installed packages: {bundled}"
    return build_minimal_scenario()


# ---------------------------------------------------- baseline trajectory

def build_baseline_trajectory(scenario, planning_problem_set):
    """Naive baseline: hold speed and heading, drive straight.

    If the drivability checker is importable, the states are produced by
    forward-simulating the kinematic single-track model (zero steering
    input, zero acceleration), so the trajectory is feasible by
    construction for a straight road. Otherwise, fall back to writing the
    same straight line analytically as KSStates.
    """
    import numpy as np
    from commonroad.scenario.state import InputState, KSState
    from commonroad.scenario.trajectory import Trajectory

    planning_problem = next(iter(planning_problem_set.planning_problem_dict.values()))
    initial_state = planning_problem.initial_state
    dt = scenario.dt
    n_steps = 50

    if "commonroad-drivability-checker" not in IMPORT_ERRORS:
        try:
            dynamics = VehicleDynamics.KS(VehicleType.FORD_ESCORT)
            state = dynamics.convert_initial_state(initial_state)
            states = [state]
            for step in range(n_steps):
                inputs = InputState(
                    time_step=step, steering_angle_speed=0.0, acceleration=0.0
                )
                state = dynamics.simulate_next_state(state, inputs, dt)
                states.append(state)
            return Trajectory(initial_time_step=0, state_list=states), "KS forward simulation, zero inputs"
        except Exception as exc:
            print(f"note: KS forward simulation failed ({exc!r}); using analytic fallback")

    velocity = float(initial_state.velocity)
    x0, y0 = float(initial_state.position[0]), float(initial_state.position[1])
    heading = float(initial_state.orientation)
    states = [
        KSState(
            time_step=i,
            position=np.array(
                [x0 + velocity * dt * i * np.cos(heading),
                 y0 + velocity * dt * i * np.sin(heading)]
            ),
            orientation=heading,
            velocity=velocity,
            steering_angle=0.0,
        )
        for i in range(n_steps + 1)
    ]
    return Trajectory(initial_time_step=0, state_list=states), "analytic constant-velocity straight line"


# ------------------------------------------------------------- the audit

def classify(verdicts):
    """Map the decomposed verdicts onto the audit failure taxonomy.

    Order matters: a collision is reported before infeasibility, because
    'it hit something' is the more basic failure. UNAVAILABLE sub-checks
    never decide the classification on their own.
    """
    if verdicts.get("obstacle_collision") or verdicts.get("ego_collision"):
        return "COLLISION"
    if verdicts.get("boundary_collision"):
        return "ROAD_NONCOMPLIANT"
    feasible = verdicts.get("solution_feasible")
    if feasible is False:
        return "KINEMATIC_INFEASIBLE"
    if verdicts.get("goal_reached") is False:
        return "GOAL_MISS"
    if verdicts.get("valid_solution") is True:
        return "PASS"
    if feasible and verdicts.get("goal_reached"):
        return "PASS (per-check verdicts; combined valid_solution unavailable)"
    return "UNRESOLVED"


def run_audit(scenario, planning_problem_set, trajectory):
    """Run every checker verdict separately; never let one check's
    exception (e.g. missing Triangle for the boundary check) hide the rest.
    Returns (verdicts_dict, notes_list)."""
    verdicts = {}
    notes = []

    if "commonroad-drivability-checker" in IMPORT_ERRORS:
        return {"checker_available": False}, [
            "drivability checker not importable: "
            + IMPORT_ERRORS["commonroad-drivability-checker"]
        ]

    verdicts["checker_available"] = True
    planning_problem_id = next(iter(planning_problem_set.planning_problem_dict.keys()))
    solution = Solution(
        scenario.scenario_id,
        [
            PlanningProblemSolution(
                planning_problem_id,
                VehicleModel.KS,
                VehicleType.FORD_ESCORT,
                CostFunction.TR1,
                trajectory,
            )
        ],
    )

    def record(name, fn):
        try:
            verdicts[name] = fn()
        except Exception as exc:
            verdicts[name] = "UNAVAILABLE"
            notes.append(f"{name}: {type(exc).__name__}: {exc}")

    record("solved_all_problems",
           lambda: solution_checker.solved_all_problems(planning_problem_set, solution))
    record("starts_at_correct_state",
           lambda: solution_checker.starts_at_correct_state(solution, planning_problem_set))
    # goal_reached is recorded separately: in checker 2025.4.0 a
    # missed goal RAISES GoalNotReachedException instead of returning
    # False. That exception is a verdict (the ego did not reach the
    # goal), not an unavailability -- store False so classify() can
    # return GOAL_MISS. (Joint-review fix, applied Nov 16, 2026 with
    # Narsiesse's approval; see real-scenario-run-nov16.md.)
    try:
        verdicts["goal_reached"] = solution_checker.goal_reached(
            scenario, planning_problem_set, solution)
    except solution_checker.GoalNotReachedException as exc:
        verdicts["goal_reached"] = False
        notes.append(f"goal_reached: GoalNotReachedException: {exc}")
    except Exception as exc:
        verdicts["goal_reached"] = "UNAVAILABLE"
        notes.append(f"goal_reached: {type(exc).__name__}: {exc}")
    # These three return True when there IS a collision.
    record("obstacle_collision",
           lambda: solution_checker.obstacle_collision(scenario, planning_problem_set, solution))
    record("ego_collision",
           lambda: solution_checker.ego_collision(scenario, planning_problem_set, solution))
    record("boundary_collision",
           lambda: solution_checker.boundary_collision(scenario, planning_problem_set, solution))

    try:
        feasible_map = solution_checker.solution_feasible(
            solution, scenario.dt, planning_problem_set
        )
        verdicts["solution_feasible"] = bool(feasible_map[planning_problem_id][0])
    except Exception as exc:
        verdicts["solution_feasible"] = "UNAVAILABLE"
        notes.append(f"solution_feasible: {type(exc).__name__}: {exc}")

    # Combined official verdict. NOTE: valid_solution() internally calls the
    # boundary check, so without the `triangle` package it raises instead of
    # returning False -- one more reason this audit decomposes the verdicts.
    record("valid_solution",
           lambda: bool(solution_checker.valid_solution(scenario, planning_problem_set, solution)[0]))

    # TR1 cost (only meaningful for a valid/feasible solution). Needs the
    # separate commonroad-clcs package in checker 2025.x; UNAVAILABLE is a
    # legitimate answer here, not a failure of the audit.
    try:
        from commonroad_dc.costs.evaluation import CostFunctionEvaluator

        evaluator = CostFunctionEvaluator.init_from_solution(solution)
        cost = evaluator.evaluate_solution(scenario, planning_problem_set, solution)
        verdicts["tr1_cost_raw"] = str(cost)
    except Exception as exc:
        verdicts["tr1_cost_raw"] = "UNAVAILABLE"
        notes.append(f"tr1_cost: {type(exc).__name__}: {exc}")

    # --- PROPOSED layer: truck re-grade (feasibility only) ---------------
    # VehicleType.TRUCK exists in the official parameter set (verified).
    # This re-checks trajectory feasibility under truck parameters. It is
    # NOT yet a full truck solution re-grade (collision footprint, boundary,
    # goal) -- that part is scaffold-only.
    try:
        truck_dynamics = VehicleDynamics.KS(VehicleType.TRUCK)
        truck_feasible, _ = feasibility_checker.trajectory_feasibility(
            trajectory, truck_dynamics, scenario.dt
        )
        verdicts["truck_ks_feasible_PROPOSED"] = bool(truck_feasible)
    except Exception as exc:
        verdicts["truck_ks_feasible_PROPOSED"] = "UNAVAILABLE"
        notes.append(f"truck re-grade: {type(exc).__name__}: {exc}")

    verdicts["classification"] = classify(verdicts)
    return verdicts, notes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("scenario", nargs="?", default=None,
                        help="path to a CommonRoad scenario XML (optional)")
    args = parser.parse_args(argv)

    print("=" * 72)
    print("CommonRoad drivability-checker audit -- starter run")
    print("=" * 72)
    if IMPORT_ERRORS:
        print("import problems detected:")
        for pkg, err in IMPORT_ERRORS.items():
            print(f"  - {pkg}: {err}")

    if "commonroad-io" in IMPORT_ERRORS:
        print(json.dumps({"classification": "LOAD_ERROR",
                          "reason": "commonroad-io not importable",
                          "detail": IMPORT_ERRORS["commonroad-io"]}, indent=2))
        return 2

    try:
        scenario, planning_problem_set, source = load_scenario(args.scenario)
    except Exception as exc:
        print(json.dumps({"classification": "LOAD_ERROR",
                          "reason": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 2

    print(f"scenario source : {source}")
    print(f"scenario id     : {scenario.scenario_id}")
    print(f"dt              : {scenario.dt} s")
    print(f"dynamic obstacles in scenario: {len(scenario.dynamic_obstacles)}")
    print(f"static obstacles in scenario : {len(scenario.static_obstacles)}")

    trajectory, traj_source = build_baseline_trajectory(scenario, planning_problem_set)
    final = trajectory.state_list[-1]
    print(f"baseline trajectory: {traj_source}")
    print(f"  states: {len(trajectory.state_list)}, final position: {list(final.position)}")

    verdicts, notes = run_audit(scenario, planning_problem_set, trajectory)
    print("\nstructured verdict:")
    print(json.dumps(verdicts, indent=2, default=str))
    if notes:
        print("\nnotes (sub-checks that could not answer, and why):")
        for note in notes:
            print(f"  - {note}")
    print("\nplain-words summary:")
    if not verdicts.get("checker_available"):
        print("  The drivability checker itself could not be imported, so no")
        print("  verdict exists. That is a CHECKER_UNAVAILABLE result, not a")
        print("  pass and not a fail. See the import error above.")
    else:
        print(f"  classification: {verdicts.get('classification')}")
        print("  Read the decomposed verdicts above one by one -- the whole")
        print("  point of this audit is that 'failed' is not one thing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
