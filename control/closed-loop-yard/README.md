# Closed-Loop Yard Run

*Scope: a simulation exercise — a PID controller tracking a planned route on a simulated kinematic vehicle. It is not counted among this portfolio's earned closed-loop claims, which are the CARLA bench verification cycle and the ROS plan-check loop (see the top-level README, Verification & Testing). No real vehicle is driven.*

A heading-state A* planner plans a route on Yard A, and a PID controller drives a simulated kinematic bicycle vehicle along that route. The plan has 34 states at cost 34, and the checker result is PASS.

Result: with the carried gains, tracking RMSE was 4.8146 m and the vehicle did not arrive. With re-tuned gains, tracking RMSE was 0.2002 m (straight 0.0987 m, turn 0.3621 m), worst absolute error was 0.4518 m, the vehicle arrived, and its final goal distance was 0.1418 m.

Entry point: `closed-loop-yard.ipynb` (script form: `closed-loop-yard-run.py`).
