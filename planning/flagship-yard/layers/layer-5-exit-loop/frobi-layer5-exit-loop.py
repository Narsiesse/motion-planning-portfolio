# FROBI Layer 5 - Exit loop
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft and
# from Layers 1-4. Do not change them. This layer
# adds ONE thing only: the way OUT.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The story, in his words: the combo pulls out of B7,
# maneuvers right, and loops back out the way it came
# in - except on the far right side. There is a median
# there, with a FOB and intercom systems on a post.
#
# UNVERIFIED - pending his photos tonight: the exact
# spot of the median post and the FOB/intercom post.
# Here the post is one cell, (18, 10), on the far
# right of the top road. If his photos put it
# somewhere else, the map moves - not the planner.
#
# The root, first: leaving is a plan too, not just
# driving out. The truck must pull straight out of
# the bay, turn right into the yard, and take the far
# right lane - the east road - back to the gate. The
# median post blocks the far right cell of the top
# road, so the truck cannot cut the corner there.
#
# Credit: planner and checker reused from the
# original FROBI draft. Only the exit is new.
# Wiser (Yard B) is future work only here -
# mentioned, not built, in this layer.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
GATE = (2, 10)    # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face
MEDIAN = {(18, 10)}  # median post, FOB + intercom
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


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    off the road, out of the way.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def blocked_cells(gate_open=True):
    """Takes in: whether the exit gate is open.
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the trailers,
    PC parked, and the median post. If the gate is
    shut, the gate cell itself is blocked too - the
    truck cannot leave without the FOB.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked |= pc_parked()
    blocked |= MEDIAN
    blocked.discard(B7)
    if not gate_open:
        blocked.add(GATE)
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
print("B7 (14, 1), STOP (14, 6), GATE (2, 10).")
print("Median post at (18, 10) - spot UNVERIFIED,")
print("pending his photos tonight.")
# --- CELL ---


# The planner - the same A* as the original draft.
# Eight moves: straight 10, diagonal 14. The guess (h)
# is GetDistance only. Blocked cells are never entered.
# If the waiting list runs out, there is no path.
def astar_paved(blocked, start, goal):
    """Takes in: the blocked cells, a start, a goal.
    Does: searches the waiting list lowest-total-guess
    first until it checks the goal.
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
print("Median post is blocked. A shut gate is blocked too.")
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


