

def mygenerator(n):
    for i in range (n):
        yield i * 1

def myfilter (n):
    for i in mygenerator(n):
        yield i if i % 2 == 0 else None

def square(n):
    for i in myfilter(n):
        yield  i * 2 if i != None else None

for n in square (10):
    print(n)


