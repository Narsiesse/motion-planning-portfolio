Family: Days 19–23 cost change — the toy-yard A* · Relatives: Python `python/days19-23-cost-change.ipynb` and its `.py` script twin; C++ this folder; Questions `docs/questions-list-nov13.md` §1 · Map: ../../MAP.md

---
# First C++ step — the Days 19–23 planner, ported

`astar-cost-change.cpp` is the same planner as
`days19-23-cost-change.ipynb`, in C++. Same yard (20×12),
same L-shaped road, same A*, same prices (straight 10,
diagonal 14, plus the ground price of the cell stepped
onto). Nothing about the logic changed — a port is a
translation, and the test of a translation is that the
numbers come out identical.

## How it was checked (before delivery, Nov 14)

Compiled with g++ (-std=c++17 -O2 -Wall, no warnings) and
run here. All three scenarios match the Python exactly —
steps, cost, and the route itself — and each cost is
re-priced from scratch inside the program (the checker
habit) and agrees:

- Grass 0: 15 steps, cost 178 — the diagonal shortcut
- Grass 5: 15 steps, cost 208 — HIS OWN Colab run
  (Nov 13, checker PASS): road east, then the diagonal
- Grass 10: 21 steps, cost 214 — the full road

GetDistance spot checks also match the Python: 3 across
1 up = 34; 2 across 2 up = 28.

## Run it on the Mac (when study time comes)

In a terminal, in this folder:

    clang++ -std=c++17 -O2 astar-cost-change.cpp
    ./a.out

## Study note

His part, when he is rested: read it against the Python
side by side and explain the port in his own words —
what carried over unchanged, what the language forced
to change (the waiting list is a priority_queue; the
price list is a vector; the heap's tie-breaker rides
along the same way). Credit in the file header, carried
over from the Python: A* from Sebastian Lague's series
(Episodes 1–2); the weights idea from Episode 6.
