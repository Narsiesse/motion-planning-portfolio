# Layer 10 - Yard A - about to enter B7
# A food distribution yard known to
# the driver. One quadrant, rough grid, 20 x 12.
# NOT to scale. B7 is approximate, not to scale -
# do not over-claim precision. The photos are the
# truth; the grid is the model.
#
# SEPARATE from the original Yard A draft and
# from Layers 1-9. Do not change them. This layer
# adds ONE thing only: the wait before the back-up
# - a person walks by, or a truck drives by, and
# the main truck waits before entering the B7 space.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _87: Bay 7 door, closed, number 7, dock
#   seal around it, GREEN light, dock lock below
#   it. Sign: "IF OVERRIDING DOCK LOCK DRIVER
#   MUST CHOCK WHEELS".
# - Photo _88: the area in front of Bay 7, where
#   the combo goes before backing up - open wet
#   yard, yellow guide lines.
# - Photo _89: faded paint of a walkway - a yellow
#   line on the concrete, faded, wet.
# - Photo _85: the path near the parked trailers,
#   before the hard right turn to set up for B7.
#
# HIS WORDS, Nov 12, 04:17 - the rule:
# - As our main truck is about to enter the B7
#   space, a person walks by, or a truck drives
#   by it.
# - Our main truck waits for the other truck to
#   drive by.
# - Same wait rule as the other scenarios: do not
#   drive into a blocked space - wait, then go.
#
# IMAGINED, not photographed - marked plainly:
# - The person and the passing truck. After hours
#   the yard was quiet, only the fuel driver and
#   his truck on site, so no person was seen
#   walking and no second truck was seen driving
#   by. Both are there because his words put them
#   there. Their exact start cells are assumed,
#   not photographed: the person starts at
#   (10, 2) on the faded walkway, the truck at
#   (11, 3) on the lane in front of the bays.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel. Run
# the code and check the numbers before you send
# it. If I catch an error, fix it once and stop.
#
# The root, first: about to enter is not entering.
# The space in front of a bay is shared - a person
# on foot, or a truck driving by, owns it until
# they clear it. The main truck does not push in.
# It waits at STOP, then backs in when the space
# is clear. Same rule as the one-in-one-out hold:
# wait, then go. The only difference is what you
# wait for - a person, or a truck.
#
# Credit: planner and checker reused from the
# original Yard A draft and Layers 7 and 8. Only
# the wait before the back-up is new.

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
    Does: lists the warehouse, B, two rows deep on
    the south side - except the B7 bay opening.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(9, 20):
        for y in (0, 1):
            if (x, y) != B7:
                building.add((x, y))
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays
    near B7 - two to the west, two to the east.
    B7 itself is open.
    Produces: a set of (x, y) trailer cells."""
    return {(11, 1), (12, 1), (16, 1), (17, 1)}


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    off the road, out of the way.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def guide_cells():
    """Takes in: nothing.
    Does: lists the yellow guide lines on the dock
    apron - two lines, x = 13 and x = 15, y = 2
    to 6. The back-up lane runs between them, x = 14.
    Photographed in _87 and _88.
    Produces: a set of (x, y) guide-line cells."""
    cells = set()
    for y in range(2, 7):
        cells.add((13, y))
        cells.add((15, y))
    return cells


def walkway_cells():
    """Takes in: nothing.
    Does: lists the painted walkway along the dock
    face - y = 2, x = 9 to 19. Photographed in _89:
    the paint is FADED, not fresh. The walkway
    crosses the back-up line at (14, 2).
    Produces: a set of (x, y) walkway cells."""
    return {(x, 2) for x in range(9, 20)}


def blocked_cells(gate_open=True, person=None):
    """Takes in: whether the gate is open, and
    optionally where a person is.
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the trailers,
    PC parked, and the median post. If a person is
    given, that cell is blocked too - a person counts
    as a wall. Guide lines and the walkway are paint,
    not walls - they never block.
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
    if person is not None:
        blocked |= person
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
print("Guide lines x = 13 and x = 15; walkway y = 2,")
print("faded paint, photographed in _89.")
# --- CELL ---


# The planner - the same A* as the original draft.
# Eight moves: straight 10, diagonal 14. The guess
# (h) is GetDistance only. Blocked cells are never
# entered. If the waiting list runs out, no path.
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


