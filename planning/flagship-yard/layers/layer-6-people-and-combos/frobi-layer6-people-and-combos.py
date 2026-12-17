# FROBI Layer 6 - People and combos
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft and
# from Layers 1-5. Do not change them. This layer
# adds ONE thing only: other MOVING things in the yard.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The story, in his words: people walk the yard
# checking the reefers are running, on the painted
# walkways. Another FROBI combo drives in or out or
# backs up. His photos tonight will show the painted
# walkways - where they are in this layer is
# APPROXIMATE, pending those photos.
#
# UNVERIFIED - pending his photos tonight: the exact
# walkway lines, and where people actually walk. Here
# the walkway is one line, y = 2, along the dock face
# from x = 9 to x = 19. If his photos put it
# somewhere else, the map moves - not the planner.
#
# The root, first: a yard is never empty. The plan
# that worked with the yard to itself can fail the
# moment a person steps onto the walkway or another
# combo comes down the east road. So the planner
# runs again at every time step - a replan - and the
# honest answer while the road is blocked is still
# "no path". People are slow, one cell per step, and
# they stay on the walkway. The second combo moves
# like PC did in Layer 1: down the road, then parked.
#
# One simplification, stated: PC is left out of this
# layer, so the second combo can use the bend parking
# space at Time 2. PC is already parked off the bend,
# out of this map - that is a choice, not a fact.
#
# Credit: planner and checker reused from the
# original FROBI draft and Layer 1 (moving PC).
# Only the people and the second combo are new.

import heapq
import matplotlib
matplotlib.use("Agg")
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


def walkway_cells():
    """Takes in: nothing.
    Does: lists the painted walkway - one line, y = 2,
    along the dock face. APPROXIMATE, pending photos.
    Produces: a set of (x, y) walkway cells."""
    return {(x, 2) for x in range(9, 20)}


def person_at(time):
    """Takes in: a time step, 0, 1, or 2.
    Does: lists where the person checking reefers is
    - walking west along the walkway, one cell a step.
    Produces: a set with one (x, y) cell."""
    return {(14 - 2 * time, 2)}


def combo_at(time):
    """Takes in: a time step, 0, 1, or 2.
    Does: lists where the second combo is - down the
    east road at Time 0 and 1, parked on the bend at
    Time 2, like PC in Layer 1.
    Produces: a set of (x, y) combo cells."""
    if time == 0:
        return {(17, 10), (17, 9)}
    if time == 1:
        return {(17, 8), (17, 7)}
    return {(15, 9), (16, 9)}


def blocked_cells(time):
    """Takes in: a time step.
    Does: builds the no-drive set - everything that is
    not pavement, plus the building, the trailers, the
    person, and the second combo at that time. B7 is
    kept open: it is the bay, not a wall. The walkway
    itself is pavement - only the PERSON is blocked.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked |= person_at(time)
    blocked |= combo_at(time)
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
print("Walkway y = 2, APPROXIMATE, pending photos.")
print("Person walks west 1 cell a step; combo moves")
print("down the east road, then parks on the bend.")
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


def straight_backup(stop, b7):
    """Takes in: STOP and B7.
    Does: builds the straight line south from STOP
    to B7, one cell at a time, same x.
    Produces: the list of cells, STOP to B7."""
    x = stop[0]
    return [(x, y) for y in range(stop[1], b7[1] - 1, -1)]


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("Replan rule: run the planner again every time the")
print("world changes. People and combos count as world.")
# --- CELL ---


def draw_yard(path, time, title):
    """Takes in: a path, a time step, and a title.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    second combo dark blue, person magenta on the
    walkway (white dashes), start green, STOP yellow,
    B7 red, and the truck as an orange rectangle at
    the start, 4 long x 2 wide, facing east, arrow
    pointing east.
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
            elif (x, y) in combo_at(time):
                colour = "darkblue"
            elif (x, y) in person_at(time):
                colour = "magenta"
            elif (x, y) in walkway:
                colour = "white"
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
# Time 0 - the second combo is coming down the east
# road, at (17, 10) and (17, 9). The person is at
# (14, 2), on the walkway, right in the back-up line.
# Predict first: the east road is the only road south.
# Does the planner find a way round the combo - or is
# the answer "no path", and the truck waits at the gate?
blocked_0 = blocked_cells(0)
path_0, cost_0 = astar_paved(blocked_0, START, STOP)
print("Time 0 - combo on the east road. Route found:",
      path_0 is not None)
if path_0 is None:
    print("  Planner answer: no path. The truck waits.")
else:
    print("  Steps:", len(path_0) - 1, "Cost:", cost_0)
draw_yard(path_0, 0,
          "Time 0 - combo on the east road: no path\n"
          "tan = pavement, white = walkway, magenta =\n"
          "person, dark blue = second combo, grey = B")
# --- CELL ---


