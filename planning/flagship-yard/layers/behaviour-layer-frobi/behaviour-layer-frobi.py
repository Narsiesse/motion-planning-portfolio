# Behaviour layer - Yard A (FROBI)
# A food distribution yard known to the
# driver. One quadrant, rough grid, 20 x 12. NOT
# to scale. B7 is approximate, not to scale - do
# not over-claim precision. The photos are the
# truth; the grid is the model.
#
# SEPARATE from the original Yard A draft and
# from Layers 1-10. Do not change them. This
# layer adds ONE thing only: the behaviour layer
# - the decisions on top of the planner. The
# planner finds the route. The behaviour layer
# decides, step by step, whether to GO or WAIT.
#
# SCOPE - enter + turn only, NO back-up yet. The
# route is START (2, 10) to STOP (14, 6) only.
# The back-up into B7 is NOT in this layer.
# That comes later, on top of this one.
#
# GROUND TRUTH - the wait rules, his words:
# - Layer 8 (Nov 12, 04:17): one truck in, one
#   out - the truck that waits goes parallel to
#   PC and stops beside PC, at HOLD (16, 8),
#   until the lane clears.
# - Layer 10 (Nov 12, 04:17): about to enter
#   B7, a person walks by or a truck drives by -
#   the main truck waits, then goes.
# - Layer 1: PC on the road means no path - the
#   truck waits until PC parks.
# Those three waits are the seed of this layer.
# Here they stop being hand-written presets and
# become one tree that asks the same questions
# every step.
#
# WHAT A BEHAVIOUR TREE IS, in plain words:
# A behaviour tree is a set of yes/no questions
# that decides what to do next. The tree asks
# the questions in order, every step, and the
# first answer that fits wins.
# - FALLBACK: try each branch in order until
#   one works. "Try this; if it fails, try the
#   next." The root of our tree is a fallback.
# - SEQUENCE: do each step in order, and stop
#   if one fails. "Do this AND this AND this -
#   if any one fails, stop."
# Our tree asks three yes/no questions:
# 1. way_clear - is PC off the road south?
# 2. person_clear - is no person on the cell I
#    am about to drive into?
# 3. oncoming_clear - is no oncoming combo on
#    the cell I am about to drive into?
# If any answer is no, the truck WAITS. If all
# three are yes, the truck GOES. One exception:
# if the oncoming combo is coming up the bend,
# the truck steps aside into HOLD (16, 8),
# beside PC, and waits there - because waiting
# on the bend road would block the oncoming
# combo's way out.
#
# THE ROOT, first: the planner knows the map,
# but the map does not change. The yard does.
# PC moves, a person walks by, a combo comes
# out. The behaviour layer is the part that
# watches the yard change, step by step, and
# decides GO or WAIT. Waiting is a decision,
# not doing nothing.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once
# and stop.
#
# Credit: planner and checker reused from the
# original Yard A draft. The wait rules are from
# Layers 1, 8 and 10. Only the tree is new.
# --- CELL ---
import heapq
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 10)   # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face
HOLD = (16, 8)    # the hold point, beside PC


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the top road in, the
    east road south, the open apron, the dock apron,
    and the hold cell beside PC, (16, 8).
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
    paved.add(HOLD)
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


def pc_on_road():
    """Takes in: nothing.
    Does: lists PC, the parked combo, ON the bend -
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
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the
    trailers, PC. B7 is kept open: it is the bay,
    not a wall.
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
print("HOLD (16, 8), beside PC at (15, 9), (16, 9).")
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


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("Blocked cells are never entered. No path is an answer.")
# --- CELL ---


# The behaviour tree - the decisions on top of
# the planner. The world is a small dict:
# - "pc_park": the time PC parks (0 = parked
#   from the start, 5 = on the road until 5).
# - "person": a list of cells, one per time, or
#   None if nobody is walking.
# - "oncoming": a list of cells, one per time,
#   or None if no combo is coming out.
# A list that runs out keeps its last cell - the
# person or combo has arrived and stays put.
def person_at(world, t):
    """Takes in: the world and a time.
    Does: looks up where the person is at that
    time. Produces: the cell, or None."""
    cells = world["person"]
    if cells is None:
        return None
    if t >= len(cells):
        return cells[-1]
    return cells[t]


def oncoming_at(world, t):
    """Takes in: the world and a time.
    Does: looks up where the oncoming combo is at
    that time. Produces: the cell, or None."""
    cells = world["oncoming"]
    if cells is None:
        return None
    if t >= len(cells):
        return cells[-1]
    return cells[t]


def way_clear(world, t):
    """Takes in: the world and a time.
    Does: asks the first yes/no question - is PC
    off the road south by this time?
    Produces: True if PC has parked, else False."""
    return t >= world["pc_park"]


def person_on(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks the second question - is the person
    on that cell at that time?
    Produces: True if yes, else False."""
    return person_at(world, t) == cell


