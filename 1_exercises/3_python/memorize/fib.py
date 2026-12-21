
from functools import lru_cache

@lru_cache(maxsize=1000)
def fib(n:int)->int:

    if type(n) != int:
        raise TypeError("n must be a positive integer")
    if n < 1:
        raise ValueError("n must be a positive integer")

    if n == 1:
        return 1
    elif n == 2:
        return 1
    else:
        return fib(n - 1) + fib(n-2)


try:
    fib("one")
    fib(-1)
    fib(1.1)
except (TypeError, ValueError) as e:
    print (e)
finally:
    print("Done fib")