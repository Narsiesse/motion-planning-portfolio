# Yard B Bay 24 shunt
# A second food distribution yard known to the driver.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# The bays and the gate positions are APPROXIMATE -
# do not over-claim precision. The photos are the
# truth; the grid is the model.
#
# SEPARATE from the original Yard A draft, from
# Layers 1-7, and from the Yard B one-quadrant
# draft. Do not change them. This is the second
# Yard B build: the shunt backing a trailer into
# Bay 24, and the exit gate up the grade.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photos _74-_76: bay doors area, two reefers
#   parked with legs down (RF53249, RF53341); the
#   drive-in area, open wet yard; the usual only
#   one through - the lane between two reefers to
#   Bay 24 in the background (RF50002 right, 58
#   left). Usually 2-3 trailers at the doors, 1-2
#   bays available.
# - Back bay doors are 23, 24, 25, 26. Usually 24
#   is available for the shunt to back a trailer
#   into.
# - Photos _78-_79: exit gate at the top, up the
#   slope, pressure plate. Sign: "PULL FORWARD /
#   AUTOMATIC GATE WILL OPEN". Exit is the old road,
#   then right onto the main road to go back
#   to Yard A.
# - Photos _71-_73: entrance gate closed, then
#   opening. FOB and intercom on both sides, in
#   and out. Simple - do not overthink it.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The root, first: the shunt is a two-part job.
# First, the only lane through - one gap between
# parked reefers, to the one bay that is usually
# open. Second, the way out - up the grade, and
# the gate only opens if you pull forward onto the
# pressure plate. A gate you cannot open is a wall,
# and a bay that is taken is not a bay at all.
#
# Credit: planner and checker reused from the
# Yard B one-quadrant draft - same A* with a
# ground price for the grade. Only the four bays,
# the one-through lane, and the pressure plate
# are new.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (17, 10)  # drive-in, top road, east end
STOP = (10, 6)    # the open area, in front of B24
B23 = (8, 1)      # back bay 23 - trailer in
B24 = (10, 1)     # back bay 24 - usually open
B25 = (12, 1)     # back bay 25 - trailer in
B26 = (14, 1)     # back bay 26 - trailer in
EXIT = (2, 10)    # exit gate, up the grade
PLATE = (5, 8)    # pressure plate, on the grade road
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
    the south side - except the four bay openings.
    Produces: a set of (x, y) building cells."""
    building = set()
    bays = {B23, B24, B25, B26}
    for x in range(3, 16):
        for y in (0, 1):
            if (x, y) not in bays:
                building.add((x, y))
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the trailers in bays 23, 25, 26 -
    and the two parked reefers flanking the only
    lane through to Bay 24, at (7, 4), (8, 4) on
    the left and (12, 4), (13, 4) on the right.
    Bay 24 itself is open.
    Produces: a set of (x, y) trailer cells."""
    return {(8, 1), (12, 1), (14, 1),
            (7, 4), (8, 4), (12, 4), (13, 4)}


