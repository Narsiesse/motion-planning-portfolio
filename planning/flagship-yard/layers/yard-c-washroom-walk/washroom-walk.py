# Yard C - Walk to the washroom
# A meat-packing yard known to the driver. One
# quadrant, rough grid, 20 x 12. NOT to scale. The
# bays are approximate, not to scale - do not
# over-claim precision. The photos are the truth;
# the grid is the model.
#
# SEPARATE from the original Yard A draft and from
# Layers 1-10 and Yard B. Do not change them. This
# layer adds ONE thing only: a person walking in
# the yard to the washroom trailer - an obstacle
# and a pedestrian safety scene.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _60: the washroom trailer in the
#   distance, centre, by staff parking and the
#   fence. Drivers walk to and from it across
#   the open yard - people on foot in a truck
#   yard at night.
# - Photo _61: the same trailer, left edge.
# - Photo _68: the roadway into the yard, from
#   the cab, in the rain. Yellow arrows on the
#   road, yellow centre line, in / out lanes.
#
# HIS WORDS, Nov 12, 04:21 - the scenario:
# - People walking in the yard to the washroom
#   trailer is a good obstacle and pedestrian
#   safety scene.
#
# THE WALKWAY: a painted walkway runs north on
# column x = 16, from the dock area to the
# washroom door at (16, 7). The washroom is the
# trailer at (18, 8), (19, 8), by the fence,
# across the east road. The truck's entry route
# turns the corner at (16, 8) and (16, 7) - the
# walkway and the truck's corner cross there.
#
# IMAGINED, not photographed - marked plainly:
# - The person's walk. No photo shows a person
#   walking. The model says: the person steps
#   onto the walkway at (16, 3) at time 11,
#   walks north one cell a step, reaches the
#   washroom door at (16, 7) at time 15, and
#   goes inside. The start time, the walk, and
#   the door are the model's guess, not
#   measured. If a photo moves the walkway or
#   the door, the map moves, not the rule.
# - The truck's entry is the same as the
#   entry-blocked layer's Time 2 - lanes clear.
#
# THE PERSON GOES INSIDE: after the last step
# of their walk, the person is gone from the
# yard - they are inside the washroom. The
# checker stops counting them after that. That
# is a choice, stated plainly: a person who has
# gone inside is not on the road any more. If
# the checker held them at the door forever, no
# wait would ever clear the crossing - and that
# is not what happens in the real yard.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once and
# stop.
#
# The root, first: a person on foot owns the
# lane until they clear it. The truck waits.
# One step of patience - wait 1 - is the whole
# difference between a meet and a pass.
#
# Credit: planner and checker reused from the
# original Yard A draft and Layers 7, 8, 10.
# Only the person walking is new.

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