def oncoming_on(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks the third question - is the oncoming
    combo on that cell at that time?
    Produces: True if yes, else False."""
    return oncoming_at(world, t) == cell


def pc_cells_at(world, t):
    """Takes in: the world and a time.
    Does: lists where PC is at that time - on the
    road, or parked in its space.
    Produces: a set of (x, y) PC cells."""
    if way_clear(world, t):
        return pc_parked()
    return pc_on_road()


def cell_clear(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks all three questions for that cell,
    now and at the next time - the truck must not
    drive into a cell someone is about to enter.
    Produces: True only if every answer is yes."""
    if not way_clear(world, t):
        return False
    if person_on(world, t, cell):
        return False
    if person_on(world, t + 1, cell):
        return False
    if oncoming_on(world, t, cell):
        return False
    if oncoming_on(world, t + 1, cell):
        return False
    return True


def decide(truck, next_cell, world, t):
    """Takes in: where the truck is, the next cell
    on the route, the world, and the time.
    Does: runs the tree. The root is a fallback -
    try each branch in order until one works.
    Branch 1: at the hold, bend clear - return.
    Branch 2: next cell blocked by the oncoming,
    and the truck is at the bend - step aside.
    Branch 3: next cell blocked - WAIT.
    Branch 4: all clear - GO.
    Produces: (action, cell). Action is GO, WAIT,
    HOLD, or RETURN."""
    if truck == HOLD:
        back = (17, 8)
        if cell_clear(world, t, back):
            return "RETURN", back
        return "WAIT", truck
    if next_cell is None:
        return "WAIT", truck
    if not way_clear(world, t):
        return "WAIT", truck
    blocked_by_oncoming = (
        oncoming_on(world, t, next_cell)
        or oncoming_on(world, t + 1, next_cell)
    )
    blocked_by_person = (
        person_on(world, t, next_cell)
        or person_on(world, t + 1, next_cell)
    )
    if blocked_by_oncoming and truck == (17, 8):
        return "HOLD", HOLD
    if blocked_by_oncoming or blocked_by_person:
        return "WAIT", truck
    return "GO", next_cell


def run_behaviour(path, world, max_time=60):
    """Takes in: the planner's route, the world,
    and a time cap.
    Does: walks the route one cell a step, asking
    the tree at every step, until STOP or the cap.
    Produces: (timeline, decisions) - one cell per
    time, and one decision per step."""
    timeline = [path[0]]
    decisions = []
    i = 0
    for t in range(max_time):
        truck = timeline[-1]
        if truck == STOP:
            break
        if truck == HOLD:
            nxt = path[i]
        elif i + 1 < len(path):
            nxt = path[i + 1]
        else:
            nxt = None
        action, cell = decide(truck, nxt, world, t)
        decisions.append(action)
        timeline.append(cell)
        if action == "GO":
            i += 1
    return timeline, decisions


def count_steps(decisions):
    """Takes in: the decision log.
    Does: counts the drive steps and the wait
    steps. HOLD and RETURN are drive steps - the
    truck moves. WAIT is a wait step.
    Produces: (drive steps, wait steps)."""
    waits = sum(1 for d in decisions if d == "WAIT")
    return len(decisions) - waits, waits


def log_decisions(timeline, decisions):
    """Takes in: the timeline and the decision log.
    Does: prints the decisions grouped into runs -
    one line per run, not one line per step.
    Produces: the printed log."""
    start = 0
    for t in range(1, len(decisions) + 1):
        if t == len(decisions) or \
                decisions[t] != decisions[start]:
            act = decisions[start]
            a = timeline[start]
            b = timeline[t]
            if act == "WAIT":
                print(f"  t={start}-{t - 1}: WAIT at {a}")
            elif act == "HOLD":
                print(f"  t={start}: HOLD to {b}")
            elif act == "RETURN":
                print(f"  t={start}: RETURN to {b}")
            else:
                print(f"  t={start}-{t - 1}: GO {a} to {b}")
            start = t


# The checker - a second pair of eyes. It does NOT
# trust the tree or the timeline. For a run it
# checks: it starts at START and ends at STOP;
# at every time, the truck is never where PC, the
# person, or the oncoming combo is; every move is
# one legal cell on pavement; the truck never
# moves into a cell PC, a person, or the oncoming
# combo holds, now or next; and the drive cost
# adds up to the reported total. It checks the
# behaviour, not another checker.
def check_behaviour(blocked, timeline, world, reported):
    """Takes in: the blocked cells, the timeline,
    the world, and a reported drive cost.
    Does: re-walks the run, step by step, and
    checks the start, the end, every move, every
    meet, and the total.
    Produces: (True, 'OK') or (False, reason)."""
    if not timeline:
        return False, "no timeline to check"
    if timeline[0] != START:
        return False, f"starts at {timeline[0]}, not {START}"
    if timeline[-1] != STOP:
        return False, f"ends at {timeline[-1]}, not {STOP}"
    for t in range(len(timeline)):
        cell = timeline[t]
        if cell in pc_cells_at(world, t):
            return False, (
                f"time {t}: truck at {cell} where "
                "PC is"
            )
        if person_on(world, t, cell):
            return False, (
                f"time {t}: truck at {cell} where "
                "the person is"
            )
        if oncoming_on(world, t, cell):
            return False, (
                f"time {t}: truck at {cell} where "
                "the oncoming combo is"
            )
    total = 0
    for t in range(len(timeline) - 1):
        a = timeline[t]
        b = timeline[t + 1]
        if a == b:
            continue
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"time {t}-{t + 1}: jumps from {a} "
                f"to {b} - not one cell"
            )
        if b in blocked:
            return False, f"time {t + 1}: {b} is blocked"
        if not way_clear(world, t):
            return False, (
                f"time {t}: moved while PC is on "
                "the road"
            )
        if person_on(world, t, b) or \
                person_on(world, t + 1, b):
            return False, (
                f"time {t + 1}: moved into {b} "
                "while the person is there"
            )
        if oncoming_on(world, t, b) or \
                oncoming_on(world, t + 1, b):
            return False, (
                f"time {t + 1}: moved into {b} "
                "while the oncoming combo is there"
            )
        total += get_distance(a, b)
    if total != reported:
        return False, (
            f"reported total {reported}, measured "
            f"total {total}"
        )
    waits = sum(1 for t in range(len(timeline) - 1)
                if timeline[t + 1] == timeline[t])
    drives = len(timeline) - 1 - waits
    return True, (
        f"OK - {drives} drive steps, {waits} waits, "
        f"total {total}"
    )


