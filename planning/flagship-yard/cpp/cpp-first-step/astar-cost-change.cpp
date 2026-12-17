// Days 19-23, the C++ port - FIRST C++ STEP.
// The same planner as days19-23-cost-change.ipynb
// (Python), in a new language. Nothing about the
// logic changed: same yard, same road, same prices,
// same A*. The test of a port is that the numbers
// come out IDENTICAL - and they are checked below
// against the Python's own totals, including the
// grass-5 run he did himself (15 steps, cost 208).
//
// Credit, carried over from the Python file:
// A* from Sebastian Lague's A* series (Episodes
// 1-2); the weights idea from Episode 6 - the new
// cost of a step = g + GetDistance + the ground
// price of the cell you step onto. This is our own
// small grid version, built on the Days 4-7 planner.
//
// How to build and run (Mac terminal, in this
// folder):
//   clang++ -std=c++17 -O2 astar-cost-change.cpp
//   ./a.out
// (g++ instead of clang++ works the same.)

#include <algorithm>
#include <cmath>
#include <iostream>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>

const int YARD_WIDTH = 20;
const int YARD_HEIGHT = 12;
const std::pair<int, int> START = {2, 2};
const std::pair<int, int> GOAL = {17, 9};

// Takes in: nothing. Does: lists the road cells -
// the L-shaped road: east along row 2, then north
// up column 17 to the goal.
// Produces: a set of (x, y) road cells.
bool is_road(int x, int y) {
    if (y == 2 && x >= 2 && x <= 17) return true;
    if (x == 17 && y >= 2 && y <= 9) return true;
    return false;
}

// Takes in: the price of one grass cell.
// Does: builds a price list for the whole yard -
// road cells cost 0 extra, every other cell costs
// the grass price.
// Produces: penalty[y][x], the extra cost of
// stepping onto that cell.
std::vector<std::vector<int>> build_penalty(
        int grass_price) {
    std::vector<std::vector<int>> penalty(
        YARD_HEIGHT, std::vector<int>(YARD_WIDTH));
    for (int y = 0; y < YARD_HEIGHT; y++) {
        for (int x = 0; x < YARD_WIDTH; x++) {
            penalty[y][x] =
                is_road(x, y) ? 0 : grass_price;
        }
    }
    return penalty;
}

// Takes in: two cells. Does: counts the price
// between them using as many diagonal steps as it
// can (14 each), then straight steps for what is
// left (10 each). Produces: that price.
// From Lague's Episode 6 - 10 is one straight
// step, 14 is one diagonal step.
int get_distance(std::pair<int, int> a,
                 std::pair<int, int> b) {
    int dx = std::abs(a.first - b.first);
    int dy = std::abs(a.second - b.second);
    if (dx > dy) return 14 * dy + 10 * (dx - dy);
    return 14 * dx + 10 * (dy - dx);
}

