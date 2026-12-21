text="Hello"
data=bytearray(text,"utf-8")
print(data)
for x in data:
    print(x)

data[0]=78
print(data)

sources=b"Hello"
sources=rb"Hello"

print(type(sources))