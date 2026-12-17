# Yard C - Truck stopped by the office
# A meat-packing yard known to the driver. One
# quadrant, rough grid, 20 x 12. NOT to scale. The
# bays are approximate, not to scale - do not
# over-claim precision. The photos are the truth;
# the grid is the model.
#
# SEPARATE from the original Yard A draft and from
# Layers 1-10 and Yard B. Do not change them. This
# layer adds ONE thing only: a truck stopped near
# the shipping office trailer, in the truck's
# way to the back - a normal situation.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _57: the shipping office, a neat white
#   trailer with a lit window, wooden stairs, and
#   a plywood skirt, next to Bays 14 and 16, by
#   Door 15. The green bin sits in the middle
#   of the apron, in front of the Bay 16 and 17
#   area, by a yellow bollard - in the swing and
#   approach space.
# - Photo _58: the office again, the lit window
#   and the wooden stairs, by Door 15.
# - Photo _59: Bay 16 with a Conestoga reefer
#   backed in, Door 15 between Bay 16 and
#   Bay 14, the silver car parked by the office.
# - Photo _68: the roadway into the yard, from
#   the cab, in the rain. Yellow arrows on the
#   road, yellow centre line, in / out lanes.
#
# HIS WORDS, Nov 12, 04:21 - the scenario:
# - A truck stopped near the shipping office
#   (trailer) is a normal situation.
# - Good to recreate: the entering truck finds
#   the way to the back blocked and goes round
#   when safe, or waits.
#
# WHERE THE TRUCK STOPS: the apron lane west
# runs along y = 6, from the corner at (16, 7)
# to the far west at BACKW (5, 6), where the
# truck does its job. A truck stopped at
# (8, 6) and (9, 6) sits on that lane, right in
# front of the office. The truck can dip south
# to y = 5 to go round it, or hold at (14, 6)
# - on the lane, east of the stopped truck -
# and wait for it to move on.
#
# THE ENTRY LANE HERE: the entry route runs on
# the out lane (y = 9). That is the planner's
# cheapest route for this goal, and it costs the
# same 272 as the in-lane route. More than one
# route costs 272; the planner returns one of
# them. The entry lane is not this layer's
# question - the stopped truck is.
#
# IMAGINED, not photographed - marked plainly:
# - The stopped truck's cells. No photo shows a
#   truck stopped at (8, 6) and (9, 6). The
#   model puts it there because that is the
#   lane in front of the office. Those exact
#   cells are the model's guess, not measured.
# - The wait. The model says the stopped truck
#   moves on after 5 steps. That is the
#   model's guess - in the real yard it may sit
#   there longer. The count is in steps, not
#   minutes.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once and
# stop.
#
# The root, first: a stopped truck is not a
# wall forever. Go round now, or wait for it to
# move on. The go-round is faster - 26 steps
# against 31 - but it drives the apron past
# the office, and the cost cannot see that
# risk either. The driver sees it.
#
# Credit: planner and checker reused from the
# original Yard A draft and Layers 7, 8, 10.
# Only the stopped truck is new.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
GATE = (2, 10)    # T, the gate, enter lane
BACK = (14, 6)    # the open area, and the hold
BACKW = (5, 6)    # the far west, where the job is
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
print("GATE (2, 10), BACK (14, 6), BACKW (5, 6), B16 (8, 1).")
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
    blue, the stopped truck is tomato red, the
    goal is gold. The truck is an orange
    rectangle at the gate, facing east, with an
    arrow for the direction. The route is drawn
    in blue. The names are by the site known to
    the driver - no names are used here.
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
            if cell == BACKW:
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

# The stopped truck sits on the lane in front
# of the office, at (8, 6) and (9, 6).
STOPPED = {(8, 6), (9, 6)}

print()
print("Direct - the stopped truck is gone.")
blocked_clear = blocked_cells()
route_direct = astar_paved(GATE, BACKW, blocked_clear)
cost_direct = price_path(route_direct)
print("Steps:", len(route_direct) - 1, "Cost:",
      cost_direct)
