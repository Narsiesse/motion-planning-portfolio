"""Road-leg RETURN tile 3 v2 (1000 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Return tile 2 nominal end (3065.5,12.5) heading west -> return/next interface (2065.5,12.5). Run only after grading return tile 2.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 3075, 20
START = (3065, 12); GOAL = (2065, 12)
START_XY = (3065.5, 12.5); GOAL_XY = (2065.5, 12.5)
TILE_LENGTH_M = 1000.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "return2/return3 interface at (3065.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [3065.5, 12.5],
    "tile_end": "return3/next interface at (2065.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
}
def hazard_cells():
    h = {}
    h["cone_cluster_1a"] = {(3033, 13), (3034, 14), (3035, 14)}
    h["parked_vehicle_1a"] = {(2981, 12), (2981, 13), (2982, 12), (2982, 13), (2983, 12), (2983, 13), (2984, 12), (2984, 13), (2985, 12), (2985, 13)}
    h["snowbank_1a"] = {(2926, 14), (2927, 14), (2928, 14), (2929, 14), (2930, 14), (2931, 14), (2932, 14), (2933, 14), (2934, 14), (2935, 14)}
    h["debris_1a"] = {(2894, 10), (2895, 10)}
    h["cone_cluster_2a"] = {(2843, 13), (2844, 14), (2845, 14)}
    h["parked_vehicle_2a"] = {(2791, 12), (2791, 13), (2792, 12), (2792, 13), (2793, 12), (2793, 13), (2794, 12), (2794, 13), (2795, 12), (2795, 13)}
    h["snowbank_2a"] = {(2736, 14), (2737, 14), (2738, 14), (2739, 14), (2740, 14), (2741, 14), (2742, 14), (2743, 14), (2744, 14), (2745, 14)}
    h["debris_2a"] = {(2704, 10), (2705, 10)}
    h["parked_vehicle_3a"] = {(2651, 12), (2651, 13), (2652, 12), (2652, 13), (2653, 12), (2653, 13), (2654, 12), (2654, 13), (2655, 12), (2655, 13)}
    h["snowbank_3a"] = {(2606, 14), (2607, 14), (2608, 14), (2609, 14), (2610, 14), (2611, 14), (2612, 14), (2613, 14), (2614, 14), (2615, 14)}
    h["cone_cluster_1b"] = {(2533, 13), (2534, 14), (2535, 14)}
    h["parked_vehicle_1b"] = {(2481, 12), (2481, 13), (2482, 12), (2482, 13), (2483, 12), (2483, 13), (2484, 12), (2484, 13), (2485, 12), (2485, 13)}
    h["snowbank_1b"] = {(2426, 14), (2427, 14), (2428, 14), (2429, 14), (2430, 14), (2431, 14), (2432, 14), (2433, 14), (2434, 14), (2435, 14)}
    h["debris_1b"] = {(2394, 10), (2395, 10)}
    h["cone_cluster_2b"] = {(2343, 13), (2344, 14), (2345, 14)}
    h["parked_vehicle_2b"] = {(2291, 12), (2291, 13), (2292, 12), (2292, 13), (2293, 12), (2293, 13), (2294, 12), (2294, 13), (2295, 12), (2295, 13)}
    h["snowbank_2b"] = {(2236, 14), (2237, 14), (2238, 14), (2239, 14), (2240, 14), (2241, 14), (2242, 14), (2243, 14), (2244, 14), (2245, 14)}
    h["debris_2b"] = {(2204, 10), (2205, 10)}
    h["parked_vehicle_3b"] = {(2151, 12), (2151, 13), (2152, 12), (2152, 13), (2153, 12), (2153, 13), (2154, 12), (2154, 13), (2155, 12), (2155, 13)}
    h["snowbank_3b"] = {(2106, 14), (2107, 14), (2108, 14), (2109, 14), (2110, 14), (2111, 14), (2112, 14), (2113, 14), (2114, 14), (2115, 14)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 2760.5, "y_start": 6.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 2821.0}
ONCOMING = {"x_start": 3000.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 3061.0}
CYCLIST = {"x_start": 3025.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 3061.0}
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
