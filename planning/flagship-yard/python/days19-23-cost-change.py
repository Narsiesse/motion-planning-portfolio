# Days 19-23 - Cost change: the planner picks the cheapest
# route, not the shortest. One idea only: a step costs its
# distance PLUS the price of the ground you step on. Road
# costs 0 extra. Grass costs extra. Give grass a price and
# the planner goes around it - even if the way around is
# longer. From Sebastian Lague's A* series, Episode 6
# (weights): the new cost of a step = g + GetDistance +
# the ground price of the cell you step onto.
# Credit: A* from Sebastian Lague's A* series (Episodes 1-2);
# the weights idea from Episode 6. This is our own small grid
# version, built on the Days 4-7 planner.

import heapq
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 2)
GOAL = (17, 9)
GRASS_PRICE = 10  # the one change: 0 in Scenario 1, 10 in 2


def road_cells():
    """Takes in: nothing. Does: lists the road cells - the
    L-shaped road: east along row 2, then north up column
    17 to the goal.
    Produces: a set of (x, y) road cells."""
    road = set()
    for x in range(2, 18):
        road.add((x, 2))
    for y in range(2, 10):
        road.add((17, y))
    return road


def build_penalty(grass_price):
    """Takes in: the price of one grass cell.
    Does: builds a price list for the whole yard - road
    cells cost 0 extra, every other cell costs the grass
    price. Start is on the road; the goal is on the road.
    Produces: penalty[y][x], the extra cost of stepping
    onto that cell."""
    road = road_cells()
    penalty = []
    for y in range(YARD_HEIGHT):
        row = []
        for x in range(YARD_WIDTH):
            if (x, y) in road:
                row.append(0)
            else:
                row.append(grass_price)
        penalty.append(row)
    return penalty


