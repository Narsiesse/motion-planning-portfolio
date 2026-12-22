"""Road-leg RETURN FINAL short tile (60 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Return tile 5 nominal end (65.5,12.5) heading west -> yard re-entry interface (5.5,12.5), exactly 4.0 m north of yard gate-exit interface (5.5,8.5); yard re-entry manoeuvre DECLARED, not driven or claimed. Run only after grading return tile 5. This closes the driven road chain: 5060.0 m out + 5060.0 m back, model only.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 75, 20
START = (65, 12); GOAL = (5, 12)
START_XY = (65.5, 12.5); GOAL_XY = (5.5, 12.5)
TILE_LENGTH_M = 60.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "return5/returnfinal interface at (65.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [65.5, 12.5],
    "tile_end": "yard re-entry interface at (5.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
    "yard_gate_exit_xy": [5.5, 8.5],
    "yard_reentry_gap_m_declared_not_driven": 4.0,
    "driven_road_chain_m_model_only": 10120.0,
}
def hazard_cells():
    h = {}
    h["cone_cluster"] = {(48, 13), (49, 14), (50, 14)}
    h["parked_vehicle"] = {(20, 12), (20, 13), (21, 12), (21, 13), (22, 12), (22, 13), (23, 12), (23, 13), (24, 12), (24, 13)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 35.5, "y_start": 10.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 60.0}
ONCOMING = {"x_start": 10.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 60.0}
CYCLIST = {"x_start": 55.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 64.0}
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
