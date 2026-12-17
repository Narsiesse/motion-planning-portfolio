# FROBI feasibility
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is the model.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The story, in his words: the truck drives in on the
# right-side enter lane, gate open, daytime. Wide right
# turn, drives near the parked trailers, hard right back
# into the yard, makes the combo align with B7, backs up
# straight into B7. Exit on the far lane, near
# the avenue. That exit is future work, not this demo.
#
# The root, first: the planner picks the cheapest route
# on the ground it is allowed to drive on. Here grass is
# NO-DRIVE, not just pricey - a loaded combo does not
# drive on grass. So the planner must stay on pavement.
# PC, the parked combo on the bend, blocks the only road
# south. While PC is on the road, there is NO path - the
# truck waits. When PC moves into its parking space, the
# road opens and the planner finds the route. "No path"
# is a real answer, not an error (Days 4-7).
#
# Credit: A* from Sebastian Lague's A* series (Episodes
# 1-2); weights from Episode 6; turns as arcs from Hybrid
# A* (Days 15-16); tracking as a signal (Days 17-18).
# This is our own small grid version, built on the
# Days 4-7 planner and the Days 19-23 cost planner.
# The map is new; the planner and checker are the same
# ideas, reused.

import heapq
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 10)   # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the top road in, the
    east road south, the open apron, the dock apron.
    Produces: a set of (x, y) paved cells."""
    paved = set()
    for x in range(2, 18):
        paved.add((x, 10))
    for y in range(6, 11):
        paved.add((17, y))
    for x in range(5, 18):
        for y in range(3, 7):
            paved.add((x, y))
    for x in range(9, 20):
        paved.add((x, 2))
    return paved


def building_cells():
    """Takes in: nothing.
    Does: lists the warehouse, B, two rows deep on the
    south side - except the B7 bay opening itself.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(9, 20):
        for y in (0, 1):
            if (x, y) != B7:
                building.add((x, y))
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays near
    B7 - two to the west of B7, two to the east.
    B7 itself is open.
    Produces: a set of (x, y) trailer cells."""
    return {(11, 1), (12, 1), (16, 1), (17, 1)}


def pc_on_road():
    """Takes in: nothing.
    Does: lists PC, the white combo, ON the bend -
    on the road south, blocking it.
    Produces: a set of (x, y) PC cells."""
    return {(17, 9), (17, 8)}


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    off the road, out of the way.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def blocked_cells(pc_cells):
    """Takes in: where PC is.
    Does: builds the no-drive set - everything that is
    not pavement, plus the building, the trailers, PC.
    B7 is kept open: it is the bay, not a wall.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked |= pc_cells
    blocked.discard(B7)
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
print("Start T (gate) (2, 10), STOP (14, 6), B7 (14, 1).")
print("Grass is no-drive here - pavement only, by design.")
# --- CELL ---


