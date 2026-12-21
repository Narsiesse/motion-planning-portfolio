# Prediction — C++ A* port, gate to B7 (registered Dec 20, 2026, before seat run)

One variable: language. Yard, blocked cells, move order, corner-cut
rule, octile 10/14 costs, heap tie-breaking (f, insertion counter),
checker, and timing protocol fixed. `astar.cpp` is a line-level port
of `yard_core.py` astar; the Python twin runs in the same script.

Compiler census first: g++, clang++, cl. No compiler on PATH ->
BLOCKED_NO_COMPILER with census and install options; no numbers
faked. That outcome is a finding, not a failure of the port.

Bars (miss stands, bars unchanged):
- C++ path reaches B7, independent checker PASS.
- Cost matches Python twin exactly: 672.
- Path cells match Python twin exactly: 55.
- Expanded count matches Python twin exactly (same tie-breaking).
- C++ steady median (100 queries) below Python steady median.
- C++ steady median below 1 ms.
- Checker recomputed cost equals C++ reported cost.

Desk smoke (VM, g++ 13.3, -O2) determines shape; seat run is the
reproduction receipt: C++ first 1.151 ms, steady median 0.805 ms;
Python first 6.558 ms, steady median 6.070 ms; speedup 7.54x;
expanded 748 both. Seat timing will differ; exact-match bars
(cost/path/expanded/checker) must not.

Fence: planner query only, grid sim, 1 m cells. Process startup and
I/O excluded (in-process timing both sides). Not a hardware,
field, or equivalence claim.
