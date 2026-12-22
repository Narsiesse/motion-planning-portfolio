"""Road-leg RETURN tile 4 v2 (1000 m, westbound) core: chained tile, hazards, A*, checker.
Pure stdlib. Tile is a model segment, NOT measured road length.
Return tile 3 nominal end (2065.5,12.5) heading west -> return/next interface (1065.5,12.5). Run only after grading return tile 3.
Overlap 0 m. Full-loop claim gate BLOCKED: 9,987.4 m unchanged.
Cruise 5.0 m/s. Same bars/hazard kinds/actors as prior tiles."""
import heapq
W, H = 2075, 20
START = (2065, 12); GOAL = (1065, 12)
START_XY = (2065.5, 12.5); GOAL_XY = (1065.5, 12.5)
TILE_LENGTH_M = 1000.0
CRUISE_MPS = 5.0
BOUNDARIES = {
    "tile_start": "return3/return4 interface at (2065.5, 12.5) heading west",
    "prev_tile_nominal_end_xy": [2065.5, 12.5],
    "tile_end": "return4/next interface at (1065.5, 12.5) heading west",
    "overlap_with_prev_tile_m": 0.0,
    "overlap_with_yard_m": 0.0,
    "tile_length_m_model_only": TILE_LENGTH_M,
    "cruise_mps": CRUISE_MPS,
    "full_loop_claim_gate": "BLOCKED",
    "graded_full_loop_model_m_unchanged": 9987.4,
}
def hazard_cells():
    h = {}
    h["cone_cluster_1a"] = {(2033, 13), (2034, 14), (2035, 14)}
    h["parked_vehicle_1a"] = {(1981, 12), (1981, 13), (1982, 12), (1982, 13), (1983, 12), (1983, 13), (1984, 12), (1984, 13), (1985, 12), (1985, 13)}
    h["snowbank_1a"] = {(1926, 14), (1927, 14), (1928, 14), (1929, 14), (1930, 14), (1931, 14), (1932, 14), (1933, 14), (1934, 14), (1935, 14)}
    h["debris_1a"] = {(1894, 10), (1895, 10)}
    h["cone_cluster_2a"] = {(1843, 13), (1844, 14), (1845, 14)}
    h["parked_vehicle_2a"] = {(1791, 12), (1791, 13), (1792, 12), (1792, 13), (1793, 12), (1793, 13), (1794, 12), (1794, 13), (1795, 12), (1795, 13)}
    h["snowbank_2a"] = {(1736, 14), (1737, 14), (1738, 14), (1739, 14), (1740, 14), (1741, 14), (1742, 14), (1743, 14), (1744, 14), (1745, 14)}
    h["debris_2a"] = {(1704, 10), (1705, 10)}
    h["parked_vehicle_3a"] = {(1651, 12), (1651, 13), (1652, 12), (1652, 13), (1653, 12), (1653, 13), (1654, 12), (1654, 13), (1655, 12), (1655, 13)}
    h["snowbank_3a"] = {(1606, 14), (1607, 14), (1608, 14), (1609, 14), (1610, 14), (1611, 14), (1612, 14), (1613, 14), (1614, 14), (1615, 14)}
    h["cone_cluster_1b"] = {(1533, 13), (1534, 14), (1535, 14)}
    h["parked_vehicle_1b"] = {(1481, 12), (1481, 13), (1482, 12), (1482, 13), (1483, 12), (1483, 13), (1484, 12), (1484, 13), (1485, 12), (1485, 13)}
    h["snowbank_1b"] = {(1426, 14), (1427, 14), (1428, 14), (1429, 14), (1430, 14), (1431, 14), (1432, 14), (1433, 14), (1434, 14), (1435, 14)}
    h["debris_1b"] = {(1394, 10), (1395, 10)}
    h["cone_cluster_2b"] = {(1343, 13), (1344, 14), (1345, 14)}
    h["parked_vehicle_2b"] = {(1291, 12), (1291, 13), (1292, 12), (1292, 13), (1293, 12), (1293, 13), (1294, 12), (1294, 13), (1295, 12), (1295, 13)}
    h["snowbank_2b"] = {(1236, 14), (1237, 14), (1238, 14), (1239, 14), (1240, 14), (1241, 14), (1242, 14), (1243, 14), (1244, 14), (1245, 14)}
    h["debris_2b"] = {(1204, 10), (1205, 10)}
    h["parked_vehicle_3b"] = {(1151, 12), (1151, 13), (1152, 12), (1152, 13), (1153, 12), (1153, 13), (1154, 12), (1154, 13), (1155, 12), (1155, 13)}
    h["snowbank_3b"] = {(1106, 14), (1107, 14), (1108, 14), (1109, 14), (1110, 14), (1111, 14), (1112, 14), (1113, 14), (1114, 14), (1115, 14)}
    return h
def blocked_cells():
    b = {(x, y) for x in range(W) for y in range(H) if not (7 <= y <= 14)}
    for cells in hazard_cells().values():
        b |= cells
    b.discard(START); b.discard(GOAL)
    return b
BLOCKED = blocked_cells()
PED = {"x": 1760.5, "y_start": 6.5, "y_end": 16.5, "speed_mps": 0.7,
       "trigger_ego_x": 1821.0}
ONCOMING = {"x_start": 2000.5, "y": 8.5, "speed_mps": 5.0,
            "trigger_ego_x": 2061.0}
CYCLIST = {"x_start": 2025.5, "y": 14.8, "speed_mps": 0.9,
           "trigger_ego_x": 2061.0}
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
