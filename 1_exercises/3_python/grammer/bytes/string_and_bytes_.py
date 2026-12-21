text='Hello, 时间'
data=text.encode("utf-8")
print(type(data))
print(data)
data=text.encode("utf-16")
print(type(data))
print(data)
data=text.encode("ascii", errors="ignore")
print(type(data))
print(data)


data= b"123"
r=data.hex()
data=bytes.fromhex(r)
print(data)

data=bytes([0,10,65,255]);
for value in data:
    print(f"{value:04x}")
    print(f"{value:24x}")