# The planner - the same A* as Days 4-7 and 19-23.
# Eight moves: straight 10, diagonal 14. A step costs
# GetDistance only, because every step is on pavement
# here - there is no ground price to add. The guess (h)
# is GetDistance only. It never counts MORE than the
# real cost left, so A* still finds the cheapest route.
# Blocked cells are never entered. If the waiting list
# runs out, there is no path - and that is an answer.
def astar_paved(blocked, start, goal):
    """Takes in: the blocked cells, a start, a goal.
    Does: searches the waiting list lowest-total-guess
    first until it checks the goal.
    Produces: (path, total cost), or (None, None) if
    no path exists. Raises a plain error if start or
    goal is outside the yard."""
    width = YARD_WIDTH
    height = YARD_HEIGHT
    for name, cell in (("start", start), ("goal", goal)):
        if not (0 <= cell[0] < width and
                0 <= cell[1] < height):
            raise ValueError(
                f"{name} {cell} is outside the "
                f"{width} x {height} yard."
            )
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
            if not (0 <= nxt[0] < width):
                continue
            if not (0 <= nxt[1] < height):
                continue
            if nxt in blocked:
                continue
            step = get_distance(current, nxt)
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
    Does: adds up GetDistance for every step.
    Produces: the total cost."""
    total = 0
    for i in range(1, len(path)):
        total += get_distance(path[i - 1], path[i])
    return total


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("Blocked cells are never entered. No path is an answer.")
# --- CELL ---


def draw_yard(path, pc_cells, title):
    """Takes in: a path, where PC is, and a title.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    PC blue, start green, STOP yellow, B7 red, and
    the truck as an orange rectangle at the start,
    4 long x 2 wide, facing east, arrow pointing east.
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
            elif (x, y) in pc_cells:
                colour = "royalblue"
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
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold")
    )
    ax.add_patch(
        plt.Rectangle((B7[0], B7[1]), 1, 1, facecolor="red")
    )
    # The truck is a rectangle, 4 long x 2 wide, facing
    # east. Centre of the start cell (2.5, 10.5): x 0.5
    # to 4.5, y 9.5 to 11.5. The arrow points east, the
    # way the enter lane runs from the gate.
    ax.add_patch(
        plt.Rectangle((0.5, 9.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(5.5, 10.5), xytext=(4.5, 10.5),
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
# Scenario A - PC is ON the road, on the bend.
# The truck is at the gate. PC is still moving in, and
# the driver stops - he thinks PC is coming out.
# Predict first: PC blocks the only road south. Grass
# is no-drive. Is there any way through - or does the
# planner say "no path", and the truck waits?
blocked_a = blocked_cells(pc_on_road())
path_a, cost_a = astar_paved(blocked_a, START, STOP)
print("Scenario A - PC on the road. Route found:",
      path_a is not None)
print("  (expect no route - PC blocks the only road")
print("  south, and grass is no-drive. The truck waits.)")
if path_a is None:
    print("  Planner answer: no path. That is the wait.")
else:
    print("  Steps:", len(path_a) - 1, "Cost:", cost_a)
    print("  Route:", path_a)
draw_yard(path_a, pc_on_road(),
          "Scenario A - PC on the road: no path, wait\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# Scenario B - THE ONE CHANGE: PC has parked.
# Everything else is the same yard, the same start,
# the same goal. Only PC moved - from the road to
# its parking space on the bend.
# Predict first: the road south is open now. Does the
# planner find a route - how many steps, what cost,
# and does it stay on the pavement the whole way?
blocked_b = blocked_cells(pc_parked())
path_b, cost_b = astar_paved(blocked_b, START, STOP)
print("Scenario B - PC parked. Route found:",
      path_b is not None)
print("  Steps:", len(path_b) - 1 if path_b else "no route")
print("  Total cost:", cost_b)
print("  Route:", path_b)
draw_yard(path_b, pc_parked(),
          "Scenario B - PC parked: the road wins\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# The back-up - separate, straight, 90 degrees.
# From STOP (14, 6) straight south to B7 (14, 1).
# No angle, no drift: same x all the way down.
# The photo is not to scale, so this line is the
# MODEL of a straight back - not a measured line
# on the photo. B7 in the photo is approximate only.
def straight_backup(stop, b7):
    """Takes in: STOP and B7.
    Does: builds the straight line south from STOP
    to B7, one cell at a time, same x.
    Produces: the list of cells, STOP to B7."""
    x = stop[0]
    return [(x, y) for y in range(stop[1], b7[1] - 1, -1)]


backup = straight_backup(STOP, B7)
print("Back-up - straight south, STOP to B7:")
print("  Steps:", len(backup) - 1, "Cells:", backup)
print("  Same x all the way: no angle, no drift.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks:
# 1. the route exists, starts at the start, ends at STOP;
# 2. every step is one legal move - straight or diagonal,
#    one cell, inside the yard;
# 3. no step lands on a blocked cell - pavement only;
# 4. every step's price is GetDistance, and the total
#    adds up to the reported total.
# For the back-up it checks: same x all the way, one
# cell south per step, no blocked cell, ends at B7.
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
        total += get_distance(path[i - 1], path[i])
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


def check_backup(blocked, backup_cells, stop, b7):
    """Takes in: blocked cells, the back-up cells, STOP,
    and B7. Does: checks the line starts at STOP, ends
    at B7, stays on the same x, moves one cell south
    per step, and never lands on a blocked cell.
    Produces: (True, 'OK') or (False, reason)."""
    if not backup_cells:
        return False, "no back-up to check"
    if backup_cells[0] != stop:
        return False, f"starts at {backup_cells[0]}, not {stop}"
    if backup_cells[-1] != b7:
        return False, f"ends at {backup_cells[-1]}, not {b7}"
    for i in range(1, len(backup_cells)):
        px, py = backup_cells[i - 1]
        x, y = backup_cells[i]
        if x != px:
            return False, (
                f"step {i} moves sideways to x={x} - "
                "that is drift, not a straight back"
            )
        if y != py - 1:
            return False, f"step {i} is not one cell south"
        if (x, y) in blocked:
            return False, f"step {i} {(x, y)} is blocked"
    return True, (
        f"OK - straight back, {len(backup_cells) - 1} steps, "
        "no angle, no drift"
    )


# Run the checker. Scenario A has no route, so the check
# there is: the planner said "no path" - and it did.
print("Scenario A: planner said no path:",
      path_a is None)
print("  (expect True - that IS the checked answer:")
print("  PC on the road, no way south, truck waits.)")
ok_b, msg_b = check_route(blocked_b, path_b, START, STOP,
                          cost_b)
print(f"Scenario B: route check {'PASS' if ok_b else 'FAIL'}"
      f" - {msg_b}")
ok_up, msg_up = check_backup(blocked_b, backup, STOP, B7)
print(f"Back-up: straight check {'PASS' if ok_up else 'FAIL'}"
      f" - {msg_up}")

# The checker must also CATCH bad reports. Three fakes:
# 1. A doctored total for Scenario B.
ok_f, msg_f = check_route(blocked_b, path_b, START, STOP,
                          cost_b + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is the real one.)")
# 2. A route that jumps two cells.
fake_jump = [START, (4, 10), STOP]
ok_j, msg_j = check_route(blocked_b, fake_jump, START, STOP,
                          0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (2, 10) to (4, 10) is two cells.)")
# 3. An angled back-up - the tracking error from Nov 11.
#    STOP (14, 6) to B7 sideways, ending one cell east.
fake_back = [(14, 6), (14, 5), (14, 4),
             (15, 3), (15, 2), (15, 1)]
ok_a2, msg_a2 = check_backup(blocked_b, fake_back, STOP, B7)
print(f"Angled back-up: straight check "
      f"{'PASS' if ok_a2 else 'FAIL'} - {msg_a2}")
print("  (expect FAIL - the sideways step is drift,")
print("  and it ends at (15, 1), not B7 (14, 1).)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. Why does the planner say "no path" in Scenario A,
#    when the yard LOOKS open? (Clue: PC blocks the
#    only road south, and grass is no-drive here - not
#    just pricey. What is the only way south?)
# 2. What changed in Scenario B - one thing only - and
#    why does the route take the long way round the
#    bend instead of cutting across the grass?
#    (Clue: count the steps, then count the pavement.)
# 3. The back-up is straight south, 90 degrees, no
#    angle. Why would aiming the back-up AT B7 from
#    STOP have made the truck drift? (Clue: in the
#    photo, STOP and B7 are not on one straight line -
#    the photo is not to scale. What does the checker
#    catch when the line moves sideways?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. This draft closes when you can explain, in")
print("your own words: why PC moving is the whole change,")
print("why 'no path' was the right answer in Scenario A,")
print("and why the back-up must be straight, not aimed.")
