s={x*x for x in range(1,5) if x %2 == 1}
print(s)


l=[5 for x in range(2,10)]
print(l)

l = {1,2,3}
l.add(4)
print(l)

l.remove(2)
print(l)

l.discard(12)
print(l)

l.pop()
print(l)

print(len(l))
print(l.__len__())

l.clear()
print(f"cleared {l}")

if 2 in l:
    print ("in")
else:
    print ("no in ")