// Takes in: the price list, a start cell, a goal
// cell. Does: searches the waiting list
// lowest-total-guess first until it checks the
// goal - the same A* as the Python, with eight
// moves and the ground price added to every step.
// Produces: (path, total cost); an empty path if
// no path exists.
std::pair<std::vector<std::pair<int, int>>, int>
astar_cost(
    const std::vector<std::vector<int>> &penalty,
    std::pair<int, int> start,
    std::pair<int, int> goal) {
    const int INF = 1e9;
    // Diagonals first, same order as the Python:
    // among equal-cost routes the planner then
    // takes the diagonal shortcut.
    const int moves[8][2] = {{1, 1}, {1, 0}, {0, 1},
                             {-1, 1}, {1, -1},
                             {-1, 0}, {0, -1},
                             {-1, -1}};
    int g_score[YARD_HEIGHT][YARD_WIDTH];
    std::pair<int, int> came_from[YARD_HEIGHT]
                                 [YARD_WIDTH];
    bool closed[YARD_HEIGHT][YARD_WIDTH] = {};
    for (int y = 0; y < YARD_HEIGHT; y++)
        for (int x = 0; x < YARD_WIDTH; x++) {
            g_score[y][x] = INF;
            came_from[y][x] = {-1, -1};
        }
    // The waiting list: (f, tie-breaker, x, y),
    // smallest f first, as in the Python heap.
    using Node = std::tuple<int, int, int, int>;
    std::priority_queue<Node, std::vector<Node>,
                        std::greater<Node>> open;
    g_score[start.second][start.first] = 0;
    int counter = 0;
    open.push({get_distance(start, goal), counter,
               start.first, start.second});
    while (!open.empty()) {
        auto [f, tie, cx, cy] = open.top();
        open.pop();
        if (closed[cy][cx]) continue;
        closed[cy][cx] = true;
        std::pair<int, int> current = {cx, cy};
        if (current == goal) {
            std::vector<std::pair<int, int>> path;
            std::pair<int, int> cell = goal;
            while (cell.first != -1) {
                path.push_back(cell);
                cell = came_from[cell.second]
                                 [cell.first];
            }
            std::reverse(path.begin(), path.end());
            return {path,
                    g_score[goal.second][goal.first]};
        }
        for (auto &m : moves) {
            int nx = cx + m[0];
            int ny = cy + m[1];
            if (nx < 0 || nx >= YARD_WIDTH) continue;
            if (ny < 0 || ny >= YARD_HEIGHT) continue;
            int step = get_distance(current,
                                    {nx, ny});
            int new_g = g_score[cy][cx] + step
                        + penalty[ny][nx];
            if (new_g < g_score[ny][nx]) {
                g_score[ny][nx] = new_g;
                came_from[ny][nx] = current;
                counter += 1;
                int nf = new_g
                    + get_distance({nx, ny}, goal);
                open.push({nf, counter, nx, ny});
            }
        }
    }
    return {{}, -1};  // Waiting list ran out.
}

// Takes in: a path and a price list. Does: adds up
// the price of every step again, from scratch -
// the independent re-price, the checker habit.
// Produces: the total cost.
int price_path(
    const std::vector<std::pair<int, int>> &path,
    const std::vector<std::vector<int>> &penalty) {
    int total = 0;
    for (size_t i = 1; i < path.size(); i++) {
        total += get_distance(path[i - 1], path[i])
            + penalty[path[i].second][path[i].first];
    }
    return total;
}

int main() {
    std::cout << "GetDistance check: 3 across, 1 up = "
              << get_distance({0, 0}, {3, 1})
              << " (expect 34)\n";
    std::cout << "GetDistance check: 2 across, 2 up = "
              << get_distance({0, 0}, {2, 2})
              << " (expect 28)\n";
    struct Case { int grass; int steps; int cost; };
    // The Python's own totals: grass 0 and 10 from
    // the notebook; grass 5 from his own Colab run
    // (Nov 13 - 15 steps, cost 208, checker PASS).
    const Case cases[3] = {{0, 15, 178},
                           {5, 15, 208},
                           {10, 21, 214}};
    for (const Case &c : cases) {
        auto penalty = build_penalty(c.grass);
        auto [path, cost] =
            astar_cost(penalty, START, GOAL);
        int repriced = price_path(path, penalty);
        int steps = (int)path.size() - 1;
        std::cout << "Grass " << c.grass << ": "
                  << steps << " steps, cost " << cost
                  << " (re-priced " << repriced << ")"
                  << " - Python said " << c.steps
                  << " steps, cost " << c.cost
                  << ": "
                  << ((steps == c.steps
                       && cost == c.cost
                       && repriced == cost)
                          ? "MATCH"
                          : "MISMATCH!")
                  << "\n";
        std::cout << "  route:";
        for (auto &cell : path) {
            std::cout << " (" << cell.first << ","
                      << cell.second << ")";
        }
        std::cout << "\n";
    }
    return 0;
}
