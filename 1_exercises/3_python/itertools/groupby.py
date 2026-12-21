import itertools

data=[('a',1), ('a',2),('b',1), ('b',2)]

for k, g in itertools.groupby(data, key = lambda x : x[1]):
    print(k, list(g))

for k, g in itertools.groupby (data, key = lambda x : x[0]):
    print (k, list(g))