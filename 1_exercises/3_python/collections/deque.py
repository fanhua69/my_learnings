

from collections import deque

q = deque()

q.append("a")
q.append("b")
q.append('c')
q.append(5)

while (q):
    print(q)
    a = q.popleft()
    print(a)

s = set()
s.add(1)
s.add(2)
s.add(3)
s.add(4)

s2 = set()

s2.update([5,6,7,8])



print("s>=s2", s>=s2)
print("isdisjoint:", s.isdisjoint(s2))

s3 = s2 | s
s3 = s2.union(s)
print("s3:" ,  s3)


while(s):
    print(s)
    s.pop()

s.discard(10)


f = frozenset([1,2,3])
print("frozenset:", f)



lll=[1,2,3]
d={1:lll, 2: 3, 3: "ewrq", 4:"david", 5:"dddd "}
print(d[1])

lll.append(667)
print(d[1])
d[1].append(1111)
print(lll)

d2=dict(a=123,v="dsafsd")  
print(d2["a"])

d3=dict({(1,2),(2,3)})
print(d3)

v=d3.get('a')
print(v)

d.update({'d':5})
print(d)

del d['d']
print(d)

for k in d:
    print(k)

for v in d.values():
    print(v)

for k, v in d.items():
    print(k, v)

print(type(d.keys()))
print(type(d.values()))
print(list((d.items())))

e = {x : x* x for x in range(10) if x % 2 == 0}
print(e)

a= (1,2,3,45)


print(len(a))
print((1,2)+(3,4,5,6))
b = (6,7,8)
c = a + b
print(c)

a = [1,2,3]
b = [3,4,5]
c = a + b
print(c)
a=  {1:1, 2:2}
b = {3:3, 5:5}
c= a.update(b)
print(a)

c =(1,2,3,3,3,3,4)
print(min(c))
print(max(c))
print(sum(c))
print(c.count(3))
print(c.index(3))

d = {(1,2):3}
print(d)

from collections import namedtuple
Point= namedtuple('PointMe', ['x','y','z'])
p = Point(1,2,3)
print(p)
print(p.x, p.y, p.z)

l = tuple([1,2,3])
l2=tuple("abc")
print(l, l2)

print(divmod(10,3))


l=(1,2,3)
print(*l)
l2 = (*l, 4,5,6)
print(l2)

result = divmod(17, 5)
print(result)     # 输出: (3, 2)
print(*result)     # 输出: 3 2
