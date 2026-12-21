
l=[31,3,19,1,2,4,56,1];
l=sorted(l,key=lambda x: x%10);

print(l);

def fun1(l, *, name , age = 122):
    """doc string help davddddid"""
    print(l)
    print(name)
    print(age)

fun1([1,2,3],name = "asdf")

print(fun1.__doc__)


a = lambda x : x * x

print(a(2))


x = 11234
def outer():
    x = 100
    def inner():
        nonlocal x;
        x = 200
    
    inner()
    print(x)

outer()

print(x)

def shout(text):
    print(text.upper())

def say(text):
    print(text.lower())


def greet(func):
    return func("hello")

greet(shout)
greet(say)

x = 10
def make_lambda():
    return lambda: x

f = make_lambda()
x = 20
print(f())


class BBB:
    def __init__(self):
        self.i = 0

    def __iter__(self):
        return self
    
    def __next__(self):
        if self.i < 20:
            self.i+=1
            return self.i
        else:
            raise StopIteration
        
b = BBB()


ll = iter(b)
print(next(ll))
print(next(ll))


def countdown(n):
    while n > 0:
        yield n
        n-=1

for i in countdown(10):
    print(i)


l=[1,2,3,4]
for i, x in enumerate(l):
    print(i, x)


