"""Road-leg RETURN tile 5 v2 (1000 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Return tile 4 nominal end (1065.5,12.5) heading west -> return/next interface (65.5,12.5). Run only after grading return tile 4.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 1075, 20
START = (1065, 12); GOAL = (65, 12)
START_XY = (1065.5, 12.5); GOAL_XY = (65.5, 12.5)
TILE_LENGTH_M = 1000.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "return4/return5 interface at (1065.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [1065.5, 12.5],
    "tile_end": "return5/next interface at (65.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
}
def hazard_cells():
    h = {}
    h["cone_cluster_1a"] = {(1033, 13), (1034, 14), (1035, 14)}
    h["parked_vehicle_1a"] = {(981, 12), (981, 13), (982, 12), (982, 13), (983, 12), (983, 13), (984, 12), (984, 13), (985, 12), (985, 13)}
    h["snowbank_1a"] = {(926, 14), (927, 14), (928, 14), (929, 14), (930, 14), (931, 14), (932, 14), (933, 14), (934, 14), (935, 14)}
    h["debris_1a"] = {(894, 10), (895, 10)}
    h["cone_cluster_2a"] = {(843, 13), (844, 14), (845, 14)}
    h["parked_vehicle_2a"] = {(791, 12), (791, 13), (792, 12), (792, 13), (793, 12), (793, 13), (794, 12), (794, 13), (795, 12), (795, 13)}
    h["snowbank_2a"] = {(736, 14), (737, 14), (738, 14), (739, 14), (740, 14), (741, 14), (742, 14), (743, 14), (744, 14), (745, 14)}
    h["debris_2a"] = {(704, 10), (705, 10)}
    h["parked_vehicle_3a"] = {(651, 12), (651, 13), (652, 12), (652, 13), (653, 12), (653, 13), (654, 12), (654, 13), (655, 12), (655, 13)}
    h["snowbank_3a"] = {(606, 14), (607, 14), (608, 14), (609, 14), (610, 14), (611, 14), (612, 14), (613, 14), (614, 14), (615, 14)}
    h["cone_cluster_1b"] = {(533, 13), (534, 14), (535, 14)}
    h["parked_vehicle_1b"] = {(481, 12), (481, 13), (482, 12), (482, 13), (483, 12), (483, 13), (484, 12), (484, 13), (485, 12), (485, 13)}
    h["snowbank_1b"] = {(426, 14), (427, 14), (428, 14), (429, 14), (430, 14), (431, 14), (432, 14), (433, 14), (434, 14), (435, 14)}
    h["debris_1b"] = {(394, 10), (395, 10)}
    h["cone_cluster_2b"] = {(343, 13), (344, 14), (345, 14)}
    h["parked_vehicle_2b"] = {(291, 12), (291, 13), (292, 12), (292, 13), (293, 12), (293, 13), (294, 12), (294, 13), (295, 12), (295, 13)}
    h["snowbank_2b"] = {(236, 14), (237, 14), (238, 14), (239, 14), (240, 14), (241, 14), (242, 14), (243, 14), (244, 14), (245, 14)}
    h["debris_2b"] = {(204, 10), (205, 10)}
    h["parked_vehicle_3b"] = {(151, 12), (151, 13), (152, 12), (152, 13), (153, 12), (153, 13), (154, 12), (154, 13), (155, 12), (155, 13)}
    h["snowbank_3b"] = {(106, 14), (107, 14), (108, 14), (109, 14), (110, 14), (111, 14), (112, 14), (113, 14), (114, 14), (115, 14)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 760.5, "y_start": 6.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 821.0}
ONCOMING = {"x_start": 1000.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 1061.0}
CYCLIST = {"x_start": 1025.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 1061.0}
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
