import re
import os
from math import isqrt

PATH = "/content/sample_data/input.txt"

if not os.path.exists(PATH):
    raise FileNotFoundError(
        f"Input file not found at {PATH!r}. "
        f"Upload your puzzle input there or change PATH."
    )

with open(PATH) as f:
    text = f.read()

seed   = re.search(r"Seed:\s*(\S+)", text).group(1)
start  = int(re.search(r"Password start:\s*(\d+)", text).group(1))
length = int(re.search(r"Password length:\s*(\d+)", text).group(1))

L0 = len(seed)

def char_at(p: int) -> str:
    """Return the character at 0-indexed position p of the fully extended string."""
    while p >= L0:
        q = p - L0
        # Smallest N with L0 + (N-1)*N/2 <= p < L0 + N*(N+1)/2
        N = (isqrt(1 + 8 * q) - 1) // 2 + 1
        L_prev = L0 + (N - 1) * N // 2
        k = p - L_prev                 # offset inside the block appended at step N
        p = 2 * N - 2 - k              # reverse-mapping into the previous string
    return seed[p]

def get_password(start_value: int) -> str:
    # start_value is 1-indexed
    return "".join(char_at(start_value - 1 + i) for i in range(length))

# ---- Part One ----
part1 = get_password(start)
print(f"Part One password: {part1}")

# ---- Part Two ----
part2 = get_password(start + 100_000_000_000_000)
print(f"Part Two password: {part2}")

