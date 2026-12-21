#!/usr/local/bin/python3

l = list()
for i in range(100):
	l1 = list()
	for j in range (10):
		l1.append(j)
	l.append(l1)

for i in l:
	print (i)

d = dict()
d["address"] ="sdfsd"
print(d)

s = set()
s.add(1)
print(s)

#l.clear()
l.append(12)
l.append(20)
l.append(1)
print(l)
l.sort()
print(l)


l1=[1,2,3]
l2=[4,5,6]
l1.extend(l2)
print(l1)
print(l2)

