import threading

def fun(f:int, t:int):
    print("Time in thread")
    print (f, t)
    sum = 0
    for i in range(f, t):
        sum+=i

    print("End:", sum)       
    pass

ts = [threading.Thread(target=fun, args=(1000,10000000)) for _ in range(101)];

for t in ts:
    t.start()

for t in ts:
    t.join()
