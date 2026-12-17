# Layer 8 - Yard A - one in, one out
# A food distribution yard known to the
# driver. One quadrant, rough grid, 20 x 12. NOT
# to scale. B7 is approximate, not to scale - do
# not over-claim precision. The photos are the
# truth; the grid is the model.
#
# SEPARATE from the original Yard A draft and
# from Layers 1-7 and 9. Do not change them. This
# layer adds ONE thing only: the encounter - one
# truck comes in while another goes out, and the
# rule that keeps them apart.
#
# GROUND TRUTH - photographed, Nov 11 night:
# - Photo _80/_81: the gate, closed, across the
#   entrance road, booth on the right.
# - Photo _85: the path near the parked trailers,
#   before the hard right turn to set up for B7.
# - Photo _86: inside-yard view of PC - the
#   parked combo on the bend.
# - Photo _87/_88: Bay 7 and the area in front of
#   it, where the combo goes before backing up.
#
# HIS WORDS, Nov 12, 04:17 - the rule:
# - One truck comes in, another is exiting.
# - As the truck we focus on leaves B7 and heads
#   out, it meets a truck coming in.
# - The exiting truck goes parallel to PC and
#   stops beside PC, and waits for the truck
#   that is entering the yard.
# - Reverse, same rule: when our main truck is
#   entering and another combo is exiting, that
#   other combo waits parallel to PC as our main
#   truck enters the yard.
# - PC is the parked combo on the bend. Waiting
#   beside PC is the hold point - one truck
#   passes, the other waits.
#
# IMAGINED, not photographed - marked plainly:
# - The hold cell beside PC, (16, 8). No photo
#   shows exactly where a truck pulls in beside
#   PC; the RULE is his words, the CELL is the
#   model's guess. The exit path itself he will
#   show tomorrow - nothing past the gate in this
#   layer is built from the exit path. If his
#   showing moves the hold point, the map moves -
#   not the rule.
# - The other truck in the encounter is imagined
#   from his words, not photographed: after hours
#   the yard was quiet, only the fuel driver and
#   his truck on site.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel. Run
# the code and check the numbers before you send
# it. If I catch an error, fix it once and stop.
#
# The root, first: a narrow road holds one truck
# at a time. Two trucks in the same corridor is
# not a plan - it is a meet. The answer is not a
# faster truck. It is a hold point, off the road,
# beside PC, where one truck waits while the
# other passes. Wait, then go. The rule is the
# same both ways - in or out, the truck that is
# leaving waits beside PC.
#
# Credit: planner and checker reused from the
# original Yard A draft and Layer 7. Only the
# hold point and the two-truck time steps are new.

