y = 12222
v = 1234.123
s ="my world"
s = "Year {:d} value {:.2f} and hex {:x} and say: {:s} ".format(y,v,y, s)
print (s)


s = "1234"
print (float(s) + 1.2)

f = 1234.56789123213e10
print (str(f))

b = bool('')
b = bool(False)
b = bool(None)
b = bool ([])
b = bool ({})
b = bool (set())
b = bool (range(0))

print (b)

b = b"abc"
print (b)
print (type(b))



emoji = "😄"
b = emoji.encode("utf-8")
print(b)          # b'\xf0\x9f\x98\x84'
print(list(b))    # [240, 159, 152, 132]

s="Python"
print (s[:3])
print (s*3)
print ("Py" in s)

s= "Hello %s" % "world"
print(s)