import re
import numpy as np
from collections import deque
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

PATH = "input.txt"
EXPANSIONS = 8                 # recursive expansions from the puzzle
WINDOWS = [0, 1, 2, 3, 4]      # how many extra openings per side (each side of centre) to keep

SIDES = ["N", "E", "S", "W"]
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def parse_rooms(text):
    text = text.replace("\r", "")
    rooms = {}
    pat = re.compile(r'Room\s+"(.)":\s*\n+((?:[^\s"]+\n)+)\s*\n+((?:[#.]+\n?)+)')
    for m in pat.finditer(text + "\n"):
        rooms[m.group(1)] = (m.group(2).split(), m.group(3).split())
    return rooms


def openings(mun):
    K = len(mun)
    ports = []
    for c in range(K):
        if mun[0][c] == ".": ports.append(("N", c))
        if mun[K - 1][c] == ".": ports.append(("S", c))
    for r in range(K):
        if mun[r][0] == ".": ports.append(("W", r))
        if mun[r][K - 1] == ".": ports.append(("E", r))
    return ports


def cell_of(port, K):
    s, p = port
    return {"N": (0, p), "S": (K - 1, p), "W": (p, 0), "E": (p, K - 1)}[s]


def bfs(mun, start):
    K = len(mun)
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < K and 0 <= nc < K and mun[nr][nc] == "." and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return dist


def solve(text, expansions=8, w=2):
    rooms = parse_rooms(text)
    K = len(next(iter(rooms.values()))[1])
    names = list(rooms)

    # Level 0: mundane rooms. Ports = their openings.
    ports = sorted(openings(rooms[names[0]][1]))
    for n in names:
        assert sorted(openings(rooms[n][1])) == ports, "rooms must share opening positions"
    P = len(ports)
    D = {}
    for n in names:
        mun = rooms[n][1]
        M = np.full((P, P), np.inf)
        for i, a in enumerate(ports):
            d = bfs(mun, cell_of(a, K))
            for j, b in enumerate(ports):
                M[i, j] = d.get(cell_of(b, K), np.inf)
        D[n] = M
    span = K
    opp = {"N": "S", "S": "N", "E": "W", "W": "E"}

    # One lift = one level of recursive expansion (the first lift gives the
    # "zero expansions" map from the puzzle text, so we need expansions + 1 lifts).
    for _ in range(expansions + 1):
        P = len(ports)
        idx = {p: i for i, p in enumerate(ports)}
        pairs = {s: [(idx[(s, p)], idx[(opp[s], p)])
                     for (s2, p) in ports if s2 == s and (opp[s], p) in idx] for s in SIDES}
        new_span = K * span
        mid = (new_span - 1) / 2
        outer = []
        for c in range(K):
            for (s, p) in ports:
                if s == "N": outer.append(("N", c * span + p, 0, c, idx[(s, p)]))
                if s == "S": outer.append(("S", c * span + p, K - 1, c, idx[(s, p)]))
        for r in range(K):
            for (s, p) in ports:
                if s == "W": outer.append(("W", r * span + p, r, 0, idx[(s, p)]))
                if s == "E": outer.append(("E", r * span + p, r, K - 1, idx[(s, p)]))
        outer = [o for o in outer if abs(o[1] - mid) <= w * K]   # keep openings near the centre
        outer.sort(key=lambda o: (o[0], o[1]))
        new_ports = [(o[0], o[1]) for o in outer]
        outer_nodes = np.array([(o[2] * K + o[3]) * P + o[4] for o in outer])

        newD = {}
        nodes = K * K * P
        for n in names:
            rec = rooms[n][0]
            rows, cols, vals = [], [], []
            for r in range(K):
                for c in range(K):
                    Y = D[rec[r][c]]
                    base = (r * K + c) * P
                    ii, jj = np.nonzero(np.isfinite(Y) & (Y > 0))
                    rows.append(base + ii); cols.append(base + jj); vals.append(Y[ii, jj])
                    for s, (dr, dc) in zip(SIDES, MOVES):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < K and 0 <= nc < K and pairs[s]:
                            nb = (nr * K + nc) * P
                            a = np.array([x for x, _ in pairs[s]])
                            b = np.array([y for _, y in pairs[s]])
                            rows.append(base + a); cols.append(nb + b); vals.append(np.ones(len(a)))
            G = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                           shape=(nodes, nodes))
            dist = dijkstra(G, directed=True, indices=outer_nodes)
            newD[n] = dist[:, outer_nodes]
        D, ports, span = newD, new_ports, new_span

    M = D["T"]
    Ws = [i for i, p in enumerate(ports) if p[0] == "W"]
    Es = [i for i, p in enumerate(ports) if p[0] == "E"]
    return int(min(M[i, j] for i in Ws for j in Es))


if __name__ == "__main__":
    import time
    text = open(PATH).read()
    for w in WINDOWS:
        t = time.time()
        print(f"window {w}: {solve(text, EXPANSIONS, w)}   ({time.time() - t:.0f}s)", flush=True)





