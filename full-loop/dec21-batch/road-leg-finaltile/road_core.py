"""Road-leg FINAL short tile (170 m, eastbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
1000tile2 nominal end (4895.5,8.5) heading east (seat TRUE Dec 21: endpoint 0.108 m, crosstrack 0.82 m, checker_pass True) -> outbound terminus interface (5065.5,8.5). Chain from yard gate-exit interface (5.5,8.5) reaches 5060.0 m model one-way. Turnaround to return lane is DECLARED in return tile 1, not driven here.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 5075, 20
START = (4895, 8); GOAL = (5065, 8)
START_XY = (4895.5, 8.5); GOAL_XY = (5065.5, 8.5)
TILE_LENGTH_M = 170.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "1000tile2/finaltile interface at (4895.5, 8.5) heading east",
    "prev_tile_nominal_end_xy": [4895.5, 8.5],
    "tile_end": "outbound terminus interface at (5065.5, 8.5) heading east",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
    "chain_from_yard_gate_m_model_only": 5060.0,
}
def hazard_cells():
    h = {}
    h["cone_cluster"] = {(4925, 6), (4926, 6), (4927, 7)}
    h["parked_vehicle"] = {(4975, 7), (4975, 8), (4976, 7), (4976, 8), (4977, 7), (4977, 8), (4978, 7), (4978, 8), (4979, 7), (4979, 8)}
    h["snowbank"] = {(5025, 6), (5026, 6), (5027, 6), (5028, 6), (5029, 6), (5030, 6), (5031, 6), (5032, 6), (5033, 6), (5034, 6)}
    h["debris"] = {(5045, 10), (5046, 10)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (6 <= y <= 13)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 5000.5, "y_start": 14.5, "y_end": 4.5, "speed_mps": 0.7,
       "trigger_ego_x": 4940}
ONCOMING = {"x_start": 5020.5, "y": 12.5, "speed_mps": 5.0,
            "trigger_ego_x": 4915}
CYCLIST = {"x_start": 4935.5, "y": 6.2, "speed_mps": 0.9,
           "trigger_ego_x": 4900}
def get_distance(a, b):
    dx = abs(a[0]-b[0]); dy = abs(a[1]-b[1])
    return 14*dy+10*(dx-dy) if dx > dy else 14*dx+10*(dy-dx)
def astar(blocked, start, goal):
    moves = [(1,1),(1,0),(0,1),(-1,1),(1,-1),(-1,0),(0,-1),(-1,-1)]
    open_list = [(get_distance(start, goal), 0, start)]; counter = 0
    came = {start: None}; g = {start: 0}; closed = set(); expanded = 0
    while open_list:
        f, _, cur = heapq.heappop(open_list)
        if cur in closed: continue
        closed.add(cur); expanded += 1
        if cur == goal:
            path = []
            while cur is not None:
                path.append(cur); cur = came[cur]
            path.reverse(); return path, g[goal], expanded
        for dx, dy in moves:
            nxt = (cur[0]+dx, cur[1]+dy)
            if not (0 <= nxt[0] < W and 0 <= nxt[1] < H): continue
            if nxt in blocked: continue
            if dx and dy and ((cur[0]+dx, cur[1]) in blocked
                              or (cur[0], cur[1]+dy) in blocked):
                continue
            ng = g[cur] + get_distance(cur, nxt)
            if nxt not in g or ng < g[nxt]:
                g[nxt] = ng; came[nxt] = cur; counter += 1
                heapq.heappush(open_list,
                               (ng+get_distance(nxt, goal), counter, nxt))
    return None, None, expanded
def check_path(blocked, path, start, goal):
    reasons = []
    if not path: return False, ["no path"], None
    if path[0] != start: reasons.append(f"start {path[0]} != {start}")
    if path[-1] != goal: reasons.append(f"goal {path[-1]} != {goal}")
    cost = 0
    for i, c in enumerate(path):
        if c in blocked: reasons.append(f"blocked cell {c} at step {i}")
        if i:
            d = max(abs(c[0]-path[i-1][0]), abs(c[1]-path[i-1][1]))
            if d != 1: reasons.append(f"non-adjacent step {i}")
            cost += 14 if (c[0] != path[i-1][0] and c[1] != path[i-1][1]) else 10
    return (not reasons), reasons, cost
