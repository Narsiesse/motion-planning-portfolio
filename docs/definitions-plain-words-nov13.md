# Definitions — plain words — Nov 13, 2026

All the terms for the A* planner, one line each. Saved for review.

## The four

- **Planner (route-finder)** — finds the path. Works out which cells to go through from start to target, the cheapest route. All thinking, no driving.
- **Follower (the driver part)** — drives the path. Steers the truck along the route the planner gave it, waypoint to waypoint, step by step. It doesn't choose the route, it follows it.
- **Unit** — the truck itself, in the yard. The thing that moves.
- **Tracking error** — how far the follower drifts off the plan as it drives it. Zero is the ideal; in reality there's always some to adjust for.

## The search

- **Node / cell** — one square on the grid. The yard is a grid of cells; each cell is a place the truck can be.
- **Start** — where the truck begins. **Goal (target cell)** — where it has to get to.
- **OPEN (waiting list)** — the cells waiting to be checked. **CLOSED (checked list)** — the cells already checked.
- **g** — what you've paid so far, the cost of the steps already taken.
- **h (the guess)** — the cheapest the rest could be. Distance only, no penalties — that's why it can never guess too high.
- **f** — the total guess. g + h.
- **Cost** — what the ground charges. Distance (10 straight, 14 diagonal) plus the ground price of the cell you enter.
- **GetDistance** — the distance between two cells. 10 straight, 14 diagonal.
- **Ground price (penalty)** — what a cell charges on top of distance. Grass price is one.
- **No path** — the waiting list is empty and no route exists. A real answer, not an error.

## The route

- **Waypoint** — one pin on the route you must pass through. START, STOP, B7 are waypoints. A route is a list of waypoints.
- **Array** — a numbered row of boxes, all the same kind of thing. The route is an array of cells.
- **Callback** — "call me back when it's ready." Code handed over to run later, when the path is done.
- **Path request** — start, end, and the callback. The three things that go in.
- **Request manager** — does one path at a time and keeps the rest waiting in a queue.

## The driving

- **Heading (facing)** — which way the truck is pointing.
- **State** — a cell plus a facing. That's what the planner tracks from Day 13 on.
- **Turn** — a move that changes facing. Costs 2 in the Days 15–16 model.
- **Arc** — a turn spread over many steps, heading changing gradually. Not one sharp hop.
- **Look-ahead** — how far ahead the follower aims. 2 for the yard, 4 for a long road turn.
- **Articulation** — the fold angle between tractor and trailer.
- **Footprint** — the space the truck and trailer take up. The rectangle that has to fit every step.
- **Checker (second pair of eyes)** — verifies the planner's route step by step, re-adds the cost itself, catches doctored totals and jumping routes.