def draw_yard(path, title):
    """Takes in: a path and a title.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    PC blue, median post purple, GATE green, STOP
    yellow, B7 red, and the truck as an orange
    rectangle at B7, 4 long x 2 wide, facing north,
    arrow pointing north - the way out of the bay.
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
            elif (x, y) in pc_parked():
                colour = "royalblue"
            elif (x, y) in MEDIAN:
                colour = "purple"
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
        plt.Rectangle((GATE[0], GATE[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold")
    )
    ax.add_patch(
        plt.Rectangle((B7[0], B7[1]), 1, 1, facecolor="red")
    )
    # The truck is a rectangle, 4 long x 2 wide, at B7,
    # facing north - out of the bay. Centre of the bay
    # cell (14.5, 1.5): x 13.5 to 15.5, y 0.5 to 4.5.
    # The arrow points north, the way out of the bay.
    ax.add_patch(
        plt.Rectangle((13.5, 0.5), 2, 4, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(14.5, 5.5), xytext=(14.5, 4.5),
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
# Step 1 - pull out of B7, straight north to STOP.
# B7 (14, 1) to STOP (14, 6): 5 steps, same x. This is
# the back-up run backwards - the same straight line,
# now driven forwards out of the bay.
# Predict first: is the line clear - is any cell of
# it blocked by a trailer, the building, or PC?
pull_out = straight_line(B7, STOP)
print("Pull-out - straight north, B7 to STOP:")
print("  Steps:", len(pull_out) - 1, "Cells:", pull_out)
print("  Same x all the way: no angle, no drift.")
draw_yard(pull_out,
          "Pull-out - straight north, B7 to STOP\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, purple = median post")
# --- CELL ---


# Step 2, Scenario A - exit, gate open (FOB presented).
# From STOP (14, 6) to GATE (2, 10): right into the
# yard, east to the far right lane, north up the east
# road, west along the top road to the gate.
# Predict first: the median post sits at (18, 10).
# Does the route use the far right lane anyway - and
# does it stay off the median post?
blocked_a = blocked_cells(gate_open=True)
path_a, cost_a = astar_paved(blocked_a, STOP, GATE)
print("Scenario A - exit, gate open. Route found:",
      path_a is not None)
print("  Steps:", len(path_a) - 1 if path_a else "no route")
print("  Total cost:", cost_a)
print("  Route:", path_a)
draw_yard(path_a,
          "Scenario A - exit, gate open: far right lane\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, purple = median post")
# --- CELL ---


# Step 2, Scenario B - THE ONE CHANGE: gate shut.
# Everything else is the same. Only the gate changed -
# no FOB, no exit. The gate cell itself is blocked.
# Predict first: is there any other way out of the
# yard - or does the planner say "no path", and the
# truck waits at STOP?
blocked_b = blocked_cells(gate_open=False)
path_b, cost_b = astar_paved(blocked_b, STOP, GATE)
print("Scenario B - exit, gate shut. Route found:",
      path_b is not None)
if path_b is None:
    print("  Planner answer: no path. That is the wait.")
    print("  One gate, one way out - and it is shut.")
else:
    print("  Steps:", len(path_b) - 1, "Cost:", cost_b)
draw_yard(path_b,
          "Scenario B - exit, gate shut: no path, wait\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, purple = median post")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts/ends right, every step is one legal
# move on pavement, and the total adds up. For the
# pull-out it checks: same x, one cell north per step,
# ends at STOP. For "no path" it re-runs the planner.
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


def check_straight(blocked, cells, start, goal):
    """Takes in: blocked cells, the pull-out cells, B7,
    and STOP. Does: checks the line starts at B7, ends
    at STOP, stays on the same x, moves one cell north
    per step, and never lands on a blocked cell.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no pull-out to check"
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
                "that is drift, not a straight pull-out"
            )
        if y != py + 1:
            return False, f"step {i} is not one cell north"
        if (x, y) in blocked:
            return False, f"step {i} {(x, y)} is blocked"
    return True, (
        f"OK - straight pull-out, {len(cells) - 1} steps, "
        "no angle, no drift"
    )


def check_no_path(blocked, start, goal):
    """Takes in: blocked cells, a start, a goal.
    Does: re-runs the planner with the same blocked
    cells and checks it also finds no path.
    Produces: (True, 'OK') or (False, reason)."""
    path, _ = astar_paved(blocked, start, goal)
    if path is None:
        return True, "OK - re-run also finds no path"
    return False, f"re-run found a route: {path}"


# Run the checker on the pull-out and both scenarios.
ok_p, msg_p = check_straight(blocked_a, pull_out, B7, STOP)
print(f"Pull-out: straight check {'PASS' if ok_p else 'FAIL'}"
      f" - {msg_p}")
ok_a, msg_a = check_route(blocked_a, path_a, STOP, GATE,
                          cost_a)
print(f"Scenario A: route check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
ok_b, msg_b = check_no_path(blocked_b, STOP, GATE)
print(f"Scenario B: no-path check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
print("  (expect PASS - one gate, one way out, shut.)")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total for Scenario A.
ok_f, msg_f = check_route(blocked_a, path_a, STOP, GATE,
                          cost_a + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is the real one.)")
# 2. A route that jumps two cells.
fake_jump = [STOP, (16, 6), GATE]
ok_j, msg_j = check_route(blocked_a, fake_jump, STOP, GATE,
                          0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (14, 6) to (16, 6) is two cells.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The pull-out is the back-up run backwards. Why is
#    it still straight - and what would the checker
#    catch if the truck pulled out at an angle?
#    (Clue: same x, one cell north per step. What is
#    the sideways step called?)
# 2. Why does the exit route take the far right lane -
#    the east road - instead of cutting straight west
#    across the apron to the gate? (Clue: count the
#    pavement. What is west of STOP - road, or grass?)
# 3. Scenario B says "no path" with the gate shut. In
#    the real yard, what opens the gate - and what
#    would the planner need to know to say "go"?
#    (Clue: the FOB and the intercom on the post. Who
#    holds the FOB?)
# Then change one thing yourself and predict before you
# run it: move the median post one cell west, to
# (17, 10). Does the exit route change - steps, cost,
# or nothing? Why?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 5 closes when you can explain, in")
print("your own words: why the exit loops back out the")
print("way it came in - on the far right side - and why")
print("a shut gate means no path, not a longer route.")