def draw_yard(blocked, blocker, route, person, title):
    """Takes in: the blocked set, the blocker cells
    for this time, a route, the person's walk, and
    a title.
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
    person's walk is drawn in magenta, with a
    dot where they step onto the walkway and a
    square at the washroom door. The names are by
    the site known to the driver - no names are
    used here.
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
    if person:
        px = [c[0] + 0.5 for c in person]
        py = [c[1] + 0.5 for c in person]
        axis.plot(px, py, color="magenta", linewidth=3,
                  solid_capstyle="round", zorder=5)
        axis.plot(px[0], py[0], color="magenta",
                  marker="o", markersize=7, zorder=6)
        axis.plot(px[-1], py[-1], color="magenta",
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

# The entry route - lanes clear, straight in.
# The truck turns the corner at (16, 8) and
# (16, 7), then west to BACK.
PERSON_START = 11
PERSON_WALK = [(16, 3), (16, 4), (16, 5), (16, 6),
               (16, 7)]


def person_timeline(start):
    """Takes in: the time the person steps onto
    the walkway.
    Does: builds their timeline - None before
    they step on, one cell a step north, then
    None after they go inside the washroom.
    Produces: a list, one cell or None per step."""
    return [None] * start + PERSON_WALK


def truck_timeline(route, wait):
    """Takes in: the entry route, and how many
    steps the truck waits at the gate.
    Does: holds the truck at GATE for the wait,
    then drives the route.
    Produces: a list, one cell per time step."""
    return [GATE] * (wait + 1) + route[1:]


print()
print("Entry, lanes clear - the same route as the")
print("entry-blocked layer's Time 2.")
blocked = blocked_cells()
route = astar_paved(GATE, BACK, blocked)
cost = price_path(route)
print("Steps:", len(route) - 1, "Cost:", cost)
print("Route:", route)
print("Corner at (16, 8) time 14, (16, 7) time 15.")

print()
print("The person: steps onto the walkway at")
print("(16, 3) at time 11, walks north one cell")
print("a step, reaches the washroom door at")
print("(16, 7) at time 15, then goes inside.")
person = person_timeline(PERSON_START)
print("Walk:", PERSON_WALK)

draw_yard(blocked, set(), route, PERSON_WALK,
          "Person on the walkway, truck coming in")
# --- CELL ---


def check_encounter(blocked, time_a, time_b):
    """Takes in: blocked cells, the truck's
    timeline, and the person's timeline. A
    timeline holds a cell per time step, or
    None - the person is None before they step
    onto the walkway and after they go inside.
    The truck is never None.
    Does: checks every time step - the truck on
    a blocked cell, the person on a blocked
    cell, both on the same cell, or swapping
    cells (a head-on meet). A move of more
    than 14 means a jump.
    Produces: True or False, and a short line."""
    total = max(len(time_a), len(time_b))
    last_a = time_a[-1]
    for t in range(total):
        a = time_a[t] if t < len(time_a) else last_a
        b = time_b[t] if t < len(time_b) else None
        if a in blocked:
            return (False, "FAIL - time " + str(t) +
                    ": truck on blocked cell " + str(a))
        if b is not None:
            if b in blocked:
                return (False, "FAIL - time " + str(t) +
                        ": person on blocked cell " +
                        str(b))
            if a == b:
                return (False, "FAIL - time " + str(t) +
                        ": truck and person both at " +
                        str(a) + " - meet")
            if t > 0:
                if t - 1 < len(time_a):
                    pa = time_a[t - 1]
                else:
                    pa = last_a
                if t - 1 < len(time_b):
                    pb = time_b[t - 1]
                else:
                    pb = None
                if pb is not None and a == pb and b == pa:
                    return (False, "FAIL - time " +
                            str(t - 1) + "-" + str(t) +
                            ": swap " + str(pa) + " and " +
                            str(pb))
        if t > 0:
            if t - 1 < len(time_a):
                pa = time_a[t - 1]
            else:
                pa = last_a
            if get_distance(pa, a) > 14:
                return (False, "FAIL - time " + str(t) +
                        ": truck jumped from " + str(pa) +
                        " to " + str(a))
    return (True, "PASS - no meet in " + str(total) +
            " time steps")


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
print("Scenario A - wait 0, enter straight away.")
truck_a = truck_timeline(route, 0)
ok, line = check_encounter(blocked, truck_a, person)
print(line)

print()
print("Scenario B - wait 1 step at the gate.")
truck_b = truck_timeline(route, 1)
ok, line = check_encounter(blocked, truck_b, person)
print(line)
print("Total time:", len(truck_b) - 1, "steps")

print()
print("Scenario C - wait 2 steps at the gate.")
truck_c = truck_timeline(route, 2)
ok, line = check_encounter(blocked, truck_c, person)
print(line)
print("Total time:", len(truck_c) - 1, "steps")

print()
print("One step of patience is the whole")
print("difference. Wait 1 passes - the person is")
print("inside one step before the truck reaches")
print("the door. That is the margin - one step.")

print()
print("--- Checker fakes ---")
print("Fake 1: doctored total - 192, not 182.")
ok, line = check_route(blocked, route, GATE, BACK,
                       cost + 10)
print(line)

print()
print("Fake 2: a route that jumps - GATE straight")
print("to BACK in one move.")
fake_jump = [GATE, BACK]
ok, line = check_route(blocked, fake_jump, GATE,
                       BACK, 182)
print(line)

print()
print("Fake 3: a route that cuts south across")
print("the grass, from (9, 9) down to (9, 6).")
fake_grass = [GATE, (3, 10), (4, 9), (5, 9), (6, 9),
              (7, 9), (8, 9), (9, 9), (9, 8), (9, 7),
              (9, 6), (10, 6), (11, 6), (12, 6),
              (13, 6), (14, 6)]
ok, line = check_route(blocked, fake_grass, GATE,
                       BACK, 182)
print(line)

print()
print("--- Explain back, in your own words ---")
print("1. Wait 0 fails at time 15, both at")
print("   (16, 7). What is (16, 7) - and why does")
print("   the truck have to pass through it?")
print("2. Wait 1 passes. How much margin is there")
print("   - one step, or more? Where does the")
print("   margin come from?")
print("3. The person is None before time 11 and")
print("   after time 15. What does None mean here")
print("   - and what would go wrong if the")
print("   checker held them at (16, 7) forever?")
print("4. Predict first: the person steps onto the")
print("   walkway at time 10, not 11 - does the")
print("   no-wait entry still fail? (Answer")
print("   withheld - run it.)")
print()
print("Done. Same shape as Layers 7, 8, 10, and")
print("the entry-blocked layer. One change in,")
print("one change out. A person on foot owns the")
print("lane until they clear it. The truck waits.")
# --- CELL ---
