
def outer():
    message = "Hello from outer"
    message2 = "hello world"
    intvalue = 1234

    def inner():
        print ("In inner")
        print (message)
        print (message2)
        print (intvalue)
    
    return inner

f = outer()

f()

def make_multiplier(x):
    def multiplier(n):
        return x * n
    return multiplier

double = make_multiplier(2)
triple = make_multiplier(3)

print(double(5))
print(triple(5))



