with open("input.txt") as f:
  grid = [line.strip() for line in f if line.strip()]

trees = {
    (r, c)
    for r, row in enumerate(grid)
    for c, ch in enumerate(row)
    if ch == "#"
}

part1 = 0
part2_quadrupled = 0

for r1, c1 in trees:
  for r2, c2 in trees:
    if (r1, c1) == (r2, c2):
      continue

    dr = r2 - r1
    dc = c2 - c1

    # Rotate edge vector (dr, dc) 90 degrees clockwise -> (-dc, dr)
    p3 = (r2 - dc, c2 + dr)
    p4 = (r1 - dc, c1 + dr)

    if p3 in trees and p4 in trees:
      part2_quadrupled += 1
      # Grid-aligned if the edge is strictly horizontal or vertical
      if dr == 0 or dc == 0:
        part1 += 1

print("Part 1:", part1 // 4)
print("Part 2:", part2_quadrupled // 4)

