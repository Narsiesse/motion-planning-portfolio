// C++ port of yard_core.py A* (gate -> B7), Dec 20, 2026.
// Same yard model, blocked cells, move order, corner-cut rule,
// octile 10/14 costs, and heap tie-breaking (f, insertion counter)
// as the Python twin, so cost/path/expanded should match exactly.
// Timing: first query cold, then steady median/p95/max over 100,
// measured in-process. Output: one JSON object on stdout.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <queue>
#include <set>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

static const int W = 226, H = 83;
static const std::pair<int,int> START{10,35}, B7{63,1};

static std::set<std::pair<int,int>> blocked_cells() {
    std::set<std::pair<int,int>> paved;
    for (int x=0;x<226;x++) for (int y:{34,35,36,37}) paved.insert({x,y});
    for (int x=79;x<226;x++) for (int y=38;y<42;y++) paved.insert({x,y});
    for (int x=60;x<68;x++) for (int y:{38,39}) paved.insert({x,y});
    for (int x=1;x<226;x++) for (int y=18;y<34;y++) paved.insert({x,y});
    for (int x=1;x<226;x++) for (int y=2;y<21;y++) paved.insert({x,y});
    for (int x=1;x<33;x++) for (int y=2;y<42;y++) paved.insert({x,y});
    std::set<std::pair<int,int>> blocked;
    for (int y=0;y<H;y++) for (int x=0;x<W;x++)
        if (!paved.count({x,y})) blocked.insert({x,y});
    for (int x=32;x<226;x++) for (int y:{0,1})
        if (std::make_pair(x,y)!=B7) blocked.insert({x,y});
    for (int c:{55,59,67,71}) for (int x=c-1;x<=c+1;x++)
        for (int y:{0,1}) blocked.insert({x,y});
    for (int x=66;x<88;x++) for (int y:{30,31,32}) blocked.insert({x,y});
    for (int y=0;y<34;y++) blocked.insert({0,y});
    for (int y=38;y<83;y++) blocked.insert({0,y});
    for (int x=0;x<226;x++) blocked.insert({x,82});
    blocked.erase(B7);
    return blocked;
}

static int dist10_14(std::pair<int,int> a, std::pair<int,int> b) {
    int dx=std::abs(a.first-b.first), dy=std::abs(a.second-b.second);
    return dx>dy ? 14*dy+10*(dx-dy) : 14*dx+10*(dy-dx);
}

struct Result {
    std::vector<std::pair<int,int>> path;
    int cost=-1, expanded=0;
};

static Result astar(const std::set<std::pair<int,int>>& blocked,
                    std::pair<int,int> start, std::pair<int,int> goal) {
    static const int moves[8][2]={{1,1},{1,0},{0,1},{-1,1},{1,-1},{-1,0},{0,-1},{-1,-1}};
    using Node=std::tuple<int,long long,int,int>;  // f, counter, x, y
    std::priority_queue<Node,std::vector<Node>,std::greater<Node>> open;
    long long counter=0;
    std::unordered_map<long long,std::pair<int,int>> came;
    std::unordered_map<long long,int> g;
    std::set<std::pair<int,int>> closed;
    auto key=[](std::pair<int,int> p){ return (long long)p.first*1000+p.second; };
    open.push({dist10_14(start,goal),0,start.first,start.second});
    g[key(start)]=0;
    Result r;
    while (!open.empty()) {
        auto [f,cnt,cx,cy]=open.top(); open.pop();
        std::pair<int,int> cur{cx,cy};
        if (closed.count(cur)) continue;
        closed.insert(cur); r.expanded++;
        if (cur==goal) {
            r.cost=g[key(goal)];
            auto c=cur; r.path.push_back(c);
            while (came.count(key(c))) { c=came[key(c)]; r.path.push_back(c); }
            std::reverse(r.path.begin(),r.path.end());
            return r;
        }
        for (auto& m: moves) {
            int dx=m[0], dy=m[1];
            std::pair<int,int> nxt{cx+dx,cy+dy};
            if (nxt.first<0||nxt.first>=W||nxt.second<0||nxt.second>=H) continue;
            if (blocked.count(nxt)) continue;
            if (dx&&dy&&(blocked.count({cx+dx,cy})||blocked.count({cx,cy+dy}))) continue;
            int ng=g[key(cur)]+dist10_14(cur,nxt);
            if (!g.count(key(nxt))||ng<g[key(nxt)]) {
                g[key(nxt)]=ng; came[key(nxt)]=cur; counter++;
                open.push({ng+dist10_14(nxt,goal),counter,nxt.first,nxt.second});
            }
        }
    }
    return r;
}

int main() {
    auto blocked=blocked_cells();
    using clk=std::chrono::steady_clock;
    auto t0=clk::now();
    Result first=astar(blocked,START,B7);
    auto t1=clk::now();
    double first_ms=std::chrono::duration<double,std::milli>(t1-t0).count();
    std::vector<double> times;
    for (int i=0;i<100;i++) {
        auto a=clk::now(); Result r=astar(blocked,START,B7); auto b=clk::now();
        (void)r;
        times.push_back(std::chrono::duration<double,std::milli>(b-a).count());
    }
    std::sort(times.begin(),times.end());
    double median=times[50], p95=times[94], mx=times[99];
    std::printf("{\"path_cells\": %zu, \"cost\": %d, \"expanded\": %d, "
                "\"first_query_ms\": %.3f, \"steady_median_ms\": %.3f, "
                "\"steady_p95_ms\": %.3f, \"steady_max_ms\": %.3f, \"path\": [",
                first.path.size(), first.cost, first.expanded,
                first_ms, median, p95, mx);
    for (size_t i=0;i<first.path.size();i++)
        std::printf("%s[%d,%d]", i?",":"", first.path[i].first, first.path[i].second);
    std::printf("]}\n");
    return first.cost>=0?0:1;
}