def get_distance(a, b):
    """Takes in: two cells. Does: counts the price between
    them using as many diagonal steps as it can (14 each),
    then straight steps for what is left (10 each).
    Produces: that price. 3 across, 1 up = 34. 2 across,
    2 up = 28. From Lague's Episode 6 - 10 is one straight
    step, 14 is one diagonal step (the diagonal of a 1 x 1
    square is about 1.4, times 10)."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if dx > dy:
        return 14 * dy + 10 * (dx - dy)
    return 14 * dx + 10 * (dy - dx)


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)),
      "(expect 34: 1 diagonal 14 + 2 straight 20)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)),
      "(expect 28: 2 diagonals, not 40)")
print("Setup done. Yard is 20 x 12. Road runs east along")
print("row 2, then north up column 17. Grass price is set")
print("per scenario: 0, then 10.")




# The planner - the same A* as Days 4-7, with two changes.
# 1. Eight moves, not four: straight (10) and diagonal (14).
#    The step cost is GetDistance plus the ground price of
#    the cell you step onto.
# 2. The guess (h) is still GetDistance only - distance, no
#    ground price. It never counts MORE than the real cost
#    left, because ground prices are never negative. So A*
#    still finds the cheapest route, not just a cheap one.
# The waiting list holds the lowest-total-guess cell first.
def astar_cost(penalty, start, goal):
    """Takes in: the price list, a start cell, a goal cell.
    Does: searches the waiting list lowest-total-guess first
    until it checks the goal.
    Produces: (path, total cost) - the path as a list of
    cells, start to goal, and its total cost in price units.
    Produces (None, None) if no path exists.
    Raises a plain error if start or goal is outside the
    yard."""
    width = len(penalty[0])
    height = len(penalty)
    for name, cell in (("start", start), ("goal", goal)):
        if not (0 <= cell[0] < width and 0 <= cell[1] < height):
            raise ValueError(
                f"{name} {cell} is outside the "
                f"{width} x {height} yard."
            )
    # Diagonals first: among equal-cost routes the planner
    # then takes the diagonal shortcut, so the picture shows
    # the straight line, not a zigzag.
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
            step = get_distance(current, nxt)
            new_g = g_score[current] + step
            new_g += penalty[nxt[1]][nxt[0]]
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + get_distance(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None  # Waiting list ran out: no path exists


def price_path(path, penalty):
    """Takes in: a path and a price list.
    Does: adds up the price of every step - GetDistance
    plus the ground price of the cell stepped onto.
    Produces: the total cost. The start cell's own ground
    is never charged - you are already standing on it."""
    total = 0
    for i in range(1, len(path)):
        step = get_distance(path[i - 1], path[i])
        total += step + penalty[path[i][1]][path[i][0]]
    return total


def show_cost_table(name, path, penalty):
    """Takes in: a name, a path, and a price list.
    Does: prints the price of every step - the distance
    (10 straight, 14 diagonal), the ground price of the
    cell stepped onto, and the running total (g).
    Produces: the printed table."""
    print(f"{name} - the price of every step:")
    print("  step  from -> to      dist  ground  running")
    total = 0
    for i in range(1, len(path)):
        step = get_distance(path[i - 1], path[i])
        ground = penalty[path[i][1]][path[i][0]]
        total += step + ground
        print(f"  {i:2d}    {path[i-1]} -> {path[i]}  "
              f"{step:3d}   {ground:3d}    {total:3d}")
    print(f"  TOTAL: {len(path) - 1} steps, cost {total}")


print("Planner ready. Eight moves, straight 10, diagonal 14.")




def draw_yard_cost(path, title):
    """Takes in: a path and a title.
    Does: draws the yard - road brown, grass green, the
    route as a blue line through the cell middles, start
    green, goal red, and the truck as an orange rectangle
    at the start, 4 long x 2 wide, facing east, with an
    arrow pointing east (the way the road runs).
    Produces: the plot.
    """
    road = road_cells()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            colour = "tan" if (x, y) in road else "lightgreen"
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
        plt.Rectangle((GOAL[0], GOAL[1]), 1, 1, facecolor="red")
    )
    # The truck is a rectangle, 4 long x 2 wide, facing east.
    # Centre of the start cell (2.5, 2.5): 2 long each way,
    # 1 wide each way - x 0.5 to 4.5, y 1.5 to 3.5. The arrow
    # points east, the way the road runs from the start.
    ax.add_patch(
        plt.Rectangle((0.5, 1.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.5)
    )
    ax.annotate("", xy=(5.5, 2.5), xytext=(4.5, 2.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(YARD_WIDTH + 1))
    ax.set_yticks(range(YARD_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend()
    ax.set_title(title)
    plt.show()


def draw_compare(path_a, path_b):
    """Takes in: two routes. Does: draws both on the same
    yard - Scenario 1's route blue, Scenario 2's route red
    - so the shortcut and the road sit side by side.
    Produces: the plot.
    """
    road = road_cells()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            colour = "tan" if (x, y) in road else "lightgreen"
            ax.add_patch(
                plt.Rectangle((x, y), 1, 1, facecolor=colour)
            )
    ax.add_patch(
        plt.Rectangle((START[0], START[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((GOAL[0], GOAL[1]), 1, 1, facecolor="red")
    )
    for path, style, label in [
            (path_a, "b-o", "Scenario 1: shortest (grass 0)"),
            (path_b, "r-o", "Scenario 2: easiest (grass 10)")]:
        px = [cell[0] + 0.5 for cell in path]
        py = [cell[1] + 0.5 for cell in path]
        ax.plot(px, py, style, label=label)
    # The truck again, at the start, facing east.
    ax.add_patch(
        plt.Rectangle((0.5, 1.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.5)
    )
    ax.annotate("", xy=(5.5, 2.5), xytext=(4.5, 2.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(YARD_WIDTH + 1))
    ax.set_yticks(range(YARD_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Shortest (blue) vs easiest (red)\n"
                 "orange = truck at the start, facing east")
    plt.show()




# Scenario 1 - grass is free (price 0).
# The planner only counts distance, so it takes the straight
# diagonal shortcut - the shortest route in steps.
# Predict first: how many steps, and what does it cost?
# Work it out before you run it: 15 cells apart sideways, 7
# up - how many diagonal steps, how many straight, and what
# do they add up to?
penalty_a = build_penalty(0)
path_a, cost_a = astar_cost(penalty_a, START, GOAL)
print("Scenario 1 - grass free. Route found:",
      path_a is not None)
print("  Steps:", len(path_a) - 1 if path_a else "no route",
      "(expect 15: 7 diagonal + 8 straight)")
print("  Total cost:", cost_a,
      "(expect 178: 7 x 14 + 8 x 10)")
print("  Route:", path_a)
show_cost_table("Scenario 1 - grass free", path_a, penalty_a)
draw_yard_cost(path_a,
               "Scenario 1 - grass free: the shortcut\n"
               "brown = road (free), green = grass (free)")




# Scenario 2 - THE ONE CHANGE: grass now costs 10 a cell.
# Everything else is the same yard, the same start, the same
# goal. Only the ground price changed.
# Predict first: does the planner still take the shortcut?
# Every grass cell now costs 10 extra. The shortcut steps on
# grass 14 times. The road costs 0 extra. Which route wins -
# and by how much?
penalty_b = build_penalty(GRASS_PRICE)
path_b, cost_b = astar_cost(penalty_b, START, GOAL)
print("Scenario 2 - grass costs 10 a cell. Route found:",
      path_b is not None)
print("  Steps:", len(path_b) - 1 if path_b else "no route",
      "(expect 21: 14 along the road, 1 diagonal, 6 north)")
print("  Total cost:", cost_b,
      "(expect 214: 14 x 10 + 14 + 6 x 10)")
print("  Route:", path_b)
show_cost_table("Scenario 2 - grass 10", path_b, penalty_b)
draw_yard_cost(path_b,
               "Scenario 2 - grass costs 10: the road wins\n"
               "brown = road (free), green = grass (10 a cell)")




# Compare - the same two routes, priced the same way.
# The shortcut is shorter in steps. The road is cheaper in
# total cost. The planner picks the cheaper one.
short_cut = price_path(path_a, penalty_b)
print("Compare - both routes priced with grass at 10:")
print(f"  Scenario 1 route (the shortcut): "
      f"{len(path_a) - 1} steps, cost {short_cut}")
print(f"  Scenario 2 route (the road): "
      f"{len(path_b) - 1} steps, cost {cost_b}")
print(f"  The road is longer by "
      f"{len(path_b) - len(path_a)} steps, but cheaper by "
      f"{short_cut - cost_b} - so the planner takes the road.")
draw_compare(path_a, path_b)




# The first checker - a second pair of eyes. It does NOT
# trust the planner. For a route and a reported total it
# checks:
# 1. the route exists, starts at the start and ends at the
#    goal;
# 2. every step is one legal move - straight or diagonal,
#    one cell, inside the yard;
# 3. every step's price is GetDistance plus the ground price
#    of the cell stepped onto, and the total adds up;
# 4. the chosen route is the cheaper of the two routes
#    compared, under the same ground prices.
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
    width = len(penalty[0])
    height = len(penalty)
    total = 0
    for i in range(1, len(path)):
        px, py = path[i - 1]
        x, y = path[i]
        if not (0 <= x < width and 0 <= y < height):
            return False, f"step {i} {path[i]} is outside"
        dx, dy = x - px, y - py
        if dx == 0 and dy == 0:
            return False, f"step {i} stays in place"
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        step = get_distance(path[i - 1], path[i])
        total += step + penalty[y][x]
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


def compare_costs(penalty, path_x, path_y, name_x, name_y):
    """Takes in: a price list and two routes.
    Does: prices both routes under the same prices and
    says which one is cheaper.
    Produces: (True, 'OK') if path_y is the cheaper one,
    or (False, reason)."""
    cost_x = price_path(path_x, penalty)
    cost_y = price_path(path_y, penalty)
    if cost_y < cost_x:
        return True, (
            f"OK - {name_y} ({cost_y}) is cheaper than "
            f"{name_x} ({cost_x}) by {cost_x - cost_y}"
        )
    return False, (
        f"{name_y} ({cost_y}) is NOT cheaper than "
        f"{name_x} ({cost_x})"
    )


# Run the checker on both scenarios.
ok, msg = check_cost_route(penalty_a, path_a, START, GOAL,
                           cost_a)
print(f"Scenario 1: cost check {'PASS' if ok else 'FAIL'}"
      f" - {msg}")
print("  (expect PASS - 15 steps, every step 10 or 14,")
print("  ground price 0, total adds up)")
ok_b, msg_b = check_cost_route(penalty_b, path_b, START, GOAL,
                               cost_b)
print(f"Scenario 2: cost check {'PASS' if ok_b else 'FAIL'}"
      f" - {msg_b}")
print("  (expect PASS - 21 steps, the road route, total")
print("  adds up)")

# Check 4: under Scenario 2's prices, is the road route
# really the cheaper of the two?
ok_c, msg_c = compare_costs(penalty_b, path_a, path_b,
                            "the shortcut", "the road")
print(f"Cheaper route: {'PASS' if ok_c else 'FAIL'} - {msg_c}")
print("  (expect PASS - the road beats the shortcut, even")
print("  though it is 6 steps longer)")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total - Scenario 2's total reported as 178,
#    Scenario 1's total, as if the grass were free.
ok_f, msg_f = check_cost_route(penalty_b, path_b, START, GOAL,
                               178)
print(f"Doctored total: cost check {'PASS' if ok_f else 'FAIL'}"
      f" - {msg_f}")
print("  (expect FAIL - the road route's real total is 214,")
print("  not 178. The 178 belongs to the free-grass shortcut.)")
# 2. A route that jumps - two cells east in one step.
#    A truck cannot hop two cells.
fake_jump = [START, (4, 2), GOAL]
ok_j, msg_j = check_cost_route(penalty_b, fake_jump, START,
                               GOAL, 0)
print(f"Jumping route: cost check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - the step from (2, 2) to (4, 2) is")
print("  two cells, not one.)")




# Top-10 task #5 - pick the best path. The check:
print("Top-10 task #5 - pick the best path:")
print("  Cost set by the planner: YES - road 0, grass 10.")
print("  Cheapest path found, not just shortest: YES.")
print("  The road (21 steps) beats the shortcut")
print("  (15 steps) on total cost, 214 vs 318.")
print("  Tested with a checker: YES - the first checker")
print("  re-added every step and compared both routes.")


# Explain-back - say it in your own words, after running:
# 1. What does the movement penalty do to the cost of a
#    step? (Clue: look at one line of the cost table - the
#    step cost is the distance AND the ground price.)
# 2. Why does a longer path in steps cost less overall?
#    (Clue: count the steps of each route, then add up the
#    ground prices. Which route pays the ground price, and
#    how many times?)
# 3. What does h (the guess) leave out, and why does that
#    keep the answer correct? (Clue: h counts distance only.
#    Does it ever count MORE than the real cost left?)
# Then change one thing yourself and predict before you run
# it: set GRASS_PRICE to 5 in Scenario 2. Does the planner
# still take the road, or does it find a third route? What is
# the total - and how does it compare with the road's 214?
# Run it and say what happened.
# Your own words, filed Nov 6: cost is a choice, not a fact.
# The planner finds the cheapest path BY THE COST YOU SET.
print("Done. Days 19-23 close when you can explain, in your")
print("own words, why the longer road beats the shorter")
print("shortcut - and what the guess (h) leaves out.")