import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
GATE = (2, 10)    # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face
HOLD = (16, 8)    # the hold point, beside PC
# IMAGINED - see the header. PC is parked at
# (15, 9) and (16, 9); HOLD sits just south of
# PC, off the through lane, parallel to it.
MEDIAN = {(18, 10)}  # median post, FOB + intercom
# --- CELL ---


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


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    off the road, out of the way.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def blocked_cells(gate_open=True):
    """Takes in: whether the gate is open.
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the
    trailers, PC parked, and the median post.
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
print("HOLD (16, 8), beside PC at (15, 9), (16, 9).")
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
print("diagonal 14. The hold cell is pavement here -")
print("it is the one new cell in this layer.")
# --- CELL ---


def draw_yard(path_a, path_b, title):
    """Takes in: the main truck's path, the other
    truck's path, and a title.
    Does: draws the yard - pavement tan, grass green
    (no-drive), building dark grey, trailers black,
    PC blue, median post purple, GATE green, STOP
    gold, B7 red, HOLD cyan. The entering truck is
    an orange rectangle at the gate, 4 long x 2
    wide, facing east, arrow pointing east - the
    way in. The exiting truck is an orange
    rectangle at B7, 2 wide x 4 long, facing north,
    arrow pointing north - the pull-out.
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
    if path_a:
        px = [cell[0] + 0.5 for cell in path_a]
        py = [cell[1] + 0.5 for cell in path_a]
        ax.plot(px, py, "b-o",
                label="main truck")
    if path_b:
        px = [cell[0] + 0.5 for cell in path_b]
        py = [cell[1] + 0.5 for cell in path_b]
        ax.plot(px, py, "m-o",
                label="other truck")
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
    # Entering truck: rectangle 4 long x 2 wide at
    # the gate, facing east. Centre (2.5, 10.5):
    # x 0.5 to 4.5, y 9.5 to 11.5. Arrow east.
    ax.add_patch(
        plt.Rectangle((0.5, 9.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(5.5, 10.5), xytext=(4.5, 10.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    # Exiting truck: rectangle 2 wide x 4 long at
    # B7, facing north. Centre (14.5, 1.5):
    # x 13.5 to 15.5, y -0.5 to 3.5 - drawn from
    # y 0 up, 2 wide x 4 long. Arrow north.
    ax.add_patch(
        plt.Rectangle((13.5, 0), 2, 4, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(14.5, 4.5), xytext=(14.5, 4),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(YARD_WIDTH + 1))
    ax.set_yticks(range(YARD_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    if path_a or path_b:
        ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


# --- CELL ---
# The two legs, from the planner. Entry GATE to STOP
# is the original draft's Scenario B. Exit STOP to
# GATE is the reverse, same corridor, same price.
# Predict first: does the exit leg really cost the
# same as the entry - and does the planner route it
# through the hold cell, or straight up the road?
blocked = blocked_cells(gate_open=True)
path_in, cost_in = astar_paved(blocked, GATE, STOP)
path_out, cost_out = astar_paved(blocked, STOP, GATE)
print("Entry - GATE to STOP. Route found:",
      path_in is not None)
print("  Steps:", len(path_in) - 1 if path_in else "no route")
print("  Total cost:", cost_in)
print("  Route:", path_in)
print("Exit leg - STOP to GATE. Route found:",
      path_out is not None)
print("  Steps:", len(path_out) - 1 if path_out else "no route")
print("  Total cost:", cost_out)
print("  Route:", path_out)
print("  Hold cell in the exit leg?",
      HOLD in path_out if path_out else "no route")
draw_yard(path_in, path_out,
          "Layer 8 - Yard A - one in, one out\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, purple = median, cyan = HOLD")
# --- CELL ---


# Time steps - the encounter itself. A step is one
# cell for one truck. Two timelines are lists of
# cells, one per step, starting at time 0. A truck
# that waits repeats its cell. The pull-out is a
# straight line: B7 (14, 1) north to STOP (14, 6).
# The run to the hold is explicit: STOP, (15, 6),
# (16, 6), (17, 7), (17, 8), HOLD (16, 8).
# The run from the hold to the gate is explicit:
# (17, 8), (17, 9), (17, 10), then west along the
# top road to GATE (2, 10).
def pullout_cells():
    """Takes in: nothing.
    Does: builds the pull-out, B7 straight north to
    STOP - the back-up run backwards, 5 steps.
    Produces: the list of cells, B7 to STOP."""
    return straight_line(B7, STOP)


def to_hold_cells():
    """Takes in: nothing.
    Does: builds the run from STOP to the hold point
    beside PC: (15, 6), (16, 6), (17, 7), (17, 8),
    HOLD (16, 8). Five steps.
    Produces: the list of cells, STOP to HOLD."""
    return [STOP, (15, 6), (16, 6), (17, 7),
            (17, 8), HOLD]


def from_hold_cells():
    """Takes in: nothing.
    Does: builds the run from the hold point to the
    gate: (17, 8), (17, 9), (17, 10), then west
    along the top road to GATE (2, 10).
    Produces: the list of cells, HOLD to GATE."""
    cells = [HOLD, (17, 8), (17, 9), (17, 10)]
    for x in range(16, 1, -1):
        cells.append((x, 10))
    return cells


def run_with_wait(legs, wait_at, wait_steps):
    """Takes in: a list of legs (each a list of cells,
    first cell of a leg repeats the last cell of the
    leg before it), a cell to wait at, and how many
    steps to wait there.
    Does: walks the legs, one cell a step, standing
    still at the wait cell for the wait steps, and
    then carrying on.
    Produces: the full timeline, one cell per time."""
    timeline = []
    for leg in legs:
        for cell in leg:
            if timeline and cell == timeline[-1]:
                continue
            timeline.append(cell)
            if cell == wait_at and wait_steps > 0:
                for _ in range(wait_steps):
                    timeline.append(cell)
                wait_steps = 0
    return timeline


print("Pull-out: B7 to STOP, straight north,",
      len(pullout_cells()) - 1, "steps.")
print("STOP to HOLD:", to_hold_cells())
print("HOLD to GATE:", len(from_hold_cells()) - 1,
      "steps, first three:", from_hold_cells()[:4])
# --- CELL ---


# The encounter checker - a second pair of eyes for
# TWO trucks. It does NOT trust the timelines. At
# every time step it checks: the two trucks are
# never in the same cell, and neither truck moves
# into the cell the other truck is leaving at the
# same step - that is a head-on swap, nose to nose,
# and it counts as a meet. It also checks each
# timeline moves one cell a step, on pavement.
def check_encounter(blocked, time_a, time_b):
    """Takes in: the blocked cells and two timelines.
    Does: lines them up time by time. If one timeline
    ends first, that truck has arrived and stays put
    at its last cell. Checks same-cell meets, head-on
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
                f"time {t}: truck A is on blocked "
                f"cell {a}"
            )
        if b in blocked:
            return False, (
                f"time {t}: truck B is on blocked "
                f"cell {b}"
            )
        if a == b:
            return False, (
                f"time {t}: both trucks at {a} - "
                "they meet"
            )
        if t > 0:
            pa = time_a[t - 1] if t - 1 < len(time_a) \
                else last_a
            pb = time_b[t - 1] if t - 1 < len(time_b) \
                else last_b
            if a == pb and b == pa:
                return False, (
                    f"time {t - 1}-{t}: trucks swap "
                    f"{pa} and {pb} - head-on"
                )
        if t > 0:
            pa = time_a[t - 1] if t - 1 < len(time_a) \
                else last_a
            pb = time_b[t - 1] if t - 1 < len(time_b) \
                else last_b
            if get_distance(pa, a) > 14:
                return False, (
                    f"time {t - 1}-{t}: truck A jumps "
                    f"from {pa} to {a}"
                )
            if get_distance(pb, b) > 14:
                return False, (
                    f"time {t - 1}-{t}: truck B jumps "
                    f"from {pb} to {b}"
                )
    return True, (
        f"OK - no meet in {total} time steps"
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


# The entering truck passes the bend at these times:
# (17, 9) at step 15, (17, 8) at step 16, (17, 7)
# at step 17. So the exiting truck must be in the
# hold by step 16 - and may leave it only once the
# bend is clear, at step 17. It reaches the hold at
# step 10 (5 pull-out + 5 to the hold) and waits 7
# steps, steps 11 to 17.
print("Bend times for the entering truck: (17, 9) at")
print("step 15, (17, 8) at 16, (17, 7) at 17.")
print("The exiting truck reaches HOLD at step 10 and")
print("waits 7 steps, then leaves at step 18.")
# --- CELL ---


# Scenario A - main truck EXITS, other truck ENTERS.
# Main: pull-out B7 to STOP (5), STOP to HOLD (5),
# wait 7 at HOLD, HOLD to GATE (18). Total 35
# steps. Other: GATE to STOP (20), then it stays
# at STOP. Predict first: does the main truck clear
# the bend before the entering truck gets there -
# and where is each truck when the other passes the
# bend?
main_a = run_with_wait(
    [pullout_cells(), to_hold_cells(),
     from_hold_cells()],
    HOLD, 7)
other_a = path_in + [STOP] * (len(main_a) - len(path_in))
print("Scenario A - main exits, other enters:")
print("  Main timeline, first 12:", main_a[:12])
print("  Main reaches HOLD at time 10:",
      main_a[10] == HOLD)
print("  Main total time:", len(main_a) - 1, "steps")
print("  Other total time:", len(other_a) - 1, "steps")
print("  Main at time 16 (other at (17, 8)):",
      main_a[16])
print("  Main at time 18 (leaving HOLD):",
      main_a[18])
ok_a, msg_a = check_encounter(blocked, main_a, other_a)
print(f"Scenario A: encounter check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
draw_yard(main_a, other_a,
          "Scenario A - main exits, other enters\n"
          "blue = main truck, magenta = other truck,\n"
          "cyan = HOLD beside PC (blue), gold = STOP")
# --- CELL ---


# Scenario B - REVERSE: main truck ENTERS, other
# combo EXITS. Same rule, same numbers - that is
# the point, not a copy error. Main: GATE to STOP
# (20). Other: pull-out (5), STOP to HOLD (5),
# wait 7 at HOLD, HOLD to GATE (18). Total 35.
# Predict first: if the rule is the same both ways,
# should the times match Scenario A exactly - and
# which truck is sitting in the hold this time?
other_b = run_with_wait(
    [pullout_cells(), to_hold_cells(),
     from_hold_cells()],
    HOLD, 7)
main_b = path_in + [STOP] * (len(other_b) - len(path_in))
print("Scenario B - main enters, other exits:")
print("  Other reaches HOLD at time 10:",
      other_b[10] == HOLD)
print("  Other total time:", len(other_b) - 1, "steps")
print("  Main total time:", len(main_b) - 1, "steps")
print("  Other at time 16 (main at (17, 8)):",
      other_b[16])
ok_b, msg_b = check_encounter(blocked, main_b, other_b)
print(f"Scenario B: encounter check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
# --- CELL ---


# Scenario C - NO WAIT, the wrong move. The exiting
# truck drives straight out while the other truck
# drives straight in, both from time 0, nobody
# waits anywhere. The straight-out run is the
# pull-out plus the planner's exit leg, skipping
# the hold entirely. Predict first: where do they
# meet - and at what time?
main_c = pullout_cells() + path_out[1:]
other_c = path_in
print("Scenario C - nobody waits:")
print("  Main timeline, times 11 to 14:",
      main_c[11:15])
print("  Other timeline, times 11 to 14:",
      other_c[11:15])
ok_c, msg_c = check_encounter(blocked, main_c, other_c)
print(f"Scenario C: encounter check "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
print("  (expect FAIL - two trucks, one corridor,")
print("  nobody waits. The meet is the proof.)")

# Scenario D - the hold in the WRONG PLACE. The
# exiting truck waits on the road itself, at
# (17, 9), instead of beside PC. It gets there at
# step 10 and sits there. The entering truck reaches
# (17, 9) at step 15. Predict first: does waiting
# count if you wait in the way - or does the hold
# have to be OFF the road to work?
road_hold = (17, 9)
main_d = pullout_cells()
main_d += [(15, 6), (16, 6), (17, 7), (17, 8),
           road_hold]
main_d += [road_hold] * 7
main_d += [(17, 10)]
for x in range(16, 1, -1):
    main_d.append((x, 10))
other_d = path_in + [STOP] * (len(main_d) - len(path_in))
print("Scenario D - waiting on the road, (17, 9):")
print("  Main sits at (17, 9) from time 10.")
print("  Other reaches (17, 9) at time 15.")
ok_d, msg_d = check_encounter(blocked, main_d, other_d)
print(f"Scenario D: encounter check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect FAIL - waiting counts only if you")
print("  wait OFF the through lane, beside PC.)")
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
# 3. The entry and exit legs themselves, checked.
ok_in, msg_in = check_route(blocked, path_in, GATE, STOP,
                            cost_in)
print(f"Entry: route check {'PASS' if ok_in else 'FAIL'}"
      f" - {msg_in}")
ok_out, msg_out = check_route(blocked, path_out, STOP, GATE,
                              cost_out)
print(f"Exit leg: route check "
      f"{'PASS' if ok_out else 'FAIL'} - {msg_out}")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The road holds one truck at a time. What is the
#    hold point - and where is it, in plain words?
#    (Clue: it is beside PC, the parked combo on the
#    bend. What is PC, and why is beside it off the
#    road?)
# 2. Scenario A passes and Scenario C fails. What is
#    the one difference between them - and what kind
#    of meet happens in Scenario C, at what time?
#    (Clue: look at the two timelines at times 12 and
#    13. Each truck moves into the cell the other one
#    just left. What is that called?)
# 3. Scenario D fails too, even though the truck
#    waited. Why does waiting on the road not count -
#    and what does that say about WHERE a hold point
#    has to be? (Clue: the entering truck reaches
#    (17, 9) at step 15. Who is sitting there?)
# 4. Scenario B has the same times as Scenario A.
#    Why - and what does that tell you about the
#    rule? (Clue: is the rule about which truck is
#    "main", or about the road?)
# Then change one thing yourself and predict before you
# run it: the exiting truck waits only 4 steps at the
# hold instead of 7, then leaves. Does the encounter
# still pass - and if not, what kind of meet is it?
# (Clue: the entering truck is at (17, 8) at step
# 16. Where is the exiting truck at step 16 if it
# leaves at step 15?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 8 closes when you can explain, in")
print("your own words: why one truck waits beside PC")
print("while the other passes - and why waiting on")
print("the road is not waiting at all.")
