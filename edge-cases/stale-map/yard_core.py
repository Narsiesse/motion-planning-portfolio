"""Shared yard core, extracted Dec 18 2026 from checker-on-turn.py
(frobisher-layers) - same yard model, constants, A*. Pure stdlib.
Credit: original planner/checker work in that file; this is a
trimmed copy for post-ship builds, behaviour unchanged for
paved/blocked/astar."""
import heapq, math
YARD_WIDTH=226; YARD_HEIGHT=83
START=(10,35); STOP=(63,35); B7=(63,1)
def paved_cells():
    paved=set()
    for x in range(0,226):
        for y in (34,35,36,37): paved.add((x,y))
    for x in range(79,226):
        for y in range(38,42): paved.add((x,y))
    for x in range(60,68):
        for y in (38,39): paved.add((x,y))
    for x in range(1,226):
        for y in range(18,34): paved.add((x,y))
    for x in range(1,226):
        for y in range(2,21): paved.add((x,y))
    for x in range(1,33):
        for y in range(2,42): paved.add((x,y))
    return paved
def building_cells():
    b=set()
    for x in range(32,226):
        for y in (0,1):
            if (x,y)!=B7: b.add((x,y))
    return b
def trailer_cells():
    cells=set()
    for c in (55,59,67,71):
        for x in (c-1,c,c+1):
            for y in (0,1): cells.add((x,y))
    return cells
def pc_parked():
    cells=set()
    for x in range(66,88):
        for y in (30,31,32): cells.add((x,y))
    return cells
def fence_cells():
    fence=set()
    for y in range(0,34): fence.add((0,y))
    for y in range(38,83): fence.add((0,y))
    for x in range(0,226): fence.add((x,82))
    return fence
def blocked_cells(pc_cells=None):
    if pc_cells is None: pc_cells=pc_parked()
    paved=paved_cells(); blocked=set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x,y) not in paved: blocked.add((x,y))
    blocked|=building_cells(); blocked|=trailer_cells()
    blocked|=pc_cells; blocked|=fence_cells()
    blocked.discard(B7)
    return blocked
BLOCKED=blocked_cells()
def get_distance(a,b):
    dx=abs(a[0]-b[0]); dy=abs(a[1]-b[1])
    return 14*dy+10*(dx-dy) if dx>dy else 14*dx+10*(dy-dx)
def astar(blocked,start,goal):
    moves=[(1,1),(1,0),(0,1),(-1,1),(1,-1),(-1,0),(0,-1),(-1,-1)]
    open_list=[(get_distance(start,goal),0,start)]; counter=0
    came_from={start:None}; g={start:0}; closed=set(); expanded=0
    while open_list:
        f,_,cur=heapq.heappop(open_list)
        if cur in closed: continue
        closed.add(cur); expanded+=1
        if cur==goal:
            path=[]
            while cur is not None:
                path.append(cur); cur=came_from[cur]
            path.reverse(); return path,g[goal],expanded
        for dx,dy in moves:
            nxt=(cur[0]+dx,cur[1]+dy)
            if not(0<=nxt[0]<YARD_WIDTH and 0<=nxt[1]<YARD_HEIGHT): continue
            if nxt in blocked: continue
            if dx and dy and ((cur[0]+dx,cur[1]) in blocked or (cur[0],cur[1]+dy) in blocked):
                continue  # no diagonal corner-cutting past blocked cells (audit fix Dec 18)
            ng=g[cur]+get_distance(cur,nxt)
            if nxt not in g or ng<g[nxt]:
                g[nxt]=ng; came_from[nxt]=cur; counter+=1
                heapq.heappush(open_list,(ng+get_distance(nxt,goal),counter,nxt))
    return None,None,expanded
def check_path(blocked,path,start,goal):
    """Independent checker: endpoints, adjacency, no blocked cell,
    recomputed cost. Returns (ok, reasons, cost)."""
    reasons=[]
    if not path: return False,["no path"],None
    if path[0]!=start: reasons.append(f"start {path[0]} != {start}")
    if path[-1]!=goal: reasons.append(f"goal {path[-1]} != {goal}")
    cost=0
    for i,c in enumerate(path):
        if c in blocked: reasons.append(f"blocked cell {c} at step {i}")
        if i:
            d=max(abs(c[0]-path[i-1][0]),abs(c[1]-path[i-1][1]))
            if d!=1: reasons.append(f"non-adjacent step {i}")
            cost+=14 if (c[0]!=path[i-1][0] and c[1]!=path[i-1][1]) else 10  # independent of planner heuristic
    return (not reasons),reasons,cost
