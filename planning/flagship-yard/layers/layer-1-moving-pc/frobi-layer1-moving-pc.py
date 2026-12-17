# FROBI Layer 1 - Moving PC
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft. Do not
# change the original. This layer adds ONE thing only:
# PC moves, in time. The original said PC on the road
# = no path, PC parked = route. Here we watch it happen.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The story, in his words: the incoming driver stops
# because he thinks PC is on its way out, but PC is
# only going to park. PC stops, our truck resumes to
# the big open apron, straightens in front of B7, then
# backs in. The wait is part of the route, not a bug.
#
# The root, first: a planner does not plan once. It
# plans, the world changes, it plans again. That is a
# replan. Here the world changes one cell at a time,
# as PC moves into its space. Until the road south is
# clear, the honest answer stays "no path" - and the
# truck waits.
#
# Credit: A* from Sebastian Lague's A* series; the map
# and planner are reused from the original FROBI
# draft. Only the time steps are new.
# Wiser (Yard B, the paired site) is
# future work only - mentioned, not built, in this
# layer.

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


def pc_t0():
    """Takes in: nothing.
    Does: lists PC at time 0, ON the bend - on the
    road south, blocking it.
    Produces: a set of (x, y) PC cells."""
    return {(17, 9), (17, 8)}


def pc_t1():
    """Takes in: nothing.
    Does: lists PC at time 1, half parked - one cell
    in, one cell still on the road south.
    Produces: a set of (x, y) PC cells."""
    return {(16, 9), (17, 9)}


def pc_t2():
    """Takes in: nothing.
    Does: lists PC at time 2, parked in its space on
    the bend - off the road, out of the way.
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


# The planner - the same A* as the original draft.
# Eight moves: straight 10, diagonal 14. A step costs
# GetDistance only, because every step is on pavement
# here. The guess (h) is GetDistance only. It never
# counts MORE than the real cost left, so A* still
# finds the cheapest route. Blocked cells are never
# entered. If the waiting list runs out, there is no
# path - and that is an answer, not an error.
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
print("Replan rule: run the planner again every time the")
print("world changes. A new answer is a new plan.")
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
# Time 0 - PC is ON the road, on the bend.
# The truck is at the gate. The driver stops - he
# thinks PC is coming out.
# Predict first: PC blocks the only road south. Grass
# is no-drive. Is there any way through - or does the
# planner say "no path", and the truck waits?
blocked_0 = blocked_cells(pc_t0())
path_0, cost_0 = astar_paved(blocked_0, START, STOP)
print("Time 0 - PC on the road. Route found:",
      path_0 is not None)
if path_0 is None:
    print("  Planner answer: no path. That is the wait.")
else:
    print("  Steps:", len(path_0) - 1, "Cost:", cost_0)
draw_yard(path_0, pc_t0(),
          "Time 0 - PC on the road: no path, wait\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# Time 1 - PC is half parked. One cell in, one cell
# still on the road south at (17, 9).
# Predict first: the road south is still blocked at
# one cell. Does the planner find a way round it -
# or is the answer still "no path"?
blocked_1 = blocked_cells(pc_t1())
path_1, cost_1 = astar_paved(blocked_1, START, STOP)
print("Time 1 - PC half parked. Route found:",
      path_1 is not None)
if path_1 is None:
    print("  Planner answer: no path. Still waiting.")
    print("  One cell of PC is still on the road south.")
else:
    print("  Steps:", len(path_1) - 1, "Cost:", cost_1)
draw_yard(path_1, pc_t1(),
          "Time 1 - PC half parked: still no path\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# Time 2 - THE REPLAN: PC has parked.
# Everything else is the same yard, the same start,
# the same goal. Only PC moved - from the road to
# its parking space on the bend.
# Predict first: the road south is open now. Does the
# planner find a route - how many steps, what cost,
# and does it stay on the pavement the whole way?
blocked_2 = blocked_cells(pc_t2())
path_2, cost_2 = astar_paved(blocked_2, START, STOP)
print("Time 2 - PC parked. Route found:",
      path_2 is not None)
print("  Steps:", len(path_2) - 1 if path_2 else "no route")
print("  Total cost:", cost_2)
print("  Route:", path_2)
draw_yard(path_2, pc_t2(),
          "Time 2 - PC parked: the road wins, replan\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers, blue = PC")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts at the start, ends at STOP; every
# step is one legal move on pavement; the total adds
# up. For a "no path" answer it checks: the waiting
# list really did run out - by re-running the planner
# with the same blocked cells and getting no path.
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


def check_no_path(blocked, start, goal):
    """Takes in: blocked cells, a start, a goal.
    Does: re-runs the planner with the same blocked
    cells and checks it also finds no path.
    Produces: (True, 'OK') or (False, reason)."""
    path, _ = astar_paved(blocked, start, goal)
    if path is None:
        return True, "OK - re-run also finds no path"
    return False, f"re-run found a route: {path}"


# Run the checker on all three time steps.
ok_0, msg_0 = check_no_path(blocked_0, START, STOP)
print(f"Time 0: no-path check {'PASS' if ok_0 else 'FAIL'}"
      f" - {msg_0}")
print("  (expect PASS - PC on the road, no way south.)")
ok_1, msg_1 = check_no_path(blocked_1, START, STOP)
print(f"Time 1: no-path check {'PASS' if ok_1 else 'FAIL'}"
      f" - {msg_1}")
print("  (expect PASS - one PC cell is still on the road.)")
ok_2, msg_2 = check_route(blocked_2, path_2, START, STOP,
                          cost_2)
print(f"Time 2: route check {'PASS' if ok_2 else 'FAIL'}"
      f" - {msg_2}")

# The checker must also CATCH a bad report. Two fakes:
# 1. Claim Time 1 had a route - the old Time 2 route,
#    checked against Time 1's blocked cells.
ok_f, msg_f = check_route(blocked_1, path_2, START, STOP,
                          cost_2)
print(f"Time 1 with Time 2 route: "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - that route uses the road south,")
print("  and PC is still on it at Time 1.)")
# 2. A doctored total for Time 2.
ok_d, msg_d = check_route(blocked_2, path_2, START, STOP,
                          cost_2 + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect FAIL - the measured total is the real one.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. At Time 1, PC has moved - but the answer is still
#    "no path". Why? (Clue: count the PC cells still on
#    the road south. How many does it take to block it?)
# 2. What is a replan, in plain words - and when does
#    this layer replan? (Clue: the planner runs again
#    at every time step. What changed between Time 1
#    and Time 2 - one thing only?)
# 3. The driver waits at Time 0 and Time 1. In the real
#    yard, what would tell him it is safe to go - and
#    what would the planner need to know to say so?
#    (Clue: PC has to be fully off the road. What cell
#    is the last one to clear?)
# Then change one thing yourself and predict before you
# run it: move PC's parking space one cell west, to
# (14, 9) and (15, 9). Is the road south still open?
# Does the route change - steps, cost, or nothing?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 1 closes when you can explain, in")
print("your own words: why the wait lasted two steps,")
print("not one - and what a replan really is.")
