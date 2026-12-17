# Yard C - Entry blocked
# A meat-packing yard known to the driver. One
# quadrant, rough grid, 20 x 12. NOT to scale. The
# bays are approximate, not to scale - do not
# over-claim precision. The photos are the truth;
# the grid is the model.
#
# SEPARATE from the original Yard A draft and from
# Layers 1-10 and Yard B. Do not change them. This
# layer adds ONE thing only: a combo parked in the
# entryway, blocking the trucks coming in.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _64: a black truck + white trailer sits
#   across the way into the yard, blocking the
#   route to the back. Yellow line, two sides,
#   in / out. He waits when safe to go around it
#   to get to the back and do his job. It may sit
#   there 30 minutes, more or less.
# - Photo _68: the roadway into the yard, from
#   the cab, in the rain. Yellow arrows on the
#   road, yellow centre line, in / out lanes.
#   Fence on the right. Wet road, night.
#
# HIS WORDS, Nov 12, 04:21 - the scenario:
# - A combo parks in the entryway and blocks
#   other trucks entering the yard.
# - This is a common occurrence.
# - Good scenario to duplicate: the entering
#   truck finds the entry blocked, waits, or goes
#   round when safe.
#
# THE TWO LANES: the entry road has two lanes.
# In lane y = 10, out lane y = 9. The yellow line
# marks them. Going round on the out lane means
# driving against the flow - the planner shows
# the route exists; the driver decides whether
# it is safe.
#
# IMAGINED, not photographed - marked plainly:
# - The blocker cells. The combo in _64 sits
#   across the road; the model puts it at (8, 10)
#   and (9, 10) - two cells - or across both
#   lanes at Time 0. Those exact cells are the
#   model's guess, not measured.
# - The times. Time 0, 1, 2 are three pictures
#   of the same evening, not three photos. The
#   combo "may sit there 30 minutes" - the model
#   counts waits in steps, not minutes.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once and
# stop.
#
# The root, first: a blocked entry is not a
# broken planner. The planner says "no path" -
# that is a real answer, not an error. Wait, or
# go round when safe. The route is the easy
# part. Knowing WHEN to go round is the job.
#
# Credit: planner and checker reused from the
# original Yard A draft and Layers 7, 8, 10.
# Only the entryway block is new.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
GATE = (2, 10)    # T, the gate, enter lane
BACK = (14, 6)    # the open area at the back
B16 = (8, 1)      # the open bay, Yard C
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the two entry lanes
    (y = 10 in, y = 9 out), the east road south,
    the open apron, the dock lane, and the walkway
    to the washroom.
    Produces: a set of (x, y) paved cells."""
    paved = set()
    for x in range(2, 18):
        paved.add((x, 10))
        paved.add((x, 9))
    for y in range(6, 11):
        paved.add((17, y))
    for x in range(5, 18):
        for y in range(3, 7):
            paved.add((x, y))
    for x in range(4, 18):
        paved.add((x, 2))
    for y in range(3, 9):
        paved.add((16, y))
    return paved


def building_cells():
    """Takes in: nothing.
    Does: lists the warehouse, the south building,
    two rows deep - except the open bay B16.
    Bay 14 is at x = 6, Door 15 at x = 7, Bay 16
    at x = 8, Bays 19 to 22 at x = 10, 12, 14, 16.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(4, 18):
        building.add((x, 0))
        building.add((x, 1))
    building.discard(B16)
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the trailers - reefers backed in at
    Bays 14, 19, 20, 21, 22; the shipping office,
    a neat white trailer at (7, 3) by Door 15; and
    the washroom trailer at (18, 8), (19, 8), by
    the fence. B16 is open.
    Produces: a set of (x, y) trailer cells."""
    return {(6, 1), (10, 1), (12, 1), (14, 1), (16, 1),
            (7, 3), (18, 8), (19, 8)}


def extra_blocked():
    """Takes in: nothing.
    Does: lists the small stuff - the silver car
    parked by the office at (9, 3), and the green
    bin in the swing space at (9, 2).
    Produces: a set of (x, y) blocked cells."""
    return {(9, 3), (9, 2)}


def blocked_cells(extra=set()):
    """Takes in: extra blocked cells, like the
    combo parked in the entryway.
    Does: builds the no-drive set - everything
    that is not pavement, plus the building, the
    trailers, the car and the bin, plus extra.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked |= extra_blocked()
    blocked |= extra
    return blocked