def blocked_cells(gate_open=True, bay24_open=True,
                  person=None):
    """Takes in: whether the exit gate is open,
    whether Bay 24 is open, and optionally where
    a person is.
    Does: builds the no-drive set - everything that
    is not pavement, plus the building and the
    trailers. B24 is kept open only when the bay is
    open. If the gate is shut, the exit gate cell
    itself is blocked too - the truck cannot leave
    without pulling forward onto the pressure plate.
    If a person is given, that cell is blocked too.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    if not bay24_open:
        blocked.add(B24)
    else:
        blocked.discard(B24)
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
print("Bays 23-26 on the dock face; B24 (10, 1) open.")
print("Only lane through: x = 9, 10, 11 at y = 4.")
print("Pressure plate (5, 8), exit gate (2, 10).")
# --- CELL ---


# The planner - the same A* as the Yard B one-quadrant
# draft, with one extra: a ground price. A step costs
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
    grade cells orange-tan, pressure plate cyan,
    person magenta, start green, STOP yellow, B24
    red, the other bays dark red, exit gate green,
    and the truck as an orange rectangle at the
    start, 4 long x 2 wide, facing west, arrow
    pointing west - the way in along the back road.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) in trailers:
                colour = "black"
            elif (x, y) in building:
                colour = "dimgrey"
            elif person is not None and (x, y) in person:
                colour = "magenta"
            elif (x, y) == PLATE:
                colour = "cyan"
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
        plt.Rectangle((B24[0], B24[1]), 1, 1, facecolor="red")
    )
    for bay in (B23, B25, B26):
        ax.add_patch(
            plt.Rectangle((bay[0], bay[1]), 1, 1,
                          facecolor="darkred")
        )
    # The truck is a rectangle, 4 long x 2 wide, at the
    # drive-in, facing west. Centre of the start cell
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
# Entry - from the drive-in to STOP.
# START (17, 10) west along the back road, hard
# right south down the west road, east into the
# open apron to STOP (10, 6).
# Predict first: the west road is the grade, so
# every step down it costs 5 extra. Does the planner
# still take it - is there any other way in?
blocked = blocked_cells(gate_open=True, bay24_open=True)
path_in, cost_in = astar_cost(blocked, START, STOP)
print("Entry - drive-in to STOP. Route found:",
      path_in is not None)
print("  Steps:", len(path_in) - 1 if path_in else "no route")
print("  Total cost:", cost_in)
print("  Route:", path_in)
draw_yard(path_in,
          "Yard B Bay 24 - entry, drive-in to STOP\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "green = grass (no-drive), grey = building,\n"
          "black = trailers, cyan = pressure plate")
# --- CELL ---


# The back-up - separate, straight, 90 degrees.
# From STOP (10, 6) straight south to B24 (10, 1),
# through the only lane, x = 9, 10, 11 at y = 4,
# between the two parked reefers.
# No angle, no drift: same x all the way down.
# Then the wait: load or unload. The wait is not
# modelled - the truck simply stays at B24.
backup = straight_line(STOP, B24)
print("Back-up - straight south, STOP to B24:")
print("  Steps:", len(backup) - 1, "Cells:", backup)
print("  Same x all the way: no angle, no drift.")
print("  Through the only lane, to the open bay.")
# --- CELL ---


# Scenario B - THE ONE CHANGE: Bay 24 is taken.
# Usually 24 is available - but "usually" is not
# "always". A trailer sits in 24, so the bay is
# blocked. Everything else is the same.
# Predict first: does the planner find another bay
# - 23, 25, 26 - or does it say "no path", and
# the shunt waits?
blocked_b = blocked_cells(gate_open=True,
                          bay24_open=False)
path_b, cost_b = astar_cost(blocked_b, STOP, B24)
print("Scenario B - Bay 24 taken. Route found:",
      path_b is not None)
if path_b is None:
    print("  Planner answer: no path. The shunt waits.")
    print("  No other bay is the job - 24 was the one.")
else:
    print("  Steps:", len(path_b) - 1, "Cost:", cost_b)
    print("  Route:", path_b)
# --- CELL ---


# Pull-out and exit - two ways out, one gate.
# Pull-out: B24 (10, 1) straight north to STOP
# (10, 6), the back-up run backwards. Then exit:
# west to the west road, north UP the grade to
# the exit gate (2, 10).
# Scenario C - plate pressed: the truck pulls
# forward onto the pressure plate, the gate opens,
# the truck leaves. The sign says it plainly:
# "PULL FORWARD / AUTOMATIC GATE WILL OPEN".
# Scenario D - THE ONE CHANGE: the truck stops
# short of the plate. No plate, no gate - the gate
# cell is blocked, and the truck waits at STOP.
pull_out = straight_line(B24, STOP)
print("Pull-out - straight north, B24 to STOP:")
print("  Steps:", len(pull_out) - 1, "Cells:", pull_out)
path_out, cost_out = astar_cost(blocked, STOP, EXIT)
print("Scenario C - exit, plate pressed. Route found:",
      path_out is not None)
print("  Steps:", len(path_out) - 1 if path_out else "no route")
print("  Total cost:", cost_out)
print("  Route:", path_out)
draw_yard(path_out,
          "Yard B Bay 24 - exit, plate pressed, gate open\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "cyan = pressure plate, green = grass (no-drive)")
blocked_d = blocked_cells(gate_open=False,
                          bay24_open=True)
path_d, cost_d = astar_cost(blocked_d, STOP, EXIT)
print("Scenario D - exit, stopped short of the plate.")
print("  Route found:", path_d is not None)
if path_d is None:
    print("  Planner answer: no path. Pull forward onto")
    print("  the plate, or wait - there is no other gate.")
else:
    print("  Steps:", len(path_d) - 1, "Cost:", cost_d)
draw_yard(path_d,
          "Yard B Bay 24 - exit, short of the plate: wait\n"
          "tan = pavement, sandy = grade (+5 a step),\n"
          "cyan = pressure plate, green = grass (no-drive)")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts/ends right, every step is one legal
# move on pavement, and the total adds up - grade
# steps included, 5 extra each. For the back-up it
# checks: same x, one cell south per step, ends at
# B24, and no step lands on a blocked cell. For the
# plate it checks: the exit route runs over the
# pressure plate cell - a route that never touches
# the plate never opens the gate.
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


def check_plate(path):
    """Takes in: an exit route.
    Does: checks the route runs over the pressure
    plate cell, (5, 8). A route that never touches
    the plate never opens the gate - the sign says
    pull forward onto it.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if PLATE in path:
        return True, "OK - route runs over the plate"
    return False, ("route never touches the plate - "
                   "the gate stays shut")


