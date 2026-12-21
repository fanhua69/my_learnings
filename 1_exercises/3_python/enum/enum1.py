
from enum import Enum, IntFlag, auto, IntEnum

class BitColor(IntFlag):
    a  = auto()
    b  = auto()
    c  = auto()

print(BitColor.a)
print(BitColor.b)
print(BitColor.c)

class IntEnumMe(IntEnum):
    a = 1
    b = auto()
    c = 10

print(IntEnumMe.c)

from enum import Enum
class Direction (Enum):
    Up    = 1
    Down  = 2
    Left  = 3
    Right = 4


d1: Direction = Direction.Up
d2 = Direction(1)
d3 = Direction['Down']

print(d3.value  > d2.value)
print(d3.name, d2.name)

def check_enum(e:Direction):
    if e == Direction.Up:
        print("UP is in")
    elif e == Direction.Down:
        print("Donw is in")


check_enum(Direction.Up)
check_enum(d3)


 
