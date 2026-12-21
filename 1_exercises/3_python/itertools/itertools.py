

import itertools

counter=itertools.count(10,2)

# endless iteration:
for i in counter:
    print(i)
    if i > 50:
        break

c=itertools.chain([1,2], ['a','b']);
for i in c:
    print("Chain:",i)

d = itertools.product([1,2,3],'ABC')
for i in d:
    print("Product:", i)

d=itertools.permutations('ABC', 2)
for i in d:
    print ("permutations:", i)

d = itertools.cycle([1,2,3])
n = 0
for i in d:
    print(f"order {i},", end = "")
    n+=1
    if n % 10 == 0:
        print()
    if(n > 100) :
        break

d = itertools.repeat("data", 10)
for i in d:
    print(i)

l = [1,2,3,4,5,6,7,8]
s = [ x % 2 == 0 for x  in l]

d = itertools.compress(l, s)
for i in d:
    print("Compress:", i)

l = [ f"{i} X {j} = { i * j}" for i in range (5) for j in range(5) if i % 2 == 0 and j % 2 == 0]

for i in l:
    print(i)

m = [[1,2], [3,5], [6,7]]
l = [ x for row in m for x in row]
for i in l:
    print(i)

s = "abcdef1234"
l = [x for x in s if x.isalpha()]
print(l)