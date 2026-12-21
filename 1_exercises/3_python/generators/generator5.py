myg = (x * x for x in range(3))
myg2 = ([j,i] for i in range(3) for j in range (5))

try:
    while True:
        print(next(myg2))
        print(next(myg2))
        print(next(myg2))
        print(next(myg2))
except StopIteration:
    print("Generator stopeed")
finally:
    pass
