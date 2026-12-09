!pip install ortools -q

from ortools.sat.python import cp_model

PATH = "/content/sample_data/input.txt"

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # N, E, S, W
SHAPE_DIRS = {'|': {0, 2}, '-': {1, 3}, 'F': {2, 1}, '7': {2, 3}, 'L': {0, 1}, 'J': {0, 3}}
DIRS_TO_SHAPE = {frozenset(v): k for k, v in SHAPE_DIRS.items()}
PRINT_TIME = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}


def load(path):
    with open(path) as f:
        lines = [line.strip() for line in f if line.strip()]
    C = max(len(l) for l in lines)
    return [l + '#' * (C - len(l)) for l in lines]


def propagate(lines):
    """Local deduction: possible shapes per tile."""
    R, C = len(lines), len(lines[0])
    poss = {}
    for r in range(R):
        for c in range(C):
            ch = lines[r][c]
            if ch != '#':
                poss[(r, c)] = set(SHAPE_DIRS) if ch == '.' else {ch}
    changed = True
    while changed:
        changed = False
        for (r, c), s in poss.items():
            for sh in list(s):
                ok = True
                for d in range(4):
                    nb = (r + DIRS[d][0], c + DIRS[d][1])
                    has = d in SHAPE_DIRS[sh]
                    opp = (d + 2) % 4
                    if nb not in poss:
                        if has:
                            ok = False
                    else:
                        if has and not any(opp in SHAPE_DIRS[x] for x in poss[nb]):
                            ok = False
                        if not has and all(opp in SHAPE_DIRS[x] for x in poss[nb]):
                            ok = False
                    if not ok:
                        break
                if not ok:
                    s.discard(sh)
                    changed = True
    return poss


def part1(poss):
    total = 0
    for (r, c), s in poss.items():
        if len(s) == 1:
            total += PRINT_TIME[next(iter(s))] * (1 + r + 1000 * c)
    return total


def part2(lines, poss, time_limit=900):
    R, C = len(lines), len(lines[0])
    model = cp_model.CpModel()
    edge = {}
    arcs = []
    ids = {p: i for i, p in enumerate(poss)}

    for (r, c) in poss:
        for d in (1, 2):  # E, S
            nb = (r + DIRS[d][0], c + DIRS[d][1])
            if nb in poss:
                x = model.NewBoolVar("")
                a = model.NewBoolVar("")
                b = model.NewBoolVar("")
                model.Add(a + b == x)
                arcs.append((ids[(r, c)], ids[nb], a))
                arcs.append((ids[nb], ids[(r, c)], b))
                edge[((r, c), nb)] = x

    def get_edge(p, q):
        k = (p, q) if (p, q) in edge else (q, p)
        return edge[k]

    for (r, c), s in poss.items():
        if len(s) == 1:
            req = SHAPE_DIRS[next(iter(s))]
            for d in range(4):
                nb = (r + DIRS[d][0], c + DIRS[d][1])
                if nb in poss:
                    model.Add(get_edge((r, c), nb) == (1 if d in req else 0))
                elif d in req:
                    return None
        else:
            allowed = set()
            for sh in s:
                allowed |= SHAPE_DIRS[sh]
            for d in range(4):
                nb = (r + DIRS[d][0], c + DIRS[d][1])
                if nb in poss and d not in allowed:
                    model.Add(get_edge((r, c), nb) == 0)

    # All tiles must form one single closed loop
    model.AddCircuit(arcs)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 8
    status = solver.Solve(model)
    print("Part 2 solver status:", solver.StatusName(status))
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None

    total = 0
    for r in range(R):
        for c in range(C):
            if lines[r][c] == '#':
                continue
            dirs = set()
            for d in range(4):
                nb = (r + DIRS[d][0], c + DIRS[d][1])
                if nb in poss and solver.Value(get_edge((r, c), nb)):
                    dirs.add(d)
            sh = DIRS_TO_SHAPE[frozenset(dirs)]
            total += PRINT_TIME[sh] * (1 + r + 1000 * c)
    return total


if __name__ == "__main__":
    lines = load(PATH)
    poss = propagate(lines)
    print("Part 1:", part1(poss))
    print("Part 2:", part2(lines, poss))

