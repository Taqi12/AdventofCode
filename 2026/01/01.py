with open("input.txt") as f:
  ids = [int(line) for line in f if line.strip()]

counts = {}
for id_num in ids:
  counts[id_num] = counts.get(id_num, 0) + 1

# Sort (id_num, count) pairs by count in descending order
sorted_items = sorted(counts.items(), key=lambda item: item[1], reverse=True)

top_three = [id_num for id_num, _ in sorted_items[:3]]

buttom_three = [id_num for id_num, _ in sorted_items[-3:]]

top_result = top_three[0] * top_three[1] * top_three[2]

buttom_result = buttom_three[0] * buttom_three[1] * buttom_three[2]

print(top_result)
print(buttom_result)

