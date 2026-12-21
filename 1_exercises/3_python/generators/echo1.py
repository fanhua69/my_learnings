
def echo ():
    print("Generator started:")
    received = yield 1
    print("In 1 :", received)
    received = yield received + 1
    print("In 2 :", received)
    
    

g = echo()

s = next(g)
print("Out:", s)

s = g.send(int(s) + 1)
print("Out 2:",s )

s = g.send(int(s) + 1)
print("Out 3:", s)



g.close()
