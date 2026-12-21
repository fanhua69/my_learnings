
from itertools import cycle
prices={'apple':0.30, 'orange':0.25,'banana':0.2}
times=3
total_items=times * len(prices)

for item in cycle(prices.items()):
    if not total_items:
        break
    total_items-=1
    print(item)



