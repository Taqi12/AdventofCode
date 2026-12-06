import math
from collections import deque
from fractions import Fraction

INPUT = "input.txt"

# ---------------------------------------------------------------
# Complex-number helpers over Fractions (keeps everything exact)
# ---------------------------------------------------------------
def cadd(a, b):  return (a[0] + b[0], a[1] + b[1])
def csub(a, b):  return (a[0] - b[0], a[1] - b[1])
def cmul(a, b):
    return (a[0]*b[0] - a[1]*b[1],
            a[0]*b[1] + a[1]*b[0])
def cdiv(a, b):
    den = b[0]*b[0] + b[1]*b[1]
    return ((a[0]*b[0] + a[1]*b[1]) / den,
            (a[1]*b[0] - a[0]*b[1]) / den)
def cconj(a):
    return (a[0], -a[1])
def C(x, y):
    return (Fraction(x), Fraction(y))

# ---------------------------------------------------------------
# Input parsing
# ---------------------------------------------------------------
def read_adjacency(path):
    adj = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            left, right = line.split("-")
            u = int(left.strip())
            for v_str in right.split(","):
                v = int(v_str.strip())
                adj.setdefault(u, set()).add(v)
                adj.setdefault(v, set()).add(u)
    return adj

# ---------------------------------------------------------------
# Part One: reconstruct abstract grid coordinates for each light
# ---------------------------------------------------------------
def reconstruct_grid(adj):
    nodes = list(adj)
    N = len(nodes)
    n = math.isqrt(N)
    assert n * n == N, f"Node count {N} is not a perfect square"

    if n == 1:
        return {nodes[0]: (0, 0)}, 1

    def bfs(start):
        dist = {start: 0}
        q = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    # Corners are exactly the degree-2 nodes (n >= 2)
    corners = [v for v in nodes if len(adj[v]) == 2]
    assert corners, "No degree-2 corner found"

    s = corners[0]                              # treat as (0, 0)
    d1 = bfs(s)                                 # d1(v) = r + c

    t = next(v for v in corners if v != s and d1[v] == n - 1)
    d2 = bfs(t)                                 # d2(v) = r + (n-1-c)

    pos = {}
    for v in nodes:
        num = d1[v] + d2[v] - (n - 1)
        assert num % 2 == 0, f"Parity error for node {v}"
        r = num // 2
        c = d1[v] - r
        assert 0 <= r < n and 0 <= c < n, f"Node {v} out of bounds"
        assert (r, c) not in pos, f"Duplicate cell ({r}, {c})"
        pos[v] = (r, c)

    assert len(pos) == n * n, "Grid not fully populated"

    # Verify the recovered grid matches the input graph exactly.
    for r in range(n):
        for c in range(n):
            u = next(v for v, p in pos.items() if p == (r, c))
            expected = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    expected.add(next(v for v, p in pos.items() if p == (nr, nc)))
            assert adj[u] == expected, f"Adjacency mismatch at ({r},{c})"

    return pos, n

# ---------------------------------------------------------------
# Part Two: fit the similarity transform and apply it to ID 2026
# ---------------------------------------------------------------
def solve_part_two(pos):
    # Required physical coordinates from the puzzle statement
    P1 = C(47, 30)
    P2 = C(29, 59)
    P3 = C(56, 35)

    A1 = C(*pos[1])
    A2 = C(*pos[2])
    A3 = C(*pos[3])

    v1 = csub(A2, A1)
    w1 = csub(P2, P1)

    # Try orientation-preserving similarity  P = λ·A + t
    lam = cdiv(w1, v1)
    pred3 = cadd(P1, cmul(lam, csub(A3, A1)))

    if pred3 == P3:
        def transform(A):
            return cadd(P1, cmul(lam, csub(A, A1)))
    else:
        # Fall back to orientation-reversing similarity  P = λ·conj(A) + t
        lam = cdiv(w1, cconj(v1))
        pred3 = cadd(P1, cmul(lam, cconj(csub(A3, A1))))
        assert pred3 == P3, "No valid similarity transform found"

        def transform(A):
            return cadd(P1, cmul(lam, cconj(csub(A, A1))))

    At = C(*pos[2026])
    Pt = transform(At)
    x, y = Pt
    assert x.denominator == 1 and y.denominator == 1, "Non-integer coordinate"
    return int(x), int(y)

# ---------------------------------------------------------------
# Main
# ---------------------------------------------------------------
def main():
    adj = read_adjacency(INPUT)
    pos, n = reconstruct_grid(adj)

    # ---- Part One ----
    center_id = pos and next(v for v, p in pos.items() if p == (n // 2, n // 2))
    print(f"Grid size:        {n}x{n}")
    print(f"Part One answer:  center light ID = {center_id}")

    # ---- Part Two ----
    x2026, y2026 = solve_part_two(pos)
    print(f"Part Two answer:  light 2026 at coordinates ({x2026}, {y2026})")

if __name__ == "__main__":
    main()

