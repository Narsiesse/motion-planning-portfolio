# FROBI Layer 2 - Grass penalties
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft. Do not
# change the original. This layer changes ONE modelling
# choice: in the original, grass is NO-DRIVE. Here,
# grass is PRICEY, not blocked - the planner may drive
# on it, but it pays for every grass cell. That is the
# Days 19-23 idea, on the FROBI map.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The root, first: cost is a choice, not a fact. The
# planner finds the cheapest path BY THE COST YOU SET.
# Make grass free and it takes the shortcut. Make
# grass pricey enough and it takes the long road round.
# The yard did not change. Only the price did.
#
# Credit: weights from Lague Episode 6; the cost
# planner from Days 19-23; the map reused from the
# original FROBI draft. PC is parked in all three
# scenarios here, so PC is not the change - the grass
# price is. Wiser (Yard B, the paired
# site) is future work only - mentioned, not built.

import heapq
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 10)   # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face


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
    off the road, out of the way, in all scenarios.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def build_penalty(grass_price):
    """Takes in: the price of one grass cell.
    Does: builds a price list for the whole yard -
    pavement costs 0 extra, grass costs the grass
    price, building and trailers are hard blocked
    (no price at all - never entered). B7 is open.
    Produces: penalty[y][x], or None if hard blocked."""
    paved = paved_cells()
    hard = building_cells() | trailer_cells()
    penalty = []
    for y in range(YARD_HEIGHT):
        row = []
        for x in range(YARD_WIDTH):
            if (x, y) in hard:
                row.append(None)
            elif (x, y) in paved:
                row.append(0)
            else:
                row.append(grass_price)
        penalty.append(row)
    return penalty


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
print("Grass is PRICEY here, not no-drive - that is the")
print("one modelling change vs the original draft.")
# --- CELL ---


