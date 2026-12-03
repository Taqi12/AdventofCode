with open("/content/sample_data/input.text") as f:
  program = f.read().strip()

colors = "roygbv"

# Part 1: follow the program in its original order
curr = 0
part1_distance = 0
for ch in program:
  target = colors.index(ch)
  step = (target - curr - 1) % 6 + 1
  part1_distance += step
  curr = target

# Part 2: greedily pick the instruction giving the largest step distance each move
counts = {c: program.count(c) for c in colors}
curr = 0
part2_distance = 0
for _ in range(len(program)):
  for dist in range(6, 0, -1):
    target = (curr + dist) % 6
    ch = colors[target]
    if counts[ch] > 0:
      counts[ch] -= 1
      part2_distance += dist
      curr = target
      break

print("Part 1:", part1_distance)
print("Part 2:", part2_distance)

