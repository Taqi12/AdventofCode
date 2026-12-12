from collections import deque
import heapq
import math
import time

PATH = "input.txt"
INF = 10**15
BROADCAST_TIME_LIMIT = 600   # seconds per region for Part Two


# ============================================================
# Shared parsing
# ============================================================
def parse_regions(path):
    with open(path) as f:
        raw = f.read()
    blocks = [b for b in raw.split("\n\n") if b.strip()]
    regions = []
    for b in blocks:
        lines = [ln for ln in b.splitlines() if ln.strip()]
        # pad to rectangular
        R = len(lines)
        C = max(len(ln) for ln in lines)
        grid = [list(ln.ljust(C, '#')) for ln in lines]
        regions.append(grid)
    return regions


DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # U, D, L, R


# ============================================================
# PART ONE — min-cost assignment (Hungarian on BFS distances)
# ============================================================
def bfs_from(grid, start):
    R, C = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#' and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append((nr, nc))
    return dist


def hungarian(cost):
    n = len(cost)
    if n == 0:
        return 0
    m = len(cost[0])
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    return -v[0]


def solve_part_one_region(grid):
    R, C = len(grid), len(grid[0])
    robots, shelters = [], []
    for r in range(R):
        for c in range(C):
            if grid[r][c] == '@':
                robots.append((r, c))
            elif grid[r][c] == 'S':
                shelters.append((r, c))

    k, m = len(robots), len(shelters)
    if k == 0:
        return 0
    if k != m:
        raise ValueError(f"Region has {k} robots but {m} shelters — not a bijection")

    shelter_dists = [bfs_from(grid, s) for s in shelters]
    cost = [[shelter_dists[j].get(robots[i], INF) for j in range(m)] for i in range(k)]

    total = hungarian(cost)
    if total >= INF:
        raise ValueError("Some robot has no reachable shelter")
    return total


# ============================================================
# PART TWO — broadcast mode A* over joint robot configurations
# ============================================================
def solve_part_two_region(grid, time_limit=BROADCAST_TIME_LIMIT, verbose=True):
    R, C = len(grid), len(grid[0])

    cell_id = {}
    cells = []
    for r in range(R):
        for c in range(C):
            if grid[r][c] != '#':
                cell_id[(r, c)] = len(cells)
                cells.append((r, c))

    N = len(cells)
    move = [[0] * 4 for _ in range(N)]
    for i, (r, c) in enumerate(cells):
        for d, (dr, dc) in enumerate(DIRS):
            move[i][d] = cell_id.get((r + dr, c + dc), i)   # wall/edge → stay put

    robots, shelters = [], []
    for r in range(R):
        for c in range(C):
            if grid[r][c] == '@':
                robots.append(cell_id[(r, c)])
            elif grid[r][c] == 'S':
                shelters.append(cell_id[(r, c)])

    if not robots:
        return 0
    if len(robots) > len(shelters):
        raise ValueError(f"{len(robots)} robots > {len(shelters)} shelters")

    shelter_set = set(shelters)

    # BFS from every shelter → per-cell min distance to any shelter (admissible heuristic)
    dist_from_shelters = []
    for s in shelters:
        d = [INF] * N
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in move[u]:
                if v != u and d[v] == INF:
                    d[v] = d[u] + 1
                    q.append(v)
        dist_from_shelters.append(d)

    min_dist = [min(dist_from_shelters[j][i] for j in range(len(shelters)))
                for i in range(N)]

    start = tuple(sorted(robots))

    def is_goal(state):
        if len(set(state)) != len(state):
            return False
        return all(p in shelter_set for p in state)

    if is_goal(start):
        return 0

    def heuristic(state):
        h = 0
        for p in state:
            mp = min_dist[p]
            if mp >= INF:
                return INF
            if mp > h:
                h = mp
        return h

    h0 = heuristic(start)
    if h0 >= INF:
        return -1

    counter = 0
    pq = [(h0, 0, 0, start)]            # (f, -g for tie-break, counter, state)
    best_g = {start: 0}
    expanded = 0
    start_time = time.time()

    while pq:
        f, neg_g, _, state = heapq.heappop(pq)
        g = -neg_g
        if g > best_g.get(state, INF):
            continue
        expanded += 1

        if verbose and expanded % 200000 == 0:
            elapsed = time.time() - start_time
            print(f"    expanded {expanded}, depth {g}, pq {len(pq)}, {elapsed:.0f}s", flush=True)
            if elapsed > time_limit:
                raise TimeoutError(f"Part Two region timeout after {expanded} states")

        if is_goal(state):
            return g

        for d in range(4):
            new_pos = tuple(sorted(move[p][d] for p in state))
            if len(set(new_pos)) != len(new_pos):        # overlap → permanent dead-end
                continue
            ng = g + 1
            if new_pos in best_g and best_g[new_pos] <= ng:
                continue
            best_g[new_pos] = ng
            counter += 1
            nh = heuristic(new_pos)
            if nh >= INF:
                continue
            heapq.heappush(pq, (ng + nh, -ng, counter, new_pos))

    return -1


# ============================================================
# Driver
# ============================================================
def main():
    regions = parse_regions(PATH)
    print(f"Parsed {len(regions)} regions\n")

    part1, part2 = [], []

    for i, grid in enumerate(regions):
        n_robots = sum(row.count('@') for row in grid)
        n_shelters = sum(row.count('S') for row in grid)
        print(f"Region {i+1}: {n_robots} robots, {n_shelters} shelters")

        # ---- Part One ----
        try:
            t0 = time.time()
            a1 = solve_part_one_region(grid)
            print(f"  Part One: {a1}   ({time.time()-t0:.2f}s)")
            part1.append(a1)
        except Exception as e:
            print(f"  Part One ERROR: {type(e).__name__}: {e}")
            part1.append(None)

        # ---- Part Two ----
        try:
            t0 = time.time()
            a2 = solve_part_two_region(grid)
            print(f"  Part Two: {a2}   ({time.time()-t0:.2f}s)")
            part2.append(a2)
        except TimeoutError as e:
            print(f"  Part Two TIMEOUT: {e}")
            part2.append(None)
        except Exception as e:
            print(f"  Part Two ERROR: {type(e).__name__}: {e}")
            part2.append(None)
        print()

    print("=" * 60)
    if all(x is not None for x in part1):
        print(f"Part One product: {math.prod(part1)}")
    else:
        print(f"Part One: not all regions solved → {part1}")

    if all(x is not None for x in part2):
        print(f"Part Two product: {math.prod(part2)}")
    else:
        print(f"Part Two: not all regions solved → {part2}")


if __name__ == "__main__":
    main()

