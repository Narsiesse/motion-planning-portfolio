"""Road-leg RETURN tile 1 v2 (1000 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Turnaround interface (5065.5,12.5) heading west, exactly 4.0 m north of outbound terminus (5065.5,8.5); turnaround manoeuvre DECLARED, not driven or claimed. -> return/next interface (4065.5,12.5).
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 5075, 20
START = (5065, 12); GOAL = (4065, 12)
START_XY = (5065.5, 12.5); GOAL_XY = (4065.5, 12.5)
TILE_LENGTH_M = 1000.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "turnaround interface at (5065.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [5065.5, 8.5],
    "tile_end": "return1/return2 interface at (4065.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
    "return_start_xy": [5065.5, 12.5],
    "turnaround_gap_m_declared_not_driven": 4.0,
}
def hazard_cells():
    h = {}
    h["cone_cluster_1a"] = {(5033, 13), (5034, 14), (5035, 14)}
    h["parked_vehicle_1a"] = {(4981, 12), (4981, 13), (4982, 12), (4982, 13), (4983, 12), (4983, 13), (4984, 12), (4984, 13), (4985, 12), (4985, 13)}
    h["snowbank_1a"] = {(4926, 14), (4927, 14), (4928, 14), (4929, 14), (4930, 14), (4931, 14), (4932, 14), (4933, 14), (4934, 14), (4935, 14)}
    h["debris_1a"] = {(4894, 10), (4895, 10)}
    h["cone_cluster_2a"] = {(4843, 13), (4844, 14), (4845, 14)}
    h["parked_vehicle_2a"] = {(4791, 12), (4791, 13), (4792, 12), (4792, 13), (4793, 12), (4793, 13), (4794, 12), (4794, 13), (4795, 12), (4795, 13)}
    h["snowbank_2a"] = {(4736, 14), (4737, 14), (4738, 14), (4739, 14), (4740, 14), (4741, 14), (4742, 14), (4743, 14), (4744, 14), (4745, 14)}
    h["debris_2a"] = {(4704, 10), (4705, 10)}
    h["parked_vehicle_3a"] = {(4651, 12), (4651, 13), (4652, 12), (4652, 13), (4653, 12), (4653, 13), (4654, 12), (4654, 13), (4655, 12), (4655, 13)}
    h["snowbank_3a"] = {(4606, 14), (4607, 14), (4608, 14), (4609, 14), (4610, 14), (4611, 14), (4612, 14), (4613, 14), (4614, 14), (4615, 14)}
    h["cone_cluster_1b"] = {(4533, 13), (4534, 14), (4535, 14)}
    h["parked_vehicle_1b"] = {(4481, 12), (4481, 13), (4482, 12), (4482, 13), (4483, 12), (4483, 13), (4484, 12), (4484, 13), (4485, 12), (4485, 13)}
    h["snowbank_1b"] = {(4426, 14), (4427, 14), (4428, 14), (4429, 14), (4430, 14), (4431, 14), (4432, 14), (4433, 14), (4434, 14), (4435, 14)}
    h["debris_1b"] = {(4394, 10), (4395, 10)}
    h["cone_cluster_2b"] = {(4343, 13), (4344, 14), (4345, 14)}
    h["parked_vehicle_2b"] = {(4291, 12), (4291, 13), (4292, 12), (4292, 13), (4293, 12), (4293, 13), (4294, 12), (4294, 13), (4295, 12), (4295, 13)}
    h["snowbank_2b"] = {(4236, 14), (4237, 14), (4238, 14), (4239, 14), (4240, 14), (4241, 14), (4242, 14), (4243, 14), (4244, 14), (4245, 14)}
    h["debris_2b"] = {(4204, 10), (4205, 10)}
    h["parked_vehicle_3b"] = {(4151, 12), (4151, 13), (4152, 12), (4152, 13), (4153, 12), (4153, 13), (4154, 12), (4154, 13), (4155, 12), (4155, 13)}
    h["snowbank_3b"] = {(4106, 14), (4107, 14), (4108, 14), (4109, 14), (4110, 14), (4111, 14), (4112, 14), (4113, 14), (4114, 14), (4115, 14)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 4760.5, "y_start": 6.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 4821.0}
ONCOMING = {"x_start": 5000.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 5061.0}
CYCLIST = {"x_start": 5025.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 5061.0}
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