# The planner - A* with a ground price, Days 19-23.
# Eight moves: straight 10, diagonal 14. A step costs
# GetDistance PLUS the ground price of the cell you
# step onto. The guess (h) is GetDistance only - it
# never counts MORE than the real cost left, because
# ground prices are never negative. So A* still finds
# the cheapest route, not just a cheap one.
def astar_cost(penalty, pc_cells, start, goal):
    """Takes in: the price list, where PC is, a start,
    a goal. Does: searches the waiting list lowest-
    total-guess first until it checks the goal.
    Produces: (path, total cost), or (None, None)."""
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
            if nxt in pc_cells:
                continue
            if penalty[nxt[1]][nxt[0]] is None:
                if nxt != B7:
                    continue
            step = get_distance(current, nxt)
            ground = 0
            if nxt != B7:
                ground = penalty[nxt[1]][nxt[0]]
            new_g = g_score[current] + step + ground
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + get_distance(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None  # Waiting list ran out: no path


def price_path(path, penalty):
    """Takes in: a path and a price list.
    Does: adds up the price of every step - GetDistance
    plus the ground price of the cell stepped onto.
    Produces: the total cost. The start cell's own
    ground is never charged - you are already on it."""
    total = 0
    for i in range(1, len(path)):
        step = get_distance(path[i - 1], path[i])
        ground = 0
        if path[i] != B7:
            ground = penalty[path[i][1]][path[i][0]]
        total += step + ground
    return total


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("A step costs distance PLUS ground price. The guess")
print("counts distance only, so the cheapest route is found.")
# --- CELL ---


def draw_yard(path, penalty, title):
    """Takes in: a path, a price list, and a title.
    Does: draws the yard - pavement tan, grass green,
    building dark grey, trailers black, PC blue, start
    green, STOP yellow, B7 red, and the truck as an
    orange rectangle at the start, 4 long x 2 wide,
    facing east, arrow pointing east.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc_cells = pc_parked()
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
# Scenario 0 - grass is free (price 0).
# The planner only counts distance, so it takes the
# diagonal shortcut across the grass - the shortest
# route in steps.
# Predict first: how many steps, and what does it cost?
penalty_0 = build_penalty(0)
path_0, cost_0 = astar_cost(penalty_0, pc_parked(),
                            START, STOP)
print("Grass 0 - free. Route found:", path_0 is not None)
print("  Steps:", len(path_0) - 1 if path_0 else "no route")
print("  Total cost:", cost_0)
print("  Route:", path_0)
draw_yard(path_0, penalty_0,
          "Grass 0 - free: the shortcut\n"
          "tan = pavement (0), green = grass (0),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# Scenario 10 - THE ONE CHANGE, first step: grass
# now costs 10 a cell. Everything else is the same.
# Predict first: does the planner still take the
# shortcut? The shortcut steps on grass 3 times.
# The road costs 0 extra. Which route wins now?
penalty_10 = build_penalty(10)
path_10, cost_10 = astar_cost(penalty_10, pc_parked(),
                              START, STOP)
print("Grass 10. Route found:", path_10 is not None)
print("  Steps:", len(path_10) - 1 if path_10 else "no route")
print("  Total cost:", cost_10)
print("  Route:", path_10)
draw_yard(path_10, penalty_10,
          "Grass 10: still the shortcut - but dearer\n"
          "tan = pavement (0), green = grass (10),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# Scenario 30 - grass now costs 30 a cell.
# Predict first: the shortcut pays the grass price
# 3 times. The road pays it never. At what price
# does the road win - and by how much?
penalty_30 = build_penalty(30)
path_30, cost_30 = astar_cost(penalty_30, pc_parked(),
                              START, STOP)
print("Grass 30. Route found:", path_30 is not None)
print("  Steps:", len(path_30) - 1 if path_30 else "no route")
print("  Total cost:", cost_30)
print("  Route:", path_30)
draw_yard(path_30, penalty_30,
          "Grass 30: the road wins\n"
          "tan = pavement (0), green = grass (30),\n"
          "grey = building B, black = trailers, blue = PC")

# Compare - price the shortcut route under grass 30.
# The shortcut is shorter in steps. Is it still cheaper?
short_at_30 = price_path(path_0, penalty_30)
print("Compare - both routes priced with grass at 30:")
print(f"  Shortcut route: {len(path_0) - 1} steps, "
      f"cost {short_at_30}")
print(f"  Road route: {len(path_30) - 1} steps, "
      f"cost {cost_30}")
print(f"  The road is longer by "
      f"{len(path_30) - len(path_0)} steps, but cheaper by "
      f"{short_at_30 - cost_30} - so the planner takes it.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route and a reported total
# it checks: the route exists, starts at the start and
# ends at STOP; every step is one legal move, inside
# the yard, never on a hard-blocked cell; every step's
# price is GetDistance plus ground price, and the
# total adds up.
def check_cost_route(penalty, path, start, goal, reported):
    """Takes in: the price list, a route, a start, a goal,
    and a reported total cost.
    Does: checks the route exists and starts/ends right,
    every step is one legal move, every step's price is
    GetDistance plus the ground price, and the total adds
    up to the reported total.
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
        if (x, y) in pc_parked():
            return False, f"step {i} {path[i]} is PC"
        if penalty[y][x] is None and (x, y) != B7:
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
        ground = 0
        if (x, y) != B7:
            ground = penalty[y][x]
        total += step + ground
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


# Run the checker on all three scenarios.
for name, pen, path, cost in [
        ("Grass 0", penalty_0, path_0, cost_0),
        ("Grass 10", penalty_10, path_10, cost_10),
        ("Grass 30", penalty_30, path_30, cost_30)]:
    ok, msg = check_cost_route(pen, path, START, STOP, cost)
    print(f"{name}: cost check {'PASS' if ok else 'FAIL'}"
          f" - {msg}")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total - the grass-30 route reported
#    with the grass-0 total, as if grass were free.
ok_f, msg_f = check_cost_route(penalty_30, path_30,
                               START, STOP, cost_0)
print(f"Doctored total: cost check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the road route's real total is")
print("  the grass-30 total, not the grass-0 total.)")
# 2. A route that jumps two cells.
fake_jump = [START, (4, 10), STOP]
ok_j, msg_j = check_cost_route(penalty_30, fake_jump,
                               START, STOP, 0)
print(f"Jumping route: cost check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (2, 10) to (4, 10) is two cells.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. At grass 10 the planner still takes the shortcut.
#    Why - count it, don't guess: how many grass cells
#    does the shortcut step on, and what does the road
#    charge instead? (Clue: 3 grass cells at 10 each.)
# 2. At grass 30 the planner switches to the road. What
#    changed - the yard, or the price? (Clue: the yard
#    is the same in all three scenarios. Only one number
#    moved.)
# 3. In the original draft, grass is no-drive. Here it
#    is pricey. Which model is truer to the real yard -
#    and what would make you change your mind? (Clue:
#    a loaded combo on wet grass is not the same as a
#    car on a lawn. Whose call is it - the planner's,
#    or the driver's?)
# Then change one thing yourself and predict before you
# run it: set the grass price to 20. Does the planner
# still take the shortcut, or switch to the road - and
# what is the total? Answers are WITHHELD. Study first,
# like a Lague episode. Predict before you run.
# Explain after.
print("Done. Layer 2 closes when you can explain, in")
print("your own words: why the road only wins when the")
print("grass price is high enough - and where that point is.")
