# Day 8 - The circle footprint. One idea only: size.
# Same yard, same planner as Days 4-7. One new step:
# before planning, shrink the walkable grid by the vehicle's
# size. A cell only counts if the WHOLE circle fits there.
#
# Plain words:
# - point planner = checks only the middle of the vehicle
# - circle = the vehicle as a round shape that takes space
# - radius = how far the circle reaches from its middle, in cells
# - inflated grid = the grid after blocking every cell the
#   circle cannot sit in (an obstacle is too close)
# - footprint check = a second pair of eyes: every step of
#   the route must clear every obstacle by more than the radius
#
# What this does NOT do (stated limit, not hidden):
# - No rectangle, no heading, no turning. Turning is Days 13-18.
# - This step checks obstacles only, not the yard edge. A real
#   truck also needs room from the edge - that is a later
#   refinement, not something this step pretends to cover.
# - The circle is the simplest shape that takes space. A truck
#   is longer than wide, so a rectangle comes next - not today.

import math
import matplotlib.pyplot as plt
import heapq

YARD_WIDTH = 20
YARD_HEIGHT = 12


def make_grid(width, height):
    """Takes in: width and height in cells. Does: builds an empty grid.
    Produces: a grid where every cell is 0 (free)."""
    return [[0 for _ in range(width)] for _ in range(height)]


def add_obstacle(grid, x, y):
    """Takes in: the grid and one cell (x, y). Does: marks that cell blocked.
    Produces: nothing returned - it changes the grid in place."""
    height = len(grid)
    width = len(grid[0])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(
            f"Obstacle ({x}, {y}) is outside the "
            f"{width} x {height} yard."
        )
    grid[y][x] = 1


def place_point(grid, x, y, name):
    """Takes in: the grid, one cell (x, y), and the point's name.
    Does: checks the cell is inside the yard and not on an obstacle.
    Produces: the (x, y) pair, unchanged, once it has passed."""
    height = len(grid)
    width = len(grid[0])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(
            f"{name} ({x}, {y}) is outside the "
            f"{width} x {height} yard."
        )
    if grid[y][x] == 1:
        raise ValueError(
            f"{name} ({x}, {y}) sits on an obstacle. "
            "Move it to a free cell."
        )
    return (x, y)


def inflate_grid(grid, radius):
    """Takes in: the grid and a radius in cells.
    Does: builds a new grid where a cell is blocked if any
    obstacle centre is within the radius of that cell's centre
    (measured straight-line, centre to centre). Touching counts
    as blocked: the circle must clear, not just touch.
    Produces: the inflated grid. Radius 0 gives the grid back
    unchanged - that is the point planner."""
    height = len(grid)
    width = len(grid[0])
    obstacles = [(x, y) for y in range(height)
                 for x in range(width) if grid[y][x] == 1]
    new_grid = make_grid(width, height)
    for y in range(height):
        for x in range(width):
            for (ox, oy) in obstacles:
                dist = math.sqrt((x - ox) ** 2 + (y - oy) ** 2)
                if dist <= radius:
                    new_grid[y][x] = 1
                    break
    return new_grid


