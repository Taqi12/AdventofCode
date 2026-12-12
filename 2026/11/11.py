import re

PATH = "input.txt"
ITEM = 2026

LINE_RE = re.compile(
    r"^acc = (?:(acc \+ ([+-]?\d+))|(([+-]?\d+) - acc))"
    r"(?: if acc ([<>]) ([+-]?\d+))?$"
)


# ============================================================
# Parsing (shared)
# ============================================================
def parse_program(path):
    program = []
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            m = LINE_RE.match(line)
            if not m:
                raise ValueError(f"Unrecognized instruction on line {lineno}: {line!r}")
            if m.group(1) is not None:                 # acc = acc + X
                op, val = "add", int(m.group(2))
            else:                                       # acc = X - acc
                op, val = "sub_from", int(m.group(4))
            cmp_op = m.group(5)
            cmp_val = int(m.group(6)) if cmp_op else None
            program.append((op, val, cmp_op, cmp_val))
    return program


# ============================================================
# Part One — forward execution
# ============================================================
def run_forward(program, acc):
    for op, val, cmp_op, cmp_val in program:
        if cmp_op == "<" and not (acc < cmp_val):
            continue
        if cmp_op == ">" and not (acc > cmp_val):
            continue
        if op == "add":
            acc += val
        else:                                           # acc = val - acc
            acc = val - acc
    return acc


# ============================================================
# Part Two — reverse the program as a set-valued map
# ============================================================
def inverse_unconditional(S, op, val):
    """Preimage of S under the unconditional transform."""
    if op == "add":
        # forward: acc' = acc + val   =>   acc = acc' - val
        return [
            (lo - val if lo is not None else None,
             hi - val if hi is not None else None)
            for lo, hi in S
        ]
    else:                                               # acc = val - acc
        out = []
        for lo, hi in reversed(S):
            new_lo = val - hi if hi is not None else None
            new_hi = val - lo if lo is not None else None
            out.append((new_lo, new_hi))
        return out


def intersect_half(S, bound, direction):
    """Keep only values <= bound ('le') or >= bound ('ge')."""
    out = []
    for lo, hi in S:
        if direction == 'le':
            new_hi = bound if hi is None else min(hi, bound)
            new_lo = lo
        else:
            new_lo = bound if lo is None else max(lo, bound)
            new_hi = hi
        if new_lo is not None and new_hi is not None and new_lo > new_hi:
            continue
        out.append((new_lo, new_hi))
    return out


def merge_intervals(A, B):
    """Union of two sorted lists of integer intervals (inclusive bounds)."""
    intervals = A + B
    if not intervals:
        return []

    intervals.sort(key=lambda iv: (iv[0] is not None, iv[0] if iv[0] is not None else 0))

    merged = []
    cur_lo, cur_hi = intervals[0]
    for lo, hi in intervals[1:]:
        if cur_hi is None:                              # already to +∞
            break
        if lo is not None and lo <= cur_hi + 1:
            cur_hi = None if hi is None else max(cur_hi, hi)
        else:
            merged.append((cur_lo, cur_hi))
            cur_lo, cur_hi = lo, hi
    merged.append((cur_lo, cur_hi))
    return merged


def count_preimages(program, target):
    """How many integer inputs map to `target` under `program`?"""
    S = [(target, target)]

    for op, val, cmp_op, cmp_val in reversed(program):
        if cmp_op is None:
            S = inverse_unconditional(S, op, val)
        else:
            S_inv = inverse_unconditional(S, op, val)
            if cmp_op == '<':                           # condition: acc <= cmp_val - 1
                branch_yes = intersect_half(S_inv, cmp_val - 1, 'le')
                branch_no  = intersect_half(S,      cmp_val,     'ge')
            else:                                       # '>' : acc >= cmp_val + 1
                branch_yes = intersect_half(S_inv, cmp_val + 1, 'ge')
                branch_no  = intersect_half(S,      cmp_val,     'le')
            S = merge_intervals(branch_yes, branch_no)

    total = 0
    for lo, hi in S:
        if lo is None or hi is None:
            # Should never happen for a fully deterministic finite program.
            print(f"Warning: unbounded preimage interval ({lo}, {hi})")
            continue
        total += hi - lo + 1
    return total


# ============================================================
# Driver
# ============================================================
def main():
    program = parse_program(PATH)
    print(f"Parsed {len(program)} instructions")

    # ---- Part One ----
    part1 = run_forward(program, ITEM)
    print(f"Part One — location ID for item {ITEM}: {part1}")

    # ---- Part Two ----
    part2 = count_preimages(program, ITEM)
    print(f"Part Two — number of location IDs that produce item {ITEM}: {part2}")


if __name__ == "__main__":
    main()

