"""Road-leg RETURN tile 2 v2 (1000 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Return tile 1 nominal end (4065.5,12.5) heading west -> return/next interface (3065.5,12.5). Run only after grading return tile 1.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 4075, 20
START = (4065, 12); GOAL = (3065, 12)
START_XY = (4065.5, 12.5); GOAL_XY = (3065.5, 12.5)
TILE_LENGTH_M = 1000.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "return1/return2 interface at (4065.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [4065.5, 12.5],
    "tile_end": "return2/next interface at (3065.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
}
def hazard_cells():
    h = {}
    h["cone_cluster_1a"] = {(4033, 13), (4034, 14), (4035, 14)}
    h["parked_vehicle_1a"] = {(3981, 12), (3981, 13), (3982, 12), (3982, 13), (3983, 12), (3983, 13), (3984, 12), (3984, 13), (3985, 12), (3985, 13)}
    h["snowbank_1a"] = {(3926, 14), (3927, 14), (3928, 14), (3929, 14), (3930, 14), (3931, 14), (3932, 14), (3933, 14), (3934, 14), (3935, 14)}
    h["debris_1a"] = {(3894, 10), (3895, 10)}
    h["cone_cluster_2a"] = {(3843, 13), (3844, 14), (3845, 14)}
    h["parked_vehicle_2a"] = {(3791, 12), (3791, 13), (3792, 12), (3792, 13), (3793, 12), (3793, 13), (3794, 12), (3794, 13), (3795, 12), (3795, 13)}
    h["snowbank_2a"] = {(3736, 14), (3737, 14), (3738, 14), (3739, 14), (3740, 14), (3741, 14), (3742, 14), (3743, 14), (3744, 14), (3745, 14)}
    h["debris_2a"] = {(3704, 10), (3705, 10)}
    h["parked_vehicle_3a"] = {(3651, 12), (3651, 13), (3652, 12), (3652, 13), (3653, 12), (3653, 13), (3654, 12), (3654, 13), (3655, 12), (3655, 13)}
    h["snowbank_3a"] = {(3606, 14), (3607, 14), (3608, 14), (3609, 14), (3610, 14), (3611, 14), (3612, 14), (3613, 14), (3614, 14), (3615, 14)}
    h["cone_cluster_1b"] = {(3533, 13), (3534, 14), (3535, 14)}
    h["parked_vehicle_1b"] = {(3481, 12), (3481, 13), (3482, 12), (3482, 13), (3483, 12), (3483, 13), (3484, 12), (3484, 13), (3485, 12), (3485, 13)}
    h["snowbank_1b"] = {(3426, 14), (3427, 14), (3428, 14), (3429, 14), (3430, 14), (3431, 14), (3432, 14), (3433, 14), (3434, 14), (3435, 14)}
    h["debris_1b"] = {(3394, 10), (3395, 10)}
    h["cone_cluster_2b"] = {(3343, 13), (3344, 14), (3345, 14)}
    h["parked_vehicle_2b"] = {(3291, 12), (3291, 13), (3292, 12), (3292, 13), (3293, 12), (3293, 13), (3294, 12), (3294, 13), (3295, 12), (3295, 13)}
    h["snowbank_2b"] = {(3236, 14), (3237, 14), (3238, 14), (3239, 14), (3240, 14), (3241, 14), (3242, 14), (3243, 14), (3244, 14), (3245, 14)}
    h["debris_2b"] = {(3204, 10), (3205, 10)}
    h["parked_vehicle_3b"] = {(3151, 12), (3151, 13), (3152, 12), (3152, 13), (3153, 12), (3153, 13), (3154, 12), (3154, 13), (3155, 12), (3155, 13)}
    h["snowbank_3b"] = {(3106, 14), (3107, 14), (3108, 14), (3109, 14), (3110, 14), (3111, 14), (3112, 14), (3113, 14), (3114, 14), (3115, 14)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 3760.5, "y_start": 6.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 3821.0}
ONCOMING = {"x_start": 4000.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 4061.0}
CYCLIST = {"x_start": 4025.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 4061.0}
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
