import re

def to_float(number):
	try:
		number = re.sub(r'[,]',".", number)
		print(number)
		return float(number)
	except :
		return float("nan")


l = list(map(to_float,["12.3","2341432fdsd", "23,432","1234"]))

print(l)


n="3214,43214"
n = n.replace(",", ".")
print(n)


try:
	n = float("sfsd")
	print (n)
except:
	print( "error")


