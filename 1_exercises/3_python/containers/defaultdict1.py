from collections import defaultdict

d = defaultdict(list)
d[1].append(11)
d[2].append(22)
d[3].append(33)
d[3].append(331)
print(d)

for k in d.keys():
    print(k)

for v in d.values():
    print(v)

for k, v in d.items():
    print(k, v)

d = defaultdict(set)

d[1].add(1)
print(d)
