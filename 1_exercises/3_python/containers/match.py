

from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

p = Point(0,0)
match p:
    case Point(x=0, y=0):
        print("Origin")
    case Point(x=0, y=y):
        print(f"Y={y} line")
    case Point(x=x, y=0):
        print(f"X={x} line")
    case Point():
        print(f"Point({p.x}, {p.y})")
    case _:
        print("Not a point")

