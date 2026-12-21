#!/usr/local/bin/python3

filename=input("Input the filename:")
f_extns=filename.split(".")
print(f_extns)
print("The extension of the file is :" + repr(f_extns[-1]))

numbers=[1,2,3,4]
pn = repr(numbers)
print(type(pn))

print(pn)


n=4321234

print(repr(n))
