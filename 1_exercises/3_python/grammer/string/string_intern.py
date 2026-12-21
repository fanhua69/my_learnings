import sys
a= "Python" 
b = "".join(["Py", "thon"])
print(a == b)
print(a is b)
a = sys.intern(a)
b = sys.intern(b)
print(a == b)
print( a is b)
