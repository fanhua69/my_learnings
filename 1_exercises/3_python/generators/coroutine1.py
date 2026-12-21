

def coroutine1():
    print("Coroutine started:")
    n:int = 0
    while True:
        hint = f"Please enter a number {n}"
        x = yield(hint)
        n+=1
        print(x)
        if (int)(x) == 0:
            print("You entered 0")
            break

c = coroutine1()
try:
    print("try started")
    print(next(c))
    while(True):
        x = input()
        hint = c.send(x)
        print(hint)

except StopIteration:
    print("Stopeed") 

except Exception as x:
    print ("Exception captureed")
    print(x)

finally:
    print("Catch finally")