print("Route:", route_direct)

print()
print("Stopped truck there - go round, south to y = 5.")
blocked_stop = blocked_cells(STOPPED)
route_round = astar_paved(GATE, BACKW, blocked_stop)
cost_round = price_path(route_round)
print("Steps:", len(route_round) - 1, "Cost:",
      cost_round)
print("Route:", route_round)

print()
print("Wait - hold at (14, 6) for 5 steps, then")
print("drive the direct route once it moves on.")
hold_at = route_direct.index(BACK)
route_wait = route_direct[:hold_at + 1] + [BACK] * 5 + \
    route_direct[hold_at + 1:]
print("Total time:", len(route_wait) - 1, "steps")
print("Price is still", cost_direct, "- a wait")
print("costs no distance, only time.")

draw_yard(blocked_stop, STOPPED, route_round,
          "Stopped truck - go round south")
draw_yard(blocked_clear, set(), route_direct,
          "Stopped truck gone - direct")
# --- CELL ---


def check_route(blocked, route, start, goal, cost):
    """Takes in: blocked cells, a claimed route,
    the start, the goal, and the claimed total.
    Does: checks each cell is not blocked, each
    move is legal, and the total adds up.
    Produces: True or False, and a short line."""
    if not route or route[0] != start:
        return False, "FAIL - route does not start at GATE"
    if route[-1] != goal:
        return (False, "FAIL - route does not reach " +
                str(goal))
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
print("Scenario A - stopped truck there, go round.")
ok, line = check_route(blocked_stop, route_round,
                       GATE, BACKW, cost_round)
print(line)
print("Steps:", len(route_round) - 1, "Cost:",
      cost_round)

print()
print("Scenario B - stopped truck gone, direct.")
ok, line = check_route(blocked_clear, route_direct,
                       GATE, BACKW, cost_direct)
print(line)
print("Steps:", len(route_direct) - 1, "Cost:",
      cost_direct)

print()
print("Scenario C - wait 5 at (14, 6), then direct.")
print("The hold is ON the lane - nobody is behind,")
print("so it works here. What would change if")
print("another truck came in behind?")
ok, line = check_route(blocked_clear, route_wait,
                       GATE, BACKW, cost_direct)
print(line)
print("Total time:", len(route_wait) - 1, "steps")
print("Go round: 26 steps. Wait, then direct: 31.")
print("Going round is faster - but it drives the")
print("apron past the office, and the cost cannot")
print("see that risk either.")

print()
print("--- Checker fakes ---")
print("Fake 1: a route straight through the stopped")
print("truck, at (8, 6) and (9, 6).")
fake_through = route_direct
ok, line = check_route(blocked_stop, fake_through,
                       GATE, BACKW, 272)
print(line)

print()
print("Fake 2: doctored total - 282, not 272.")
ok, line = check_route(blocked_clear, route_direct,
                       GATE, BACKW, cost_direct + 10)
print(line)

print()
print("Fake 3: a route that jumps - GATE straight")
print("to BACKW in one move.")
fake_jump = [GATE, BACKW]
ok, line = check_route(blocked_clear, fake_jump,
                       GATE, BACKW, 272)
print(line)

print()
print("--- Explain back, in your own words ---")
print("1. The go-round costs 280, the direct route")
print("   272. Same 26 steps. Where do the extra 8")
print("   come from - which moves cost more?")
print("2. Waiting costs no distance - the price is")
print("   still 272 - but 5 more steps of time.")
print("   When is waiting worth it, and when is")
print("   going round worth it?")
print("3. The hold at (14, 6) is on the lane. What")
print("   would change if another truck came in")
print("   behind while this one waits?")
print("4. Predict first: move the stopped truck one")
print("   cell east, to (9, 6) and (10, 6). Does")
print("   the go-round still cost 280? (Answer")
print("   withheld - run it.)")
print()
print("Done. Same shape as Layers 7, 8, 10, and")
print("the other Yard C layers. One change in,")
print("one change out. A stopped truck is not a")
print("wall forever - go round, or wait.")
# --- CELL ---