def draw_yard(cells, pc_cells, title, person_cell=None,
              oncoming_cells=None):
    """Takes in: the driven cells, where PC is, a
    title, and optionally the person's crossing
    cell and the oncoming combo's path.
    Does: draws the yard - pavement tan, grass
    green (no-drive), building dark grey, trailers
    black, PC blue, HOLD cyan, start green, STOP
    gold, B7 red, the driven route blue, and the
    truck as an orange rectangle at the start, 4
    long x 2 wide, facing east, arrow east.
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
            elif (x, y) == HOLD:
                colour = "cyan"
            elif (x, y) in pc_cells:
                colour = "royalblue"
            elif (x, y) in paved:
                colour = "tan"
            else:
                colour = "lightgreen"
            ax.add_patch(
                plt.Rectangle((x, y), 1, 1, facecolor=colour)
            )
    if cells:
        px = [cell[0] + 0.5 for cell in cells]
        py = [cell[1] + 0.5 for cell in cells]
        ax.plot(px, py, "b-o",
                label="driven route, with waits")
    if oncoming_cells:
        px = [c[0] + 0.5 for c in oncoming_cells]
        py = [c[1] + 0.5 for c in oncoming_cells]
        ax.plot(px, py, "m-o", label="oncoming combo")
    if person_cell is not None:
        ax.add_patch(
            plt.Rectangle(person_cell, 1, 1,
                          facecolor="magenta")
        )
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
    # The truck is a rectangle, 4 long x 2 wide, at
    # the start, facing east. Centre (2.5, 10.5):
    # x 0.5 to 4.5, y 9.5 to 11.5. Arrow east, the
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
    if cells or oncoming_cells:
        ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


print("Tree ready. Three questions, every step:")
print("way clear, person clear, oncoming clear.")
print("Any no means WAIT. All yes means GO.")
# --- CELL ---


# Scenario A - all clear. PC is parked, no person
# walks by, no combo comes out. The tree asks its
# three questions at every step, and every answer
# is yes - so it is GO all the way to STOP.
# Predict first: how many steps, what cost, and
# how many waits does a clear yard need?
blocked_a = blocked_cells(pc_parked())
path_a, cost_a = astar_paved(blocked_a, START, STOP)
world_a = {"pc_park": 0, "person": None,
           "oncoming": None}
time_a, dec_a = run_behaviour(path_a, world_a)
drives_a, waits_a = count_steps(dec_a)
print("Scenario A - all clear:")
print("  Planner route:", len(path_a) - 1, "steps,",
      "cost", cost_a)
print("  Behaviour log:")
log_decisions(time_a, dec_a)
print("  Drive steps:", drives_a, "Wait steps:",
      waits_a, "Total time:", len(time_a) - 1)
ok_a, msg_a = check_behaviour(blocked_a, time_a,
                              world_a, cost_a)
print(f"Scenario A: behaviour check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
draw_yard(time_a, pc_parked(),
          "Scenario A - all clear: GO all the way\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, cyan = HOLD beside PC")
# --- CELL ---


# Scenario B - PC on the road at first. PC is on
# the bend for the first 5 steps, then parks in
# its space. The plan is the same as Scenario A
# - the planner plans on PC parked. The behaviour
# is different: the tree asks "way clear?" and
# the answer is no, so the truck waits at the
# gate. Predict first: how many waits - and does
# the drive change at all once PC parks?
blocked_b = blocked_cells(pc_parked())
path_b, cost_b = astar_paved(blocked_b, START, STOP)
world_b = {"pc_park": 5, "person": None,
           "oncoming": None}
time_b, dec_b = run_behaviour(path_b, world_b)
drives_b, waits_b = count_steps(dec_b)
print("Scenario B - PC on the road, then parks:")
print("  Planner route:", len(path_b) - 1, "steps,",
      "cost", cost_b)
print("  Behaviour log:")
log_decisions(time_b, dec_b)
print("  Drive steps:", drives_b, "Wait steps:",
      waits_b, "Total time:", len(time_b) - 1)
ok_b, msg_b = check_behaviour(blocked_b, time_b,
                              world_b, cost_b)
print(f"Scenario B: behaviour check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
# --- CELL ---


# Scenario C - a person crosses the enter lane.
# The person stands on the grass beside the road,
# then crosses slowly at (10, 10) - on the road
# at times 6, 7 and 8, then walks on south. The
# truck reaches (9, 10) at time 7. Predict first:
# how many waits - and where does the truck wait?
person_c = [(10, 11)] * 6 + [(10, 10)] * 3 + \
    [(10, 9), (10, 8), (10, 7), (10, 6),
     (10, 5), (10, 4), (10, 3), (10, 2)]
blocked_c = blocked_cells(pc_parked())
path_c, cost_c = astar_paved(blocked_c, START, STOP)
world_c = {"pc_park": 0, "person": person_c,
           "oncoming": None}
time_c, dec_c = run_behaviour(path_c, world_c)
drives_c, waits_c = count_steps(dec_c)
print("Scenario C - person crosses the enter lane:")
print("  Person on (10, 10) at times 6, 7, 8.")
print("  Planner route:", len(path_c) - 1, "steps,",
      "cost", cost_c)
print("  Behaviour log:")
log_decisions(time_c, dec_c)
print("  Drive steps:", drives_c, "Wait steps:",
      waits_c, "Total time:", len(time_c) - 1)
ok_c, msg_c = check_behaviour(blocked_c, time_c,
                              world_c, cost_c)
print(f"Scenario C: behaviour check "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
draw_yard(time_c, pc_parked(),
          "Scenario C - person crosses at (10, 10)\n"
          "magenta = the crossing, blue = driven\n"
          "route, cyan = HOLD beside PC",
          person_cell=(10, 10))
# --- CELL ---


# Scenario D - an oncoming combo comes out. The
# combo waits at STOP until time 14, then drives
# out the way it came in - up the bend road and
# west along the top road to the gate. Our truck
# drives in at the same time. Predict first: when
# does our truck meet the oncoming combo - and
# where does it step aside?
oncoming_d = [STOP] * 14 + [
    (14, 6), (15, 6), (16, 6), (17, 7),
    (17, 8), (17, 9), (17, 10),
    (16, 10), (15, 10), (14, 10), (13, 10),
    (12, 10), (11, 10), (10, 10), (9, 10),
    (8, 10), (7, 10), (6, 10), (5, 10),
    (4, 10), (3, 10), (2, 10)]
blocked_d = blocked_cells(pc_parked())
path_d, cost_d = astar_paved(blocked_d, START, STOP)
world_d = {"pc_park": 0, "person": None,
           "oncoming": oncoming_d}
time_d, dec_d = run_behaviour(path_d, world_d)
drives_d, waits_d = count_steps(dec_d)
cost_driven_d = price_path(time_d)
print("Scenario D - oncoming combo comes out:")
print("  Planner route:", len(path_d) - 1, "steps,",
      "cost", cost_d)
print("  Behaviour log:")
log_decisions(time_d, dec_d)
print("  Drive steps:", drives_d, "Wait steps:",
      waits_d, "Total time:", len(time_d) - 1)
print("  Driven cost (with the hold):", cost_driven_d)
ok_d, msg_d = check_behaviour(blocked_d, time_d,
                              world_d, cost_driven_d)
print(f"Scenario D: behaviour check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
draw_yard(time_d, pc_parked(),
          "Scenario D - oncoming combo, hold at HOLD\n"
          "magenta = oncoming combo, blue = driven\n"
          "route, cyan = HOLD beside PC",
          oncoming_cells=oncoming_d)
# --- CELL ---


# The checker must also CATCH bad reports. Three
# fakes:
# 1. A doctored total for Scenario C.
ok_f, msg_f = check_behaviour(blocked_c, time_c,
                              world_c, cost_c + 10)
print(f"Doctored total: behaviour check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is the real one.)")
# 2. A timeline with no waits in Scenario C - the
# truck drives straight through the person at
# (10, 10). The plan is the same; the behaviour
# is not. Predict first: at what time does the
# truck meet the person?
ok_m, msg_m = check_behaviour(blocked_c, path_c,
                              world_c, cost_c)
print(f"No wait, straight through: behaviour check "
      f"{'PASS' if ok_m else 'FAIL'} - {msg_m}")
print("  (expect FAIL - the truck moved into (10, 10)")
print("  while the person was there, at time 8.)")
# 3. A route that jumps two cells.
fake_jump = [START, (4, 10), STOP]
ok_j, msg_j = check_behaviour(blocked_a, fake_jump,
                              world_a, 0)
print(f"Jumping route: behaviour check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - (2, 10) to (4, 10) is two cells.)")
# 4. The planner routes themselves, checked.
for name, blocked, path, cost in [
        ("A", blocked_a, path_a, cost_a),
        ("B", blocked_b, path_b, cost_b),
        ("C", blocked_c, path_c, cost_c),
        ("D", blocked_d, path_d, cost_d)]:
    ok_r, msg_r = check_route(blocked, path, START,
                              STOP, cost)
    print(f"Scenario {name}: route check "
          f"{'PASS' if ok_r else 'FAIL'} - {msg_r}")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. What is a behaviour tree, in plain words - and
#    what are fallback and sequence? (Clue: fallback
#    tries each branch in order until one works;
#    sequence does each step in order and stops if
#    one fails. Which one is the root of our tree?)
# 2. Scenario B: the plan is the same as Scenario A,
#    but the truck waits 5 steps. What does the
#    behaviour layer add that the planner alone does
#    not know? (Clue: the planner plans on a map;
#    the tree decides in time. What changes over time
#    that the map does not show?)
# 3. Scenario C: the truck waits 2 steps for a
#    person. Why does it wait at (9, 10) instead of
#    driving up to the person? (Clue: the tree checks
#    the NEXT cell, not the cell the truck is on.
#    What would happen if it drove into (10, 10) at
#    time 8?)
# 4. Scenario D: the truck steps aside into HOLD
#    instead of just waiting on the road. Why does
#    waiting on the road not work here - and what
#    does the oncoming combo need that the truck is
#    blocking? (Clue: the oncoming combo comes UP
#    the bend road. If our truck waits at (17, 8),
#    where does the oncoming combo go?)
# Then change one thing yourself and predict before you
# run it: in Scenario B, PC parks after 8 steps
# instead of 5. How many waits does the truck make -
# and what is the total time to STOP? (Clue: the
# drive does not change - only the wait does. How
# many steps does the truck sit at the gate?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
# Done. This draft closes when you can explain, in
# your own words: what the tree asks at every step,
# why waiting is a decision and not doing nothing,
# and why the hold has to be off the road.
