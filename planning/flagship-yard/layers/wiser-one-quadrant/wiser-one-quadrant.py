# Wiser one quadrant
# Yard B - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# The bay and the gate positions are APPROXIMATE -
# UNVERIFIED, pending his photos tonight. Do not
# over-claim precision. The photos are the truth;
# the grid is the model.
#
# SEPARATE from the original FROBI draft and
# from Layers 1-6. Do not change them. This is the
# first Wiser build: one quadrant, same shape as
# the FROBI original, on the paired site.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The story, in his words: from FROBI, out the gate
# on the avenue, just past the Yard B road (an old
# road), back into a bay at the back of Wiser. Bear
# in at the back, hard right again, back in, wait to
# load or unload, then pull out and exit to the left
# up a slight grade hill to a gate with both a FOB
# and a pressure pad, then out to the avenue and
# turn right back to FROBI.
#
# His words, added Nov 11: Wiser also has people
# walking on painted paths at the back, going to
# staff parking lots, etc. - the same obstacle type
# as FROBI: people on painted walkways, slow, on
# walkways only.
#
# The root, first: Wiser is the mirror of FROBI.
# In at the back, hard right, back into the bay, wait,
# pull out, exit left up the grade. The difference
# is the exit: a gate that needs BOTH a FOB and a
# pressure pad. One of them alone does not open it.
# And the grade costs more - every step up the hill
# costs extra, so the planner counts it.
#
# Credit: planner and checker reused from the
# original FROBI draft. Only the Wiser map,
# the grade, and the two-part gate are new.
# The between-site drive is a separate draft -
# not built here.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (17, 10)  # back gate, top road, east end
STOP = (10, 6)    # the open area, in front of W1
W1 = (10, 1)      # the back bay, APPROXIMATE
EXIT = (2, 10)    # exit gate, FOB + pressure pad
GRADE = {(5, y) for y in range(6, 11)}
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the top road in along
    the back, the west road south, the open apron,
    the dock apron.
    Produces: a set of (x, y) paved cells."""
    paved = set()
    for x in range(2, 18):
        paved.add((x, 10))
    for y in range(6, 11):
        paved.add((5, y))
    for x in range(5, 16):
        for y in range(3, 7):
            paved.add((x, y))
    for x in range(3, 16):
        paved.add((x, 2))
    return paved


def building_cells():
    """Takes in: nothing.
    Does: lists the plant building, two rows deep on
    the south side - except the W1 bay opening itself.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(3, 16):
        for y in (0, 1):
            if (x, y) != W1:
                building.add((x, y))
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays near
    W1 - two to the west of W1, two to the east.
    W1 itself is open.
    Produces: a set of (x, y) trailer cells."""
    return {(7, 1), (8, 1), (12, 1), (13, 1)}


def walkway_cells():
    """Takes in: nothing.
    Does: lists the painted path at the back - one
    line, x = 8, from the dock apron north to the
    staff parking lots. APPROXIMATE, pending photos.
    Produces: a set of (x, y) walkway cells."""
    return {(8, y) for y in range(3, 10)}


def person_at(time):
    """Takes in: a time step, 0, 1, or 2.
    Does: lists where the person walking to the staff
    parking lots is - north along the painted path,
    one cell a step.
    Produces: a set with one (x, y) cell."""
    return {(8, 3 + 3 * time)}


def blocked_cells(gate_open=True, person=None):
    """Takes in: whether the exit gate is open, and
    optionally where a person is.
    Does: builds the no-drive set - everything that is
    not pavement, plus the building and the trailers.
    W1 is kept open: it is the bay, not a wall. If the
    gate is shut, the exit gate cell itself is blocked
    too - the truck cannot leave without the FOB AND
    the pressure pad. If a person is given, that cell
    is blocked too - a person counts as a wall.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked.discard(W1)
    if person is not None:
        blocked |= person
    if not gate_open:
        blocked.add(EXIT)
    return blocked


