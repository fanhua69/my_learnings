from types import NoneType
import types
n=NoneType()

print(n == None)

print(type(n))

def f():
    pass

print(isinstance(f, types.FunctionType))


async def coro():
    pass

c = coro()

print(isinstance(c, types.CoroutineType))
