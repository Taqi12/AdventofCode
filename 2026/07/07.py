from collections import defaultdict, deque
from fractions import Fraction
import os
import re

DEFAULT_PATH = "/content/sample_data/input.txt"


def parse_constraints(path: str):
  if not os.path.exists(path):
    raise FileNotFoundError(f"Input file not found at {path!r}.")

  constraints = []
  with open(path) as f:
    for line in f:
      line = line.strip()
      if not line:
        continue

      if m := re.match(r"^(\w+) is at ([+-]?\d+),([+-]?\d+)$", line):
        name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
        constraints.append(("abs", name, None, None, x, y))
      elif m := re.match(r"^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$", line):
        target, dx, dy, src = (
            m.group(1),
            int(m.group(2)),
            int(m.group(3)),
            m.group(4),
        )
        constraints.append(("offset", target, src, None, dx, dy))
      elif m := re.match(r"^(\w+) is between (\w+) and (\w+)$", line):
        z, x, y = m.group(1), m.group(2), m.group(3)
        constraints.append(("between", z, x, y, None, None))
      else:
        raise ValueError(f"Unrecognized line: {line!r}")

  return constraints


def names_in(constraint):
  kind = constraint[0]
  if kind == "abs":
    return [constraint[1]]
  if kind == "offset":
    return [constraint[1], constraint[2]]
  return [constraint[1], constraint[2], constraint[3]]


def solve_coordinate(constraints, var_index, coord: int):
  """Solve for x (coord=0) or y (coord=1) using exact Fraction elimination."""
  num_vars = len(var_index)
  rows = []

  for c in constraints:
    kind = c[0]
    row = {}

    if kind == "abs":
      name = c[1]
      rhs = Fraction(c[4 + coord])
      idx = var_index[name]
      row[idx] = row.get(idx, Fraction(0)) + Fraction(1)

    elif kind == "offset":
      target, src = c[1], c[2]
      rhs = Fraction(c[4 + coord])
      i_t, i_s = var_index[target], var_index[src]
      row[i_t] = row.get(i_t, Fraction(0)) + Fraction(1)
      row[i_s] = row.get(i_s, Fraction(0)) - Fraction(1)

    else:  # between: 2*Z - X - Y = 0
      z, x, y = c[1], c[2], c[3]
      rhs = Fraction(0)
      for name, coef in ((z, Fraction(2)), (x, Fraction(-1)), (y, Fraction(-1))):
        idx = var_index[name]
        row[idx] = row.get(idx, Fraction(0)) + coef

    rows.append([row, rhs])

  # Gaussian elimination with partial pivoting
  pivot_rows = []
  r = 0
  for col in range(num_vars):
    pivot = next(
        (i for i in range(r, len(rows)) if rows[i][0].get(col, Fraction(0)) != 0),
        None,
    )
    if pivot is None:
      continue

    rows[r], rows[pivot] = rows[pivot], rows[r]
    piv_val = rows[r][0][col]

    for i in range(r + 1, len(rows)):
      coef = rows[i][0].get(col, Fraction(0))
      if coef == 0:
        continue
      factor = coef / piv_val
      for k, v in rows[r][0].items():
        updated = rows[i][0].get(k, Fraction(0)) - factor * v
        if updated == 0:
          rows[i][0].pop(k, None)
        else:
          rows[i][0][k] = updated
      rows[i][1] -= factor * rows[r][1]

    pivot_rows.append((r, col))
    r += 1
    if r == len(rows):
      break

  for i in range(r, len(rows)):
    if not rows[i][0] and rows[i][1] != 0:
      raise ValueError("Inconsistent constraints detected.")

  # Back substitution
  sol = [None] * num_vars
  for r_idx, col in reversed(pivot_rows):
    row, rhs = rows[r_idx]
    val = rhs
    for k, coef in row.items():
      if k == col:
        continue
      if sol[k] is None:
        # If we skip independent sub-graphs without anchors, we can just skip assigning free variables
        # that are completely disconnected from our target system.
        continue
      val -= coef * sol[k]
    sol[col] = val / row[col]

  return sol


def fmt_coord(fr: Fraction) -> str:
  if fr is None:
    return "Unknown"
  return (
      str(fr.numerator)
      if fr.denominator == 1
      else f"{fr.numerator}/{fr.denominator}"
  )


def main(path: str = DEFAULT_PATH):
  constraints = parse_constraints(path)

  all_vars = set()
  for c in constraints:
    all_vars.update(names_in(c))
  variables = sorted(all_vars)
  var_index = {name: i for i, name in enumerate(variables)}

  sol_x = solve_coordinate(constraints, var_index, 0)
  sol_y = solve_coordinate(constraints, var_index, 1)

  sx, sy = sol_x[var_index["SHOVEL"]], sol_y[var_index["SHOVEL"]]
  xx, xy = sol_x[var_index["X"]], sol_y[var_index["X"]]

  print(f"Part 1 (SHOVEL): {fmt_coord(sx)},{fmt_coord(sy)}")
  print(f"Part 2 (X): {fmt_coord(xx)},{fmt_coord(xy)}")


if __name__ == "__main__":
  main()