def straight_line(a, b):
    """Takes in: two cells on one straight line.
    Does: builds the cells between them, one cell at
    a time, same x if the line runs north-south.
    Produces: the list of cells, a to b."""
    if a[0] == b[0]:
        step = 1 if b[1] > a[1] else -1
        return [(a[0], y) for y in
                range(a[1], b[1] + step, step)]
    step = 1 if b[0] > a[0] else -1
    return [(x, a[1]) for x in
            range(a[0], b[0] + step, step)]


print("Planner ready. Eight moves, straight 10,")
print("diagonal 14. The back-up is a separate")
print("straight line, as in Layer 7.")
# --- CELL ---


def draw_yard(path, person_path, truck_path, title):
    """Takes in: the back-up path, the person's path,
    the passing truck's path, and a title.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    PC blue, median post purple, walkway white,
    guide lines gold, GATE green, STOP gold, B7 red.
    The truck is an orange rectangle at STOP, 4 long
    x 2 wide, facing south, arrow pointing south -
    the back-up. The person's path is magenta, the
    passing truck's path is cyan.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    guides = guide_cells()
    walkway = walkway_cells()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) in trailers:
                colour = "black"
            elif (x, y) in building:
                colour = "dimgrey"
            elif (x, y) in guides:
                colour = "gold"
            elif (x, y) in walkway:
                colour = "white"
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
        ax.plot(px, py, "b-o",
                label="main truck, backing in")
    if person_path:
        px = [cell[0] + 0.5 for cell in person_path]
        py = [cell[1] + 0.5 for cell in person_path]
        ax.plot(px, py, "m-o",
                label="person, walking east")
    if truck_path:
        px = [cell[0] + 0.5 for cell in truck_path]
        py = [cell[1] + 0.5 for cell in truck_path]
        ax.plot(px, py, "c-o",
                label="passing truck, driving east")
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
    # The truck is a rectangle, 4 long x 2 wide, at
    # STOP, facing south - the back-up. Centre
    # (14.5, 6.5): x 13.5 to 15.5, y 4.5 to 8.5.
    # Arrow points south, into B7.
    ax.add_patch(
        plt.Rectangle((13.5, 4.5), 2, 4, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(14.5, 3.5), xytext=(14.5, 4.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(YARD_WIDTH + 1))
    ax.set_yticks(range(YARD_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    if path or person_path or truck_path:
        ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


# --- CELL ---
# The entry - GATE to STOP, PC parked, gate open.
# The same route as the original draft, Scenario B.
# The main truck is already at STOP when this layer
# starts. Predict first: does the entry change at
# all when the wait is added - or does the wait
# start only at STOP, after the entry is done?
blocked = blocked_cells(gate_open=True)
path_in, cost_in = astar_paved(blocked, GATE, STOP)
print("Entry - GATE to STOP, PC parked. Route found:",
      path_in is not None)
print("  Steps:", len(path_in) - 1 if path_in else "no route")
print("  Total cost:", cost_in)
print("  Route:", path_in)
# --- CELL ---


# Time steps - the wait before the back-up. A step
# is one cell for one truck, or one cell for one
# person. The back-up is straight south: STOP
# (14, 6), (14, 5), (14, 4), (14, 3), (14, 2),
# B7 (14, 1) - 5 steps. It crosses the lane in
# front of the bays at (14, 3) and the walkway at
# (14, 2). The person walks the walkway east, one
# cell a step, from (10, 2) to (19, 2). The passing
# truck drives the lane in front of the bays east,
# one cell a step, from (11, 3) to (17, 3).
# A truck that waits repeats its cell.
def backup_cells(wait_steps=0):
    """Takes in: how many steps to wait at STOP.
    Does: builds the back-up timeline - wait at STOP
    for the wait steps, then straight south to B7.
    Produces: the list of cells, one per time."""
    timeline = [STOP] * (wait_steps + 1)
    timeline += straight_line(STOP, B7)[1:]
    return timeline


def person_cells():
    """Takes in: nothing.
    Does: builds the person's timeline - east along
    the faded walkway, (10, 2) to (19, 2), one cell
    a step, then stays at the end.
    Produces: the list of cells, one per time."""
    cells = [(x, 2) for x in range(10, 20)]
    return cells


def passing_cells():
    """Takes in: nothing.
    Does: builds the passing truck's timeline - east
    along the lane in front of the bays, (11, 3) to
    (17, 3), one cell a step, then stays at the end.
    Produces: the list of cells, one per time."""
    cells = [(x, 3) for x in range(11, 18)]
    return cells


print("Back-up, no wait:", backup_cells(0))
print("Back-up, wait 2:", backup_cells(2))
print("Person walks: (10, 2) to (19, 2), 10 cells.")
print("Passing truck drives: (11, 3) to (17, 3).")
print("The back-up crosses (14, 3) and (14, 2).")
print("Person is at (14, 2) at time 4.")
print("Passing truck is at (14, 3) at time 3.")
# --- CELL ---


# The encounter checker - a second pair of eyes for
# the back-up against one other timeline. It does NOT
# trust the timelines. At every time step it checks:
# the main truck and the other are never in the same
# cell, and the main truck never moves into the cell
# the other is leaving at the same step - a head-on
# swap. It also checks the main truck moves one
# cell a step, straight south, on pavement.
def check_encounter(blocked, time_a, time_b):
    """Takes in: the blocked cells and two timelines.
    Does: lines them up time by time. If one timeline
    ends first, that one has arrived and stays put at
    its last cell. Checks same-cell meets, head-on
    swaps, one-cell moves, and pavement.
    Produces: (True, 'OK') or (False, reason)."""
    total = max(len(time_a), len(time_b))
    last_a = time_a[-1]
    last_b = time_b[-1]
    for t in range(total):
        a = time_a[t] if t < len(time_a) else last_a
        b = time_b[t] if t < len(time_b) else last_b
        if a in blocked:
            return False, (
                f"time {t}: main truck is on blocked "
                f"cell {a}"
            )
        if b in blocked:
            return False, (
                f"time {t}: other is on blocked "
                f"cell {b}"
            )
        if a == b:
            return False, (
                f"time {t}: both at {a} - they meet"
            )
        if t > 0:
            pa = time_a[t - 1] if t - 1 < len(time_a) \
                else last_a
            pb = time_b[t - 1] if t - 1 < len(time_b) \
                else last_b
            if a == pb and b == pa:
                return False, (
                    f"time {t - 1}-{t}: swap {pa} and "
                    f"{pb} - head-on"
                )
        if t > 0:
            pa = time_a[t - 1] if t - 1 < len(time_a) \
                else last_a
            if get_distance(pa, a) > 14:
                return False, (
                    f"time {t - 1}-{t}: main truck jumps "
                    f"from {pa} to {a}"
                )
    return True, (
        f"OK - no meet in {total} time steps"
    )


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


def check_route(blocked, path, start, goal, reported):
    """Takes in: blocked cells, a route, a start, a
    goal, and a reported total cost.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, and the
    total adds up.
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


