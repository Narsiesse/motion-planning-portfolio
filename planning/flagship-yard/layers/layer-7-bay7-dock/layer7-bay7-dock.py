# Layer 7 - Yard A - Bay 7 dock
# A food distribution yard known to the driver.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photos are the truth; the grid is
# the model.
#
# SEPARATE from the original Yard A draft and
# from Layers 1-6. Do not change them. This layer
# adds ONE thing only: the dock itself - the Bay 7
# door, the yellow guide lines, the dock lock, the
# chocks rule, and the faded walkway paint.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _87: Bay 7 door, closed, number 7, dock
#   seal around it, GREEN light on the right, dock
#   lock below the door. Sign: "IF OVERRIDING DOCK
#   LOCK DRIVER MUST CHOCK WHEELS".
# - Photo _88: the area in front of Bay 7, where
#   the combo goes before backing up - open wet
#   yard, yellow guide lines, blue tractors of the site
#   parked in the distance.
# - Photo _89: faded paint of a walkway - a yellow
#   line on the concrete, faded, wet.
# - Photo _85: the path near the parked trailers,
#   before the hard right turn to set up for B7.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The root, first: reaching the bay is not docking.
# Docking is three things: the trailer doors line
# up with the bay door, the dock lock holds, and
# the wheels are chocked. A green light says the
# bay is ready. A red light says wait. And the
# faded walkway paint says: at night in the rain,
# do not trust the paint to keep people out of the
# back-up line - stop when unsure.
#
# Credit: planner and checker reused from the
# original Yard A draft. Only the dock rules,
# the guide lines, and the walkway are new.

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