# Time 1 - the combo is further down the east road,
# at (17, 8) and (17, 7). The person has walked west
# to (12, 2), clear of the back-up line.
# Predict first: the east road is still blocked at
# two cells. Does the planner find a way round it -
# or is the answer still "no path"?
blocked_1 = blocked_cells(1)
path_1, cost_1 = astar_paved(blocked_1, START, STOP)
print("Time 1 - combo further down. Route found:",
      path_1 is not None)
if path_1 is None:
    print("  Planner answer: no path. Still waiting.")
else:
    print("  Steps:", len(path_1) - 1, "Cost:", cost_1)
draw_yard(path_1, 1,
          "Time 1 - combo further down: still no path\n"
          "tan = pavement, white = walkway, magenta =\n"
          "person, dark blue = second combo, grey = B")
# --- CELL ---


# Time 2 - THE REPLAN: the second combo has parked on
# the bend, at (15, 9) and (16, 9). The person has
# walked west to (10, 2), clear of B7 and the back-up.
# Predict first: the east road is open now. Does the
# planner find a route - how many steps, what cost,
# and does it stay on the pavement the whole way?
blocked_2 = blocked_cells(2)
path_2, cost_2 = astar_paved(blocked_2, START, STOP)
print("Time 2 - combo parked, person clear. Route found:",
      path_2 is not None)
print("  Steps:", len(path_2) - 1 if path_2 else "no route")
print("  Total cost:", cost_2)
print("  Route:", path_2)
draw_yard(path_2, 2,
          "Time 2 - combo parked: the road wins, replan\n"
          "tan = pavement, white = walkway, magenta =\n"
          "person, dark blue = second combo, grey = B")
# --- CELL ---


# The back-up, at Time 0 and at Time 2.
# Straight south, STOP (14, 6) to B7 (14, 1), 5 steps.
# At Time 0 the person is at (14, 2) - right in the
# line. At Time 2 the person is at (10, 2) - clear.
# Predict first: is the back-up safe at Time 0, or
# does the checker say wait - and is it safe at Time 2?
backup = straight_backup(STOP, B7)
print("Back-up - straight south, STOP to B7:")
print("  Steps:", len(backup) - 1, "Cells:", backup)
print("  At Time 0 the person is at (14, 2) - in it.")
print("  At Time 2 the person is at (10, 2) - clear.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts/ends right, every step is one legal
# move on pavement, and the total adds up. For a "no
# path" answer it re-runs the planner. For the back-up
# it checks: same x, one cell south per step, ends at
# B7, and no step lands on a blocked cell - including
# a person on the walkway.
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


# Run the checker on all three time steps.
ok_0, msg_0 = check_no_path(blocked_0, START, STOP)
print(f"Time 0: no-path check {'PASS' if ok_0 else 'FAIL'}"
      f" - {msg_0}")
ok_1, msg_1 = check_no_path(blocked_1, START, STOP)
print(f"Time 1: no-path check {'PASS' if ok_1 else 'FAIL'}"
      f" - {msg_1}")
ok_2, msg_2 = check_route(blocked_2, path_2, START, STOP,
                          cost_2)
print(f"Time 2: route check {'PASS' if ok_2 else 'FAIL'}"
      f" - {msg_2}")

# The back-up checker, at Time 0 and at Time 2.
ok_b0, msg_b0 = check_backup(blocked_0, backup, STOP, B7)
print(f"Back-up Time 0: straight check "
      f"{'PASS' if ok_b0 else 'FAIL'} - {msg_b0}")
print("  (expect FAIL - the person is at (14, 2), in it.")
ok_b2, msg_b2 = check_backup(blocked_2, backup, STOP, B7)
print(f"Back-up Time 2: straight check "
      f"{'PASS' if ok_b2 else 'FAIL'} - {msg_b2}")

# The checker must also CATCH a bad report. Claim
# Time 0 had a route - the old Time 2 route, checked
# against Time 0's blocked cells.
ok_f, msg_f = check_route(blocked_0, path_2, START, STOP,
                          cost_2)
print(f"Time 0 with Time 2 route: "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - that route uses the east road,")
print("  and the second combo is still on it at Time 0.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. At Time 0 the route is blocked by the second combo
#    AND the back-up is blocked by the person. Which
#    one is the truck waiting for - and why does it
#    have to wait for both? (Clue: the truck cannot
#    drive in until the road is clear, and it cannot
#    back in until the walkway is clear.)
# 2. The person walks one cell a step, on the walkway
#    only. Why does the checker treat a person the same
#    as a wall - and when would that be wrong? (Clue: a
#    person moves. What would the planner need to
#    predict where the person will be next?)
# 3. The second combo parks at Time 2. What changed -
#    one thing only - and why does the route take the
#    long way round the bend instead of cutting across
#    the grass? (Clue: count the pavement, then count
#    the grass. Grass is no-drive here.)
# Then change one thing yourself and predict before you
# run it: the person walks east instead of west, from
# (14, 2) to (16, 2) to (18, 2). Is the back-up safe
# at Time 2 now - and is the route still clear?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 6 closes when you can explain, in")
print("your own words: why a yard is never empty - and")
print("why people and combos are part of the plan, not")
print("an afterthought.")
