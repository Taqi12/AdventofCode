def min_instructions(barcode: str) -> int:
  n = len(barcode)
  for length in range(1, n + 1):
    valid = True
    for rem in range(length):
      known = None
      for idx in range(rem, n, length):
        ch = barcode[idx]
        if ch != "?":
          if known is None:
            known = ch
          elif known != ch:
            valid = False
            break
      if not valid:
        break
    if valid:
      return length
  return n


with open("/content/sample_data/input.txt") as f:
  lines = [line.strip() for line in f if line.strip()]

part1 = sum(min_instructions(line) for line in lines)
giant_barcode = "".join(lines)
part2 = min_instructions(giant_barcode)

print("Part 1:", part1)
print("Part 2:", part2)