def guide_cells():
    """Takes in: nothing.
    Does: lists the yellow guide lines on the dock
    apron - two lines, x = 13 and x = 15, y = 2
    to 6. The back-up lane runs between them, x = 14.
    Photographed in _87 and _88: yellow lines on
    the wet concrete in front of Bay 7.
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
print("Guide lines and the walkway are paint - they")
print("never block. A person on them does.")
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
    PC blue, median post purple, walkway white,
    guide lines gold, person magenta, GATE green,
    STOP yellow, B7 red, and the truck as an orange
    rectangle at the gate, 4 long x 2 wide, facing
    east, arrow pointing east - the way in.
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
            elif person is not None and (x, y) in person:
                colour = "magenta"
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
    # The truck is a rectangle, 4 long x 2 wide, at the
    # gate, facing east. Centre of the gate cell (2.5,
    # 10.5): x 0.5 to 4.5, y 9.5 to 11.5. The arrow
    # points east, the way in.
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
# Entry - GATE to STOP, PC parked, gate open.
# The same route as the original draft, Scenario B:
# east along the top road, south down the east
# road, west into the open apron to STOP (14, 6).
# Predict first: does the entry change at all when
# the dock rules are added - or is the dock a
# separate step that starts only at STOP?
blocked = blocked_cells(gate_open=True)
path_in, cost_in = astar_paved(blocked, GATE, STOP)
print("Entry - GATE to STOP, PC parked. Route found:",
      path_in is not None)
print("  Steps:", len(path_in) - 1 if path_in else "no route")
print("  Total cost:", cost_in)
print("  Route:", path_in)
draw_yard(path_in,
          "Layer 7 - Yard A - entry, GATE to STOP\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, purple = median, gold = guides,\n"
          "white = faded walkway")
# --- CELL ---


# The back-up - separate, straight, 90 degrees.
# From STOP (14, 6) straight south to B7 (14, 1).
# No angle, no drift: same x all the way down,
# between the two yellow guide lines, x = 13 and
# x = 15, and across the faded walkway at (14, 2).
# Predict first: is the back-up line clear - and
# which cells does it cross that are only paint?
backup = straight_line(STOP, B7)
print("Back-up - straight south, STOP to B7:")
print("  Steps:", len(backup) - 1, "Cells:", backup)
print("  Same x all the way: no angle, no drift.")
print("  Between the guides, across the walkway.")
# --- CELL ---


# The dock rule - reaching the bay is not docking.
# The sign on the Bay 7 door says: "IF OVERRIDING
# DOCK LOCK DRIVER MUST CHOCK WHEELS". So docking
# needs three things: the green light (bay ready),
# the trailer at B7 (doors lined up), and the
# wheels chocked. A dock lock override is allowed
# ONLY if the chocks cover it.
def dock_check(at_b7, chocks_set, lock_over,
               light_green):
    """Takes in: whether the trailer is at B7, whether
    the wheels are chocked, whether the dock lock
    was overridden, and whether the light is green.
    Does: applies the sign's rule, in order: red
    light means wait, not at B7 means no dock, no
    chocks means no dock - and an override without
    chocks is the one the sign calls out by name.
    Produces: (True, 'OK') or (False, reason)."""
    if not light_green:
        return False, "red light - bay not ready, wait"
    if not at_b7:
        return False, "not at B7 - no dock to lock"
    if not chocks_set:
        if lock_over:
            return False, ("dock lock overridden and no "
                           "chocks - the sign says "
                           "chock wheels")
        return False, "no chocks set - chock wheels"
    if lock_over:
        return True, ("docked - lock overridden, but "
                      "chocks set, as the sign says")
    return True, "docked - lock engaged, chocks set"


# Scenario A - green light, lock engaged, chocks set.
# The clean dock. Predict first: does every part of
# the rule pass - light, at B7, lock, chocks?
ok_a, msg_a = dock_check(True, True, False, True)
print(f"Scenario A - green light, lock, chocks: "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")

# Scenario B - THE ONE CHANGE: the driver overrides
# the dock lock AND does not chock the wheels.
# Everything else is the same - at B7, green light.
# Predict first: what does the sign say about this
# exact case - and does the checker catch it?
ok_b, msg_b = dock_check(True, False, True, True)
print(f"Scenario B - lock overridden, no chocks: "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
print("  (expect FAIL - the sign calls this case out.)")

# Scenario C - red light. The bay is not ready.
# The truck does not back in at all - it waits at
# STOP. Predict first: is "wait" a failure, or is
# it the right answer when the light is red?
ok_c, msg_c = dock_check(False, False, False, False)
print(f"Scenario C - red light: "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
print("  (expect FAIL as a dock - and the wait at STOP")
print("  is the right move, not a longer route.)")
# --- CELL ---


# Scenario D - a person on the faded walkway.
# IMAGINED, not photographed: after hours the yard
# was quiet, only the fuel driver and his truck on
# site, so no person was seen walking. His words say
# people walk the yard checking the reefers are
# running. Here one walks the faded walkway across
# the back-up line, at (14, 2) - right where the
# back-up crosses the walkway.
# The faded paint is the point: in _89 the line is
# faded, and at night in the rain a faded line is
# hard to see - so the driver cannot trust the paint
# to keep people out of the line. The rule is the
# same as the back-up rule from Nov 11: stop when
# unsure.
# Predict first: the back-up is straight and the
# person is one cell in it - what does the checker
# say, and at which step?
person_d = {(14, 2)}
blocked_d = blocked_cells(gate_open=True, person=person_d)
print("Scenario D - person on the faded walkway (14, 2):")
print("  IMAGINED - no person was photographed tonight.")
print("  The walkway paint is faded (_89), night, rain.")
draw_yard(backup,
          "Scenario D - person on the faded walkway\n"
          "tan = pavement, gold = guides, white = walk,\n"
          "magenta = person, red = B7, gold cell = STOP",
          person=person_d)
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route it checks: the route
# exists, starts/ends right, every step is one legal
# move on pavement, and the total adds up. For the
# back-up it checks: same x, one cell south per step,
# ends at B7, and no step lands on a blocked cell.
# For the guides it checks: every back-up cell sits
# between the two yellow lines, x = 13 and x = 15.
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


def check_guides(cells):
    """Takes in: the back-up cells.
    Does: checks every cell sits between the two
    yellow guide lines, x = 13 and x = 15 - the
    lane the photo shows in front of Bay 7.
    Produces: (True, 'OK') or (False, reason)."""
    for cell in cells:
        if cell[0] != 14:
            return False, (
                f"{cell} is outside the guide lines - "
                "the lane is x = 14, between 13 and 15"
            )
    return True, "OK - every cell between the guides"


# Run the checker on the entry, the back-up, and the
# guides. The dock scenarios were checked above by
# dock_check itself - A PASS, B FAIL, C FAIL.
ok_in, msg_in = check_route(blocked, path_in, GATE, STOP,
                            cost_in)
print(f"Entry: route check {'PASS' if ok_in else 'FAIL'}"
      f" - {msg_in}")
ok_up, msg_up = check_straight(blocked, backup, STOP, B7)
print(f"Back-up: straight check {'PASS' if ok_up else 'FAIL'}"
      f" - {msg_up}")
ok_g, msg_g = check_guides(backup)
print(f"Guides: guide check {'PASS' if ok_g else 'FAIL'}"
      f" - {msg_g}")
ok_d, msg_d = check_straight(blocked_d, backup, STOP, B7)
print(f"Scenario D: straight check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect FAIL - step 4 lands on the person at")
print("  (14, 2), on the faded walkway. Wait, do not")
print("  back over a person you cannot see.)")

# The checker must also CATCH bad reports. Three fakes:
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
# 3. A fake dock report - lock overridden, no chocks,
#    claimed as docked. The checker is the sign.
ok_k, msg_k = dock_check(True, False, True, True)
print(f"Fake dock claim: dock check "
      f"{'PASS' if ok_k else 'FAIL'} - {msg_k}")
print("  (expect FAIL - overridden with no chocks is the")
print("  exact case the sign calls out.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The dock needs three things. What are they - and
#    which one does the green light stand for? (Clue:
#    the light is on the wall by the door, _87. What
#    does green mean, and what does red mean?)
# 2. Scenario B fails on the dock rule. In the real
#    yard, what would you do instead - skip the chocks,
#    or set them before you override the lock? (Clue:
#    read the sign again. What does it say you MUST do?)
# 3. The walkway paint is faded (_89), and it is night
#    and raining. Why does that change the back-up -
#    and what is the rule when you cannot see the line
#    clearly? (Clue: the Nov 11 rule is "stop when
#    unsure". Who is the walkway for - and who might
#    be on it?)
# 4. The entry route is the same as the original
#    draft's Scenario B. Why did the dock rules not
#    change the entry - and where do the dock rules
#    start? (Clue: what is at STOP, and what is at B7?)
# Then change one thing yourself and predict before you
# run it: dock with the lock overridden AND the chocks
# set. Does dock_check pass - and what does its message
# say? Why?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 7 closes when you can explain, in")
print("your own words: why reaching the bay is not")
print("docking - and why a faded walkway at night in")
print("the rain means stop, not trust the paint.")
