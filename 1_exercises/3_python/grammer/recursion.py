#!/usr/local/bin/python3


def f(n):
    if n == 0:
        return 0
    elif n > 0 :
        return n + f(n-1)
    else:
        print("not here")
print(f(100))
