
def myfunction(arg):
	print("value received {} has id {} ".format(arg, id(arg)))
	arg+=10
	print("value changed {} has is {} ".format(arg, id(arg)))

x=100
print("Value send {} has id {}".format(x, id(x)))

myfunction(x)
print("value after function call {} has id {}".format(x, id(x)))