# The crossing times, worked out by hand before the
# checker runs: the back-up with no wait crosses
# (14, 3) at time 3 and (14, 2) at time 4. The
# passing truck is at (14, 3) at time 3. The person
# is at (14, 2) at time 4. So no wait means two
# meets, one after the other. Waiting 2 steps moves
# the crossings to time 5 and time 6 - after both
# have cleared.
print("No wait: the truck is met at time 3, the")
print("person at time 4. Wait 2: crossings move to")
print("times 5 and 6, after both have cleared.")
# --- CELL ---


# Scenario A - a person walks by. Main truck waits
# 2 steps at STOP, then backs in. Total time: 2
# wait + 5 back-up = 7 steps. Predict first: where
# is the person when the main truck crosses the
# walkway at (14, 2) - and by how many cells?
main_a = backup_cells(2)
person_a = person_cells()
print("Scenario A - person walks by, main waits 2:")
print("  Main crosses (14, 2) at time 6:",
      main_a[6] == (14, 2))
print("  Person at time 6:", person_a[6])
print("  Main total time:", len(main_a) - 1, "steps")
ok_a, msg_a = check_encounter(blocked, main_a, person_a)
print(f"Scenario A: encounter check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
draw_yard(backup_cells(0), person_a, None,
          "Scenario A - person walks by, main waits 2\n"
          "blue = back-up, magenta = person walking,\n"
          "gold = guides, white = faded walkway")
# --- CELL ---


# Scenario B - a truck drives by. Same wait: 2 steps
# at STOP, then back in. Total time 7 steps.
# Predict first: where is the passing truck when the
# main truck crosses the lane at (14, 3) - and is
# the same wait enough for a truck as for a person?
main_b = backup_cells(2)
truck_b = passing_cells()
print("Scenario B - truck drives by, main waits 2:")
print("  Main crosses (14, 3) at time 5:",
      main_b[5] == (14, 3))
print("  Passing truck at time 5:", truck_b[5])
print("  Main total time:", len(main_b) - 1, "steps")
ok_b, msg_b = check_encounter(blocked, main_b, truck_b)
print(f"Scenario B: encounter check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
# --- CELL ---


# Scenario C - BOTH at once. The person walks the
# walkway AND the truck drives the lane, at the
# same time. Main truck waits 2, then backs in.
# Predict first: does one wait cover both - or
# does the second one need a longer wait?
main_c = backup_cells(2)
print("Scenario C - both at once, main waits 2:")
ok_c1, msg_c1 = check_encounter(blocked, main_c,
                                person_cells())
print(f"  Against the person: encounter check "
      f"{'PASS' if ok_c1 else 'FAIL'} - {msg_c1}")
ok_c2, msg_c2 = check_encounter(blocked, main_c,
                                passing_cells())
print(f"  Against the truck: encounter check "
      f"{'PASS' if ok_c2 else 'FAIL'} - {msg_c2}")
draw_yard(backup_cells(0), person_cells(),
          passing_cells(),
          "Scenario C - person AND truck, main waits 2\n"
          "blue = back-up, magenta = person,\n"
          "cyan = passing truck, gold = guides")
# --- CELL ---


# Scenario D - NO WAIT, the wrong move. Both at
# once, and the main truck backs in straight away.
# Predict first: which meet comes first - the
# truck at time 3, or the person at time 4?
main_d = backup_cells(0)
print("Scenario D - both at once, main does not wait:")
ok_d1, msg_d1 = check_encounter(blocked, main_d,
                                passing_cells())
print(f"  Against the truck: encounter check "
      f"{'PASS' if ok_d1 else 'FAIL'} - {msg_d1}")
ok_d2, msg_d2 = check_encounter(blocked, main_d,
                                person_cells())
print(f"  Against the person: encounter check "
      f"{'PASS' if ok_d2 else 'FAIL'} - {msg_d2}")
print("  (expect FAIL on both - the truck first at")
print("  time 3, then the person at time 4.)")
# --- CELL ---


# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total for the entry.
ok_f, msg_f = check_route(blocked, path_in, GATE, STOP,
                          cost_in + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is the real one.)")
# 2. A route that jumps two cells.
fake_jump = [GATE, (4, 10), STOP]
ok_j, msg_j = check_route(blocked, fake_jump, GATE, STOP,
                          0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (2, 10) to (4, 10) is two cells.)")
# 3. The back-up itself, straight and clear.
ok_up, msg_up = check_straight(blocked, backup_cells(0),
                               STOP, B7)
print(f"Back-up: straight check {'PASS' if ok_up else 'FAIL'}"
      f" - {msg_up}")
# 4. The entry, checked.
ok_in, msg_in = check_route(blocked, path_in, GATE, STOP,
                            cost_in)
print(f"Entry: route check {'PASS' if ok_in else 'FAIL'}"
      f" - {msg_in}")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. About to enter is not entering. What does the
#    main truck wait for - and where does it wait?
#    (Clue: it waits at STOP, in the open area. Why
#    is STOP a good place to wait, and not the lane
#    in front of the bays?)
# 2. Scenario A and Scenario B pass with the same
#    wait, 2 steps. Why does one wait cover a person
#    AND a truck - and what would have to change for
#    the wait to be different? (Clue: look at the
#    crossing times. When is each one at the crossing
#    - and when does the main truck get there?)
# 3. Scenario D fails twice, truck first, person
#    second. Why does the truck meet come first -
#    and what does that tell you about which crossing
#    is closer to STOP? (Clue: the back-up crosses
#    (14, 3) before (14, 2). Which one is the lane,
#    and which one is the walkway?)
# 4. The walkway paint is faded (_89), night, rain.
#    Why does faded paint make the person harder to
#    see - and what is the rule when you cannot see
#    the line clearly? (Clue: the Nov 11 rule is
#    "stop when unsure". Who is the walkway for?)
# Then change one thing yourself and predict before you
# run it: the main truck waits only 1 step instead of
# 2, then backs in, with both the person and the
# truck coming. Does the encounter still pass - and
# if it does, by how many cells at each crossing?
# (Clue: with wait 1, the main truck crosses (14, 3)
# at time 4 and (14, 2) at time 5. Where is the
# passing truck at time 4 - and the person at
# time 5?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 10 closes when you can explain, in")
print("your own words: why waiting at STOP is the")
print("whole job - and why a faded line at night in")
print("the rain means stop, not trust the paint.")
