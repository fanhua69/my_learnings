
n=[1,2,3]
m=[2,3,5]

nn=list(map(lambda x,y : x+y, n, m))
print(nn)


s=["procesing", "strings", "with"]
s1=list(map(str.upper,s))
print(s1)

s2=list(map(str.capitalize,s))
print(s2)

s3=tuple(map(str.lower, s1))
print(s3)

s4=set(map(str.title,s1))
print(s4)

s5=tuple(map(str.swapcase,s4))
print(s5)

ss=[".a...","..b..b.."]
s6=list(map(str.strip, ss))
print(s6)
s7=tuple(map(lambda x: x.strip("."), ss))
print(s7)


s="...a..."
print(s)
c= s.strip(".")
print(c)
print(s)