def get_distance(a, b):
    """Takes in: two cells.
    Does: counts the price between them using as many
    diagonal steps as it can (14 each), then straight
    steps for what is left (10 each).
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
print("Back gate (17, 10), STOP (10, 6), W1 (10, 1).")
print("Exit gate (2, 10) - FOB + pressure pad.")
print("Bay and gate positions APPROXIMATE, UNVERIFIED,")
print("pending his photos tonight.")
print("Painted path x = 8, to the staff lots - also")
print("APPROXIMATE, pending his photos tonight.")
# --- CELL ---


# The planner - the same A* as the original draft,
# with one extra: a ground price. A step costs
# GetDistance, plus 5 if the step lands on the grade
# - the west road up the hill to the exit gate. The
# guess (h) is GetDistance only, so it never counts
# MORE than the real cost left, and A* still finds
# the cheapest route. Blocked cells are never entered.
# If the waiting list runs out, there is no path.
def astar_cost(blocked, start, goal):
    """Takes in: the blocked cells, a start, a goal.
    Does: searches the waiting list lowest-total-guess
    first until it checks the goal. A step onto the
    grade costs 5 extra.
    Produces: (path, total cost), or (None, None) if
    no path exists."""
    moves = [(1, 1), (1, 0), (0, 1),
             (-1, 1), (1, -1), (-1, 0),
             (0, -1), (-1, -1)]
    open_list = []  # (f, tie-breaker, cell)
    counter = 0
    heapq.heappush(open_list,
                   (get_distance(start, goal), 0, start))
    came_from = {start: None}
    g_score = {start: 0}
    closed = set()
    while open_list:
        f, _, current = heapq.heappop(open_list)
        if current in closed:
            continue
        closed.add(current)
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path, g_score[goal]
        for dx, dy in moves:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < YARD_WIDTH):
                continue
            if not (0 <= nxt[1] < YARD_HEIGHT):
                continue
            if nxt in blocked:
                continue
            step = get_distance(current, nxt)
            if nxt in GRADE:
                step += 5  # the hill costs extra
            new_g = g_score[current] + step
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + get_distance(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None  # Waiting list ran out: no path


def price_path(path):
    """Takes in: a path.
    Does: adds up GetDistance for every step, plus 5
    for every step that lands on the grade.
    Produces: the total cost."""
    total = 0
    for i in range(1, len(path)):
        step = get_distance(path[i - 1], path[i])
        if path[i] in GRADE:
            step += 5
        total += step
    return total


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("Grade steps cost 5 extra. A shut gate is blocked.")
# --- CELL ---


def straight_line(a, b):
    """Takes in: two cells on one straight line.
    Does: builds the cells between them, one cell at a
    time, same x if the line runs north-south.
    Produces: the list of cells, a to b."""
    if a[0] == b[0]:
        step = 1 if b[1] > a[1] else -1
        return [(a[0], y) for y in
                range(a[1], b[1] + step, step)]
    step = 1 if b[0] > a[0] else -1
    return [(x, a[1]) for x in
            range(a[0], b[0] + step, step)]


def draw_yard(path, title, person=None):
    """Takes in: a path, a title, and optionally where
    a person is.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    grade cells orange-tan, painted path white,
    person magenta, start green, STOP yellow,
    W1 red, exit gate green, and the truck as an
    orange rectangle at the start, 4 long x 2 wide,
    facing west, arrow pointing west - the way in
    along the back road.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    walkway = walkway_cells()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) in trailers:
                colour = "black"
            elif (x, y) in building:
                colour = "dimgrey"
            elif person is not None and (x, y) in person:
                colour = "magenta"
            elif (x, y) in walkway:
                colour = "white"
            elif (x, y) in GRADE:
                colour = "sandybrown"
            elif (x, y) in paved:
                colour = "tan"
            else:
                colour = "lightgreen"
            ax.add_patch(
                plt.Rectangle((x, y), 1, 1, facecolor=colour)
            )
    if path:
        px = [cell[0] + 0.5 for cell in path]
        py = [cell[1] + 0.5 for cell in path]
        ax.plot(px, py, "b-o", label="route the planner picked")
    ax.add_patch(
        plt.Rectangle((START[0], START[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((EXIT[0], EXIT[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold")
    )
    ax.add_patch(
        plt.Rectangle((W1[0], W1[1]), 1, 1, facecolor="red")
    )
    # The truck is a rectangle, 4 long x 2 wide, at the
    # back gate, facing west. Centre of the start cell
    # (17.5, 10.5): x 15.5 to 19.5, y 9.5 to 11.5. The
    # arrow points west, the way in along the back road.
    ax.add_patch(
        plt.Rectangle((15.5, 9.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(14.5, 10.5), xytext=(15.5, 10.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(YARD_WIDTH + 1))
    ax.set_yticks(range(YARD_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    if path:
        ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


# --- CELL ---
# Entry - from the back gate to STOP.
# START (17, 10) west along the back road, hard right
# south down the west road, east into the open apron
# to STOP (10, 6).
# Predict first: the west road is the grade, so
# every step down it costs 5 extra. Does the planner
# still take it - is there any other way in?
blocked = blocked_cells(gate_open=True)
path_in, cost_in = astar_cost(blocked, START, STOP)
print("Entry - back gate to STOP. Route found:",
      path_in is not None)
print("  Steps:", len(path_in) - 1 if path_in else "no route")
print("  Total cost:", cost_in)
print("  Route:", path_in)
draw_yard(path_in,
          "Wiser entry - back gate to STOP\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "green = grass (no-drive), grey = building,\n"
          "black = trailers")
# --- CELL ---


# The back-up - separate, straight, 90 degrees.
# From STOP (10, 6) straight south to W1 (10, 1).
# No angle, no drift: same x all the way down.
# Then the wait: load or unload. The wait is not
# modelled - the truck simply stays at W1.
backup = straight_line(STOP, W1)
print("Back-up - straight south, STOP to W1:")
print("  Steps:", len(backup) - 1, "Cells:", backup)
print("  Same x all the way: no angle, no drift.")
print("  Then the wait - load or unload at W1.")
# --- CELL ---


# Pull-out and exit, Scenario A - gate open.
# W1 (10, 1) straight north to STOP (10, 6), then
# west to the west road, north UP the grade to the
# exit gate (2, 10). The gate needs BOTH the FOB
# and the pressure pad - here both are given.
# Predict first: the grade costs 5 a step. How many
# grade steps does the exit take - and what does
# the grade add to the total?
pull_out = straight_line(W1, STOP)
print("Pull-out - straight north, W1 to STOP:")
print("  Steps:", len(pull_out) - 1, "Cells:", pull_out)
path_out, cost_out = astar_cost(blocked, STOP, EXIT)
print("Scenario A - exit, gate open. Route found:",
      path_out is not None)
print("  Steps:", len(path_out) - 1 if path_out else "no route")
print("  Total cost:", cost_out)
print("  Route:", path_out)
draw_yard(path_out,
          "Wiser exit - STOP to the gate, up the grade\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "green = grass (no-drive), grey = building,\n"
          "black = trailers")
# --- CELL ---


# Pull-out and exit, Scenario B - THE ONE CHANGE:
# gate shut. Everything else is the same. Only the
# gate changed - no FOB, no pressure pad, no exit.
# Predict first: is there any other way out of the
# yard - or does the planner say "no path", and the
# truck waits at STOP?
blocked_shut = blocked_cells(gate_open=False)
path_shut, cost_shut = astar_cost(blocked_shut, STOP, EXIT)
print("Scenario B - exit, gate shut. Route found:",
      path_shut is not None)
if path_shut is None:
    print("  Planner answer: no path. That is the wait.")
    print("  One gate, one way out - and it needs both")
    print("  the FOB and the pressure pad.")
else:
    print("  Steps:", len(path_shut) - 1, "Cost:", cost_shut)
draw_yard(path_shut,
          "Wiser exit, gate shut: no path, wait\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "green = grass (no-drive), grey = building,\n"
          "black = trailers")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts/ends right, every step is one legal
# move on pavement, and the total adds up - grade
# steps included, 5 extra each. For the back-up it
# checks: same x, one cell south per step, ends at
# W1. For "no path" it re-runs the planner.
def check_route(blocked, path, start, goal, reported):
    """Takes in: blocked cells, a route, a start, a goal,
    and a reported total cost.
    Does: checks the route starts/ends right, every step
    is one legal move on pavement, and the total adds up.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if path[0] != start:
        return False, f"starts at {path[0]}, not {start}"
    if path[-1] != goal:
        return False, f"ends at {path[-1]}, not {goal}"
    total = 0
    for i in range(1, len(path)):
        px, py = path[i - 1]
        x, y = path[i]
        if not (0 <= x < YARD_WIDTH and
                0 <= y < YARD_HEIGHT):
            return False, f"step {i} {path[i]} is outside"
        if (x, y) in blocked:
            return False, f"step {i} {path[i]} is blocked"
        dx, dy = x - px, y - py
        if dx == 0 and dy == 0:
            return False, f"step {i} stays in place"
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        step = get_distance(path[i - 1], path[i])
        if (x, y) in GRADE:
            step += 5
        total += step
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


def check_straight(blocked, cells, start, goal,
                   south=True):
    """Takes in: blocked cells, the straight cells, a
    start, a goal, and whether the line runs south.
    Does: checks the line starts/ends right, stays on
    the same x, moves one cell a step in the right
    direction, and never lands on a blocked cell.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no straight line to check"
    if cells[0] != start:
        return False, f"starts at {cells[0]}, not {start}"
    if cells[-1] != goal:
        return False, f"ends at {cells[-1]}, not {goal}"
    for i in range(1, len(cells)):
        px, py = cells[i - 1]
        x, y = cells[i]
        if x != px:
            return False, (
                f"step {i} moves sideways to x={x} - "
                "that is drift, not a straight line"
            )
        want = py - 1 if south else py + 1
        if y != want:
            how = "south" if south else "north"
            return False, (
                f"step {i} is not one cell {how}"
            )
        if (x, y) in blocked:
            return False, f"step {i} {(x, y)} is blocked"
    how = "south" if south else "north"
    return True, (
        f"OK - straight {how}, {len(cells) - 1} steps, "
        "no angle, no drift"
    )


def check_no_path(blocked, start, goal):
    """Takes in: blocked cells, a start, a goal.
    Does: re-runs the planner with the same blocked
    cells and checks it also finds no path.
    Produces: (True, 'OK') or (False, reason)."""
    path, _ = astar_cost(blocked, start, goal)
    if path is None:
        return True, "OK - re-run also finds no path"
    return False, f"re-run found a route: {path}"


# Run the checker on entry, back-up, and both exits.
ok_in, msg_in = check_route(blocked, path_in, START, STOP,
                            cost_in)
print(f"Entry: route check {'PASS' if ok_in else 'FAIL'}"
      f" - {msg_in}")
ok_up, msg_up = check_straight(blocked, backup, STOP, W1)
print(f"Back-up: straight check {'PASS' if ok_up else 'FAIL'}"
      f" - {msg_up}")
ok_po, msg_po = check_straight(blocked, pull_out, W1, STOP,
                               south=False)
print(f"Pull-out: straight check "
      f"{'PASS' if ok_po else 'FAIL'} - {msg_po}")
ok_a, msg_a = check_route(blocked, path_out, STOP, EXIT,
                          cost_out)
print(f"Scenario A: route check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
ok_b, msg_b = check_no_path(blocked_shut, STOP, EXIT)
print(f"Scenario B: no-path check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
print("  (expect PASS - one gate, one way out, shut.)")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total for the exit - the grade left out.
ok_f, msg_f = check_route(blocked, path_out, STOP, EXIT,
                          cost_out - 25)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the grade costs 5 a step, and")
print("  the reported total left it out.)")
# 2. A route that jumps two cells.
fake_jump = [START, (15, 10), STOP]
ok_j, msg_j = check_route(blocked, fake_jump, START, STOP,
                          0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (17, 10) to (15, 10) is two cells.)")
# --- CELL ---


# People on the painted path - the exit, at three
# times. His words: Wiser also has people walking
# on painted paths at the back, going to staff
# parking lots, etc. - the same obstacle type as
# FROBI: people on painted walkways, slow, on
# walkways only. The path here is x = 8, from the
# dock apron north to the staff lots. APPROXIMATE,
# pending his photos tonight.
# The person walks north, one cell a step:
# Time 0 (8, 3), Time 1 (8, 6), Time 2 (8, 9).
# Predict first: the exit route runs west along y = 6
# through (8, 6). At which time is the person ON the
# exit route - and what does the planner say then?
for time in (0, 1, 2):
    person = person_at(time)
    blocked_t = blocked_cells(gate_open=True,
                              person=person)
    path_t, cost_t = astar_cost(blocked_t, STOP, EXIT)
    print(f"People Time {time} - person at "
          f"{sorted(person)[0]}. Route found:",
          path_t is not None)
    if path_t is None:
        print("  Planner answer: no path. Wait for the")
        print("  person to clear the exit route.")
    else:
        print("  Steps:", len(path_t) - 1,
              "Total cost:", cost_t)
    draw_yard(path_t,
              f"People Time {time} - exit with a person\n"
              "tan = pavement, white = painted path,\n"
              "magenta = person, sandy = grade (+5), grey = B",
              person=person)

# Run the checker on the three people times.
for time in (0, 1, 2):
    person = person_at(time)
    blocked_t = blocked_cells(gate_open=True,
                              person=person)
    path_t, cost_t = astar_cost(blocked_t, STOP, EXIT)
    if path_t is None:
        ok_t, msg_t = check_no_path(blocked_t, STOP, EXIT)
        print(f"People Time {time}: no-path check "
              f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
    else:
        ok_t, msg_t = check_route(blocked_t, path_t,
                                  STOP, EXIT, cost_t)
        print(f"People Time {time}: route check "
              f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
print("  (expect: Time 0 PASS, Time 1 route PASS - the")
print("  planner goes round the person, 10 steps, 131 -")
print("  and Time 2 PASS, the person has walked clear.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The entry route goes DOWN the west road, and the
#    exit route goes UP it. Why does the same road cost
#    more on the way out - and how many grade steps
#    does each way take? (Clue: the grade is the west
#    road, x = 5. Count the steps that land on it.)
# 2. Scenario B says "no path" with the gate shut. Why
#    does this gate need BOTH a FOB and a pressure pad
#    - and what would the planner need to know to say
#    "go"? (Clue: one of them alone does not open it.)
# 3. Wiser is the mirror of FROBI - in at the back,
#    hard right, back in, pull out, exit left. What is
#    the same, and what is different - and why does
#    the difference change the plan? (Clue: the exit
#    gate, and the grade. What does FROBI not have?)
# 4. A person walking to the staff lots is on the
#    exit route at Time 1 - but the planner does NOT
#    say "no path". What does it do instead - and
#    what does it cost? (Clue: count the steps and
#    the total at Time 1 against Time 0. What did
#    the route change - and would a real driver go
#    round a person, or wait?)
# Then change one thing yourself and predict before you
# run it: make the grade cost 10 a step, not 5. Does
# the entry route change - steps, cost, or nothing?
# Why?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. This draft closes when you can explain, in")
print("your own words: why Wiser is the mirror of")
print("FROBI - and why the grade and the two-part gate")
print("change the plan.")
