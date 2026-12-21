# C++ A* port — gate to B7 vs Python twin

One variable: language. Line-level C++17 port of `yard_core.py`
astar; independent checker grades the C++ path; cost/path/expanded
compared to the Python twin in the same script; first-query and
steady latency both sides. Bars registered in `PREDICTION.md`
before the seat run; miss stands.

Runner v2 (Dec 20 seat iteration): compiler census checks PATH and
the standard Windows install locations (LLVM, MSYS2, VS 2022
Build Tools); cl builds through vcvars64; if one compiler fails to
build, the next is tried and every attempt is recorded in the JSON.
No compiler anywhere -> BLOCKED_NO_COMPILER, no numbers faked.

Fence: planner query only, grid simulation, 1 m cells. Startup and
I/O excluded. Not a hardware, field, or equivalence claim.
