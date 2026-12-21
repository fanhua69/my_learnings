
print(ord("c"))

def rotate(c):
	n=1
	if ord(c) < ord("a") or ord(c) > ord("z") :
		return c
	else:
		rn = ord(c)+n
		if rn > ord('z'):
			print("rn:", rn)
			print("rn- z", rn-ord('z'))

			rn=rn-26
		return chr(rn)


if __name__ == "main":
	c='a'
	print("rotated a:" ,rotate(c))


b='b'
print("rotated b:" , rotate(b))

z='z'
print("rotated z :", rotate(z))

s="abc...xyz"
s1="".join(map(rotate,s))
print(s1)

