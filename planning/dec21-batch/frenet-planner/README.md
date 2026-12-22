# Frenet planner - 3050

Plain words first. A Frenet planner stops thinking in map coordinates (x, y)
and thinks in road coordinates: **s** = how far along the lane centre line,
**d** = how far sideways from it. Truck picture: s is your odometer along the
route, d is how far your truck sits left or right of lane centre. Planning
becomes two small questions - how fast along s, and how far over in d - instead
of one big x/y question.

How it works here: sample 117 candidates (end offset d1 from -3 to +3 m, end
speed 6/8/10 m/s, horizon 3/4/5 s). Each candidate is a smooth polynomial -
quintic sideways (position/velocity/acceleration pinned at both ends, so the
lane change starts and ends gently), quartic along s. Throw out any candidate
that leaves the lane, breaks accel/jerk limits, ends before clearing the
obstacle, or comes within the 0.9 m half-width margin of an obstacle. Keep
the cheapest survivor (jerk comfort + time + end offset + end speed). If none
survive, return no path rather than a colliding one. The reference line is a
60 m radius arc, so the s/d-to-x/y conversion is exercised on a curve.

Four scenarios: clear road; obstacle dead centre at s=18 m; obstacle offset
to d=+1.8 m; a wall across the whole lane. A naive centreline arm (hold d=0,
no planning) runs beside it as the contrast.

What it proves if the bars pass: the lattice finds a smooth, in-lane,
margin-clearing lane shift where holding centre collides, shifts less when
the obstacle is already offset, and honestly returns no path when the lane
is walled. What it does not prove: real-world driving. One segment is one
sideways move - it cannot weave an S between staggered obstacles (that needs
replanning in a loop, not built here), there is no stop manoeuvre in the
candidate set, obstacles are known circles, and every weight and limit is
chosen. Pure stdlib, seconds.
