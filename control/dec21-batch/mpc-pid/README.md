# MPC vs PID lateral control
Receding-horizon MPC (linearized bicycle + actuator state, curvature
preview, quadratic cost, exact finite-horizon DP solve each step, steer
clipped) against the reactive PID baseline on identical synthetic plant
and scenarios, graded by an independent checker recounting traces.
Interview sentence: "I implemented a receding-horizon MPC with a homemade
exact DP solver and graded it against my PID baseline on the same plant -
preview and constraint handling are what the optimizer buys, compute time
is the price; it is a synthetic lateral model, not a solver-library or
hardware claim."