# Run the checker on entry, back-up, and both exits.
ok_in, msg_in = check_route(blocked, path_in, START, STOP,
                            cost_in)
print(f"Entry: route check {'PASS' if ok_in else 'FAIL'}"
      f" - {msg_in}")
ok_up, msg_up = check_straight(blocked, backup, STOP, B24)
print(f"Back-up: straight check {'PASS' if ok_up else 'FAIL'}"
      f" - {msg_up}")
ok_po, msg_po = check_straight(blocked, pull_out, B24, STOP,
                               south=False)
print(f"Pull-out: straight check "
      f"{'PASS' if ok_po else 'FAIL'} - {msg_po}")
ok_a, msg_a = check_route(blocked, path_out, STOP, EXIT,
                          cost_out)
print(f"Scenario C: route check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
ok_p, msg_p = check_plate(path_out)
print(f"Scenario C: plate check {'PASS' if ok_p else 'FAIL'}"
      f" - {msg_p}")
ok_b, msg_b = check_no_path(blocked_b, STOP, B24)
print(f"Scenario B: no-path check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
print("  (expect PASS - Bay 24 taken means no back-up.)")
ok_d, msg_d = check_no_path(blocked_d, STOP, EXIT)
print(f"Scenario D: no-path check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect PASS - short of the plate, gate shut.)")

# The checker must also CATCH bad reports. Three fakes:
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
# 3. A route that never touches the pressure plate.
fake_plate = [STOP, (9, 6), (8, 6), (7, 6), (6, 6),
              (6, 7), (6, 8), (6, 9), (6, 10), EXIT]
ok_k, msg_k = check_plate(fake_plate)
print(f"Plate-skipping route: plate check "
      f"{'PASS' if ok_k else 'FAIL'} - {msg_k}")
print("  (expect FAIL - it goes up beside the plate,")
print("  not over it. The gate stays shut.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. Bay 24 is usually open - but in Scenario B it is
#    taken. Why does the planner say "no path" instead
#    of sending the shunt to Bay 23, 25, or 26?
#    (Clue: what was the job - any bay, or Bay 24?)
# 2. The exit route runs over the pressure plate at
#    (5, 8). Why does the plate matter - and what does
#    the sign say to do? (Clue: "PULL FORWARD /
#    AUTOMATIC GATE WILL OPEN". What happens if the
#    truck stops short of the plate?)
# 3. The entry goes DOWN the grade and the exit goes
#    UP it. Count the grade steps on each way - are
#    they the same, and does the grade cost the same
#    both ways? (Clue: the grade is the west road,
#    x = 5. Count the steps that land on it.)
# 4. The only lane through is x = 9, 10, 11 at y = 4,
#    between two parked reefers. What happens if a
#    reefer parks IN the lane, at (10, 4) - does the
#    back-up still work? (Clue: the back-up is straight
#    south, same x. What is at (10, 4) then?)
# Then change one thing yourself and predict before you
# run it: move a reefer into the lane, at (10, 4).
# Does the back-up still reach B24 - and what does
# the checker say? Why?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. This draft closes when you can explain, in")
print("your own words: why the shunt's job is Bay 24,")
print("not any bay - and why the gate only opens when")
print("you pull forward onto the plate.")
