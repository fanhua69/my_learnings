l=[1,2,3]
l.append(5)
print(l)

l.extend([6,7,8])
print(l)

l2= ["q","e","r"]
l.extend((x for x in l2))
print(l)

l.extand(l[:])
print(l)