def get_distance(a, b):
    """Takes in: two cells.
    Does: counts the price between them using as
    many diagonal steps as it can (14 each), then
    straight steps for what is left (10 each).
    Produces: that price. 3 across, 1 up = 34.
    From Lague's Episode 6."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if dx > dy:
        return 14 * dy + 10 * (dx - dy)
    return 14 * dx + 10 * (dy - dx)


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard is 20 x 12, one quadrant, rough.")
print("GATE (2, 10), BACK (14, 6), open bay B16 (8, 1).")
print("In lane y = 10, out lane y = 9.")
# --- CELL ---

def astar_paved(start, goal, blocked):
    """Takes in: start cell, goal cell, and the
    blocked set.
    Does: searches 8 ways for the cheapest route,
    using the same rule as the original draft. It
    waits in the open list by f = g + h, where h
    is get_distance only. When two cells cost the
    same, the one found first is checked first -
    the counter in the heap does that. Each
    visited cell keeps its parent. A cell already
    checked is skipped, unless a cheaper way to
    it shows up.
    Produces: the route as a list of cells, or
    None if the truck cannot get there."""
    moves = [(1, 1), (1, 0), (0, 1), (-1, 1),
             (1, -1), (-1, 0), (0, -1), (-1, -1)]
    open_list = []
    counter = 0
    heapq.heappush(open_list, (get_distance(start, goal),
                               counter, start))
    parent_of = {start: None}
    cost_so_far = {start: 0}
    checked = set()
    while open_list:
        f, _, current = heapq.heappop(open_list)
        if current in checked:
            continue
        checked.add(current)
        if current == goal:
            route = []
            while current is not None:
                route.append(current)
                current = parent_of[current]
            route.reverse()
            return route
        for dx, dy in moves:
            nx, ny = current[0] + dx, current[1] + dy
            if (nx, ny) in blocked:
                continue
            step = get_distance(current, (nx, ny))
            new_cost = cost_so_far[current] + step
            old = cost_so_far.get((nx, ny))
            if old is None or new_cost < old:
                cost_so_far[(nx, ny)] = new_cost
                h = get_distance((nx, ny), goal)
                counter += 1
                heapq.heappush(open_list,
                               (new_cost + h, counter,
                                (nx, ny)))
                parent_of[(nx, ny)] = current
    return None


def price_path(route):
    """Takes in: a route.
    Does: adds up the price of every move,
    including the first move out of the start.
    Produces: the total price of the whole route."""
    total = 0
    for step in range(1, len(route)):
        total += get_distance(route[step - 1], route[step])
    return total


def straight_line(a, b):
    """Takes in: two cells.
    Does: lists every cell on the straight line
    between them - maximum of dx and dy steps,
    plus 1 for where the line starts.
    Produces: a list of cells, not counting the
    last one the line reaches."""
    steps = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
    straight = []
    for t in range(steps):
        new = (a[0] + (b[0] - a[0]) * t // steps,
               a[1] + (b[1] - a[1]) * t // steps)
        straight.append(new)
    return straight


print("Planner ready. Same A* as the original draft.")
print("Route, price, and straight line, all checked.")
# --- CELL ---


def draw_yard(blocked, blocker, route, title):
    """Takes in: the blocked set, the blocker cells
    for this time, a route, and a title.
    Does: draws the yard - a picture, not a grid
    of squares. Green is grass, tan is pavement.
    The building is dimgrey, trailers are black,
    the office is white, the washroom is a black
    trailer by the fence, the car is silver, the
    bin is green. The walkway is light steel
    blue, the blocker is tomato red, the goal is
    gold. The truck is an orange rectangle at the
    gate, facing east, with an arrow for the
    direction. The route is drawn in blue. The
    names are by the site known to the driver -
    no names are used here.
    Produces: the picture, plus the title."""
    figure, axis = plt.subplots(figsize=(10, 7))
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            cell = (x, y)
            if cell in blocked:
                if cell in building_cells():
                    colour = "dimgrey"
                elif cell in trailer_cells():
                    colour = "black"
                elif cell in extra_blocked():
                    if cell == (9, 2):
                        colour = "green"
                    else:
                        colour = "silver"
                else:
                    colour = "lightgreen"
            else:
                colour = "tan"
            if cell[0] == 16 and 3 <= cell[1] <= 8:
                colour = "lightsteelblue"
            if cell in blocker:
                colour = "tomato"
            if cell == (7, 3):
                colour = "white"
            if cell == GATE:
                colour = "lime"
            if cell == BACK:
                colour = "gold"
            if cell == B16:
                colour = "red"
            axis.add_patch(plt.Rectangle((x, y), 1, 1,
                                         facecolor=colour,
                                         edgecolor="white",
                                         linewidth=0.7))
    if route:
        xs = [c[0] + 0.5 for c in route]
        ys = [c[1] + 0.5 for c in route]
        axis.plot(xs, ys, color="blue", linewidth=3,
                  solid_capstyle="round", zorder=5)
        axis.plot(xs[0], ys[0], color="blue",
                  marker="o", markersize=7, zorder=6)
        axis.plot(xs[-1], ys[-1], color="blue",
                  marker="s", markersize=7, zorder=6)
    axis.add_patch(plt.Rectangle((0.5, 9.5), 4, 2,
                                 facecolor="orange",
                                 edgecolor="black",
                                 linewidth=2, zorder=6))
    axis.annotate("", xy=(5.5, 10.5), xytext=(4.5, 10.5),
                  arrowprops=dict(arrowstyle="->",
                                  color="black",
                                  lw=2), zorder=7)
    axis.set_xlim(0, YARD_WIDTH)
    axis.set_ylim(0, YARD_HEIGHT)
    axis.set_aspect("equal")
    axis.set_title(title)
    plt.show()
    return figure, axis


print()
print("Picture maker ready. Truck is a rectangle at")
print("the gate, arrow east - facing matches travel.")
# --- CELL ---

# Time 0 - the combo sits across both lanes, 30
# minutes, more or less. In lane AND out lane are
# blocked. The entering truck finds the entry shut.
TIME0_BLOCKER = {(8, 9), (8, 10), (9, 9), (9, 10)}

# Time 1 - the combo has moved half off the road.
# Only the in lane is blocked now. The out lane
# is free - the truck can go round, against the
# flow, when safe.
TIME1_BLOCKER = {(8, 10), (9, 10)}

# Time 2 - the combo is gone. Both lanes are open
# and the truck drives straight in.
TIME2_BLOCKER = set()

print()
print("TIME 0: full block, both lanes.")
blocked_t0 = blocked_cells(TIME0_BLOCKER)
route_t0 = astar_paved(GATE, BACK, blocked_t0)
print("Route:", route_t0)

print()
print("TIME 1: in lane blocked, out lane free.")
blocked_t1 = blocked_cells(TIME1_BLOCKER)
route_t1 = astar_paved(GATE, BACK, blocked_t1)
cost_t1 = price_path(route_t1)
print("Steps:", len(route_t1) - 1, "Cost:", cost_t1)
print("Route:", route_t1)

print()
print("TIME 2: lanes clear, straight in.")
blocked_t2 = blocked_cells(TIME2_BLOCKER)
route_t2 = astar_paved(GATE, BACK, blocked_t2)
cost_t2 = price_path(route_t2)
print("Steps:", len(route_t2) - 1, "Cost:", cost_t2)
print("Route:", route_t2)

draw_yard(blocked_t1, TIME1_BLOCKER, route_t1,
          "Time 1 - go round on the out lane")
draw_yard(blocked_t2, TIME2_BLOCKER, route_t2,
          "Time 2 - lanes clear, straight in")
# --- CELL ---


def check_no_path(blocked, start, goal):
    """Takes in: blocked cells, start, goal.
    Does: runs the planner. If it says no path,
    the check passes - 'no path' is a real answer.
    If it finds one, the check fails.
    Produces: True or False, and a short line."""
    route = astar_paved(start, goal, blocked)
    if route is None:
        return True, "PASS - no path, the entry is shut"
    return False, ("FAIL - planner found a route" +
                   f" through the block: {route}")


def check_route(blocked, route, start, goal, cost):
    """Takes in: blocked cells, a claimed route,
    the start, the goal, and the claimed total.
    Does: checks each cell is not blocked, each
    move is legal, and the total adds up.
    Produces: True or False, and a short line."""
    if not route or route[0] != start:
        return False, "FAIL - route does not start at GATE"
    if route[-1] != goal:
        return False, "FAIL - route does not reach BACK"
    for step in range(len(route)):
        if route[step] in blocked:
            return (False, "FAIL - step " + str(step) +
                    " is on a blocked cell " +
                    str(route[step]))
    for step in range(1, len(route)):
        if get_distance(route[step - 1],
                        route[step]) > 14:
            return (False, "FAIL - big jump at step " +
                    str(step) + " from " +
                    str(route[step - 1]) + " to " +
                    str(route[step]) + " - no more than 14")
    if price_path(route) != cost:
        return (False, "FAIL - total does not match." +
                " Reported " + str(cost) +
                ", measured " +
                str(price_path(route)))
    return True, ("PASS - route is real, total is " +
                  str(cost))


print()
print("Checker ready. It counts every step and")
print("every move - it does not trust the report.")
# --- CELL ---

print()
print("Scenario A - Time 0, full block.")
print("The truck waits. The entry is shut.")
ok, line = check_no_path(blocked_t0, GATE, BACK)
print(line)

print()
print("Scenario B - Time 1, go round on the out lane.")
ok, line = check_route(blocked_t1, route_t1, GATE,
                       BACK, cost_t1)
print(line)
print("Steps:", len(route_t1) - 1, "Cost:", cost_t1)

print()
print("Scenario C - Time 2, lanes clear.")
ok, line = check_route(blocked_t2, route_t2, GATE,
                       BACK, cost_t2)
print(line)
print("Steps:", len(route_t2) - 1, "Cost:", cost_t2)

print()
print("Same cost, both ways. The go-round costs")
print("182 - the same as straight in. Distance only.")
print("The cost cannot see the risk of driving the")
print("out lane against the flow. The driver sees it.")

print()
print("--- Checker fakes ---")
print("Fake 1: a route straight through the blocker.")
fake_through = [GATE, (3, 10), (4, 10), (5, 10),
                (6, 10), (7, 10), (8, 10), (9, 10),
                (10, 10), (11, 9), (12, 9), (13, 9),
                (14, 9), (15, 9), (16, 8), (16, 7),
                (15, 6), (14, 6)]
ok, line = check_route(blocked_t0, fake_through, GATE,
                       BACK, 182)
print(line)

print()
print("Fake 2: doctored total - 192, not 182.")
ok, line = check_route(blocked_t2, route_t2, GATE,
                       BACK, cost_t2 + 10)
print(line)

print()
print("Fake 3: a route that jumps - GATE straight to")
print("BACK in one move.")
fake_jump = [GATE, BACK]
ok, line = check_route(blocked_t2, fake_jump, GATE,
                       BACK, 182)
print(line)

print()
print("--- Explain back, in your own words ---")
print("1. Time 0, the truck waits. What does 'no")
print("   path' mean - is the planner wrong?")
print("2. The go-round and straight in both cost")
print("   182. Does that mean the go-round is just")
print("   as safe? What does the cost not count?")
print("3. The truck stays on the in lane until")
print("   (7, 10), then dips to the out lane at")
print("   (8, 9). Why does it dip there, and not")
print("   at the gate?")
print("4. Predict first: why does the go-round cost")
print("   the same as straight in - and what would")
print("   you add to the cost to make the go-round")
print("   cost MORE? (Answer withheld - run it.)")
print()
print("Done. Same shape as Layers 7, 8, 10.")
print("One change in, one change out. The planner")
print("is not the job - knowing when to go round")
print("is the job.")
# --- CELL ---
