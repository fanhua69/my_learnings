
from collections import Counter
import sys
class A:
    def __init__(self):
        self.x = 1
        self.y = 2

a = A()
b = A()

print("Before a.z=99, size of a.__dict__ :", sys.getsizeof(a.__dict__))
print("Before a.z=99, size of b.__dict__ :", sys.getsizeof(b.__dict__))

a.z = 99
a.w = 100
a.t = 100
a.u = 100
a.l = [1] * 11011

print (a.l)
print("After a.z=99, size of a.__dict__ :", sys.getsizeof(a.__dict__))
print("After a.z=99, size of b.__dict__ :", sys.getsizeof(b.__dict__))


n: int = 10
print(n)

def functiona(a: int, b : int) -> str:
    c =  a + b
    if c > 10:
        return "good"
    elif c > 100:
        return "very good"
    else:
        return 'bad'

from typing import Union
def process (value: Union [int, str])->Union[str,int]:
    print("process1")
    if isinstance(value, int):
        return str(value)
    else:
        return len(value)

    
print(process (1234))
print(process ("aaaaa"))

def process (value: int | str )-> str | int:
    print("process2")
    if isinstance(value, int):
        print(f"Processing an integer: {value}")
        return str(value)
    else:
        print(f"Processing a string: {value}")
        return len(value)

from typing import Optional

def process(value: Optional[str] = None) -> Optional[str]:
    if(value ==None):
        print("Processing none")
    elif isinstance(value, str):
        print("Processing string")
    else:
        print("invalid value")


process ()
