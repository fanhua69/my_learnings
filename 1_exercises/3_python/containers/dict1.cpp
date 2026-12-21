
from collections import defaultdict

def combine_dict(d1:dict, d2: dict)->dict:
    d = defaultdict(list)
    for dic in (d1, d2):
        for k, v in dic.items():
            d[k].append(v)

    return d


def combine_dict2(d1:dict, d2:dict)->dict:
    d = dict()
    for x in (d1, d2):
        for k , v in x.items():
            d.setdefault(k, []).append(v)

    return d;

print(combine_dict2({1:'a', 2:'b'}, {1:'c', 2:'d'}))