def draw_yard(grid, start, goal, path=None):
    """Takes in: the grid, start, goal, and an optional path.
    Does: draws free cells white, obstacles black,
    start green, goal red, and the path blue.
    Produces: the plot."""
    height = len(grid)
    width = len(grid[0])
    fig, ax = plt.subplots()
    for y in range(height):
        for x in range(width):
            if grid[y][x] == 1:
                ax.add_patch(
                    plt.Rectangle((x, y), 1, 1, facecolor="black")
                )
    if path:
        for (x, y) in path:
            if (x, y) not in (start, goal):
                ax.add_patch(
                    plt.Rectangle((x, y), 1, 1, facecolor="skyblue")
                )
    ax.add_patch(
        plt.Rectangle((start[0], start[1]), 1, 1, facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((goal[0], goal[1]), 1, 1, facecolor="red")
    )
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_xticks(range(width + 1))
    ax.set_yticks(range(height + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.set_title("Yard: green = start, red = goal, blue = path")
    plt.show()


print("Setup done. Yard is 20 x 12. No planner run yet.")


# The planner - the same A* as Days 4-7, unchanged.
# Credit: the standard A* search from Sebastian Lague's A* series
# (Episodes 1-2), adapted here to this yard grid.
def heuristic(a, b):
    """Takes in: two cells. Does: counts the steps between them
    going only up/down/left/right, ignoring obstacles.
    Produces: that count (the Manhattan distance)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid, start, goal):
    """Takes in: the grid, a start cell and a goal cell.
    Does: searches the waiting list lowest-total-guess first
    until it checks the goal.
    Produces: the path as a list of cells, start to goal.
    Produces None if no path exists (goal blocked off).
    Raises a plain error if start or goal is bad."""
    start = place_point(grid, start[0], start[1], "start")
    goal = place_point(grid, goal[0], goal[1], "goal")

    open_list = []  # (f, tie-breaker, cell)
    counter = 0
    heapq.heappush(open_list, (heuristic(start, goal), 0, start))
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
            return path
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < len(grid[0])):
                continue
            if not (0 <= nxt[1] < len(grid)):
                continue
            if grid[nxt[1]][nxt[0]] == 1:
                continue
            new_g = g_score[current] + 1
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + heuristic(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None  # Waiting list ran out: no path exists


print("Planner ready. Same A* as Days 4-7 - nothing changed in it.")


# The wall. One vertical wall at x=10, running the FULL height
# of the yard (y=0..11). That is on purpose: if the wall stopped
# short, the planner would correctly go around its end, and that
# would test the detour, not the gap. The gap is the only crossing.
# Narrow gap: one cell open, at y=5.
# Wide gap: three cells open, at y=4, y=5 and y=6.
# Start (2, 5) and goal (17, 5) sit on the same row as the gap,
# so the straight route is 15 steps - if it fits.
def build_wall(gap_rows):
    """Takes in: which rows of the wall are left open.
    Does: builds the wall at x=10, full height, except those rows.
    Produces: the grid with the wall in it."""
    grid = make_grid(YARD_WIDTH, YARD_HEIGHT)
    for y in range(0, 12):
        if y not in gap_rows:
            add_obstacle(grid, 10, y)
    return grid


START = (2, 5)
GOAL = (17, 5)


# Scenario A - the point planner, narrow gap.
# Predict first: the point only checks the middle, so the
# 1-cell gap should be enough. How many steps?
grid_a = build_wall([5])
path_a = astar(grid_a, START, GOAL)
print("Scenario A - point, narrow gap. Path found:",
      path_a is not None)
print("Scenario A - Steps:",
      len(path_a) - 1 if path_a else "no path")
print("Scenario A - Straight-line guess:",
      heuristic(START, GOAL))
draw_yard(grid_a, START, GOAL, path_a)


# Scenario B - the circle (radius 1), narrow gap.
# Predict first: the gap cell (10, 5) has wall above and below
# it, 1 cell away. The circle reaches 1 cell out, so it touches
# both. Will it fit?
grid_b_raw = build_wall([5])
grid_b = inflate_grid(grid_b_raw, 1)
path_b = astar(grid_b, START, GOAL)
print("Scenario B - circle radius 1, narrow gap. Path found:",
      path_b is not None)
print("Result: no path - the circle cannot fit through the gap. "
      "After inflation, the gap is closed."
      if path_b is None else "Unexpected: a path was found!")
draw_yard(grid_b, START, GOAL, path_b)


# Scenario C - the circle (radius 1), wide gap.
# Predict first: the gap is 3 cells wide now. The middle cell
# (10, 5) is 2 cells from the nearest wall - clear. The cells
# either side of it are 1 cell from the wall - blocked. So the
# circle should pass, but only through the middle cell.
grid_c_raw = build_wall([4, 5, 6])
grid_c = inflate_grid(grid_c_raw, 1)
path_c = astar(grid_c, START, GOAL)
print("Scenario C - circle radius 1, wide gap. Path found:",
      path_c is not None)
print("Scenario C - Steps:",
      len(path_c) - 1 if path_c else "no path")
print("Scenario C - Goes through (10, 5):",
      (10, 5) in path_c if path_c else "no path")
draw_yard(grid_c, START, GOAL, path_c)


# The footprint checker - a second pair of eyes.
# Do not trust the drawing alone. For every step of the route,
# measure the straight-line distance to every obstacle. If any
# step is within the radius, the route is not valid for the
# vehicle - even if the planner found it.
def check_footprint(grid, path, radius):
    """Takes in: the grid, a path, and the radius.
    Does: checks every path cell clears every obstacle by
    more than the radius.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no path to check"
    height = len(grid)
    width = len(grid[0])
    obstacles = [(x, y) for y in range(height)
                 for x in range(width) if grid[y][x] == 1]
    for i, (x, y) in enumerate(path):
        for (ox, oy) in obstacles:
            dist = math.sqrt((x - ox) ** 2 + (y - oy) ** 2)
            if dist <= radius:
                return False, (
                    f"step {i} at {(x, y)} is only "
                    f"{dist:.2f} from obstacle {(ox, oy)}"
                )
    return True, "OK - every step clears every obstacle"


def validate_path(grid, path, start, goal):
    """Takes in: grid, path, start, goal.
    Does: checks each step is next to the last one, in bounds,
    off obstacles, and starts/ends right.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no path to check"
    if path[0] != start:
        return False, f"starts at {path[0]}, not {start}"
    if path[-1] != goal:
        return False, f"ends at {path[-1]}, not {goal}"
    for i, (x, y) in enumerate(path):
        if not (0 <= x < len(grid[0]) and 0 <= y < len(grid)):
            return False, f"step {i} {path[i]} is outside the yard"
        if grid[y][x] == 1:
            return False, f"step {i} {path[i]} is on an obstacle"
        if i > 0:
            px, py = path[i - 1]
            if abs(x - px) + abs(y - py) != 1:
                return False, f"step {i} jumps from {path[i-1]}"
    return True, "OK - every step checks out"


# Run both checkers on the routes that were found.
# Scenario A is checked with radius 0 (the point).
# Scenario C is checked on the inflated grid, radius 1.
for name, raw_grid, grid, path, radius in [
        ("A (point, narrow gap)", grid_a, grid_a, path_a, 0),
        ("C (circle, wide gap)", grid_c_raw, grid_c, path_c, 1)]:
    ok, msg = validate_path(grid, path, START, GOAL)
    print(f"Scenario {name}: path check "
          f"{'PASS' if ok else 'FAIL'} - {msg}")
    ok2, msg2 = check_footprint(raw_grid, path, radius)
    print(f"Scenario {name}: footprint check "
          f"{'PASS' if ok2 else 'FAIL'} - {msg2}")


# Explain-back - say it in your own words, after running:
# "Why did the point planner accept the narrow gap, and why
# did the circle refuse it?"
# Then change one thing yourself and predict before you run it:
# try radius 0.5 on the narrow gap, or move the gap to another
# row. What changes, and why?
print("Done. Day 8 closes when you can explain, in your own words,")
print("why the point fit the narrow gap and the circle did not.")
