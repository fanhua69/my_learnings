
subject = 11
match subject :
    case 1 | 2:
        print("is 1")
    case 2:
        print(" is 2")
    case _:
        print ("is rest")



command = "start"

match command:
    case "start":
        print("starting")
    case "stop":
        print("stopping")

x = 10
match x:
    case y:
        print(f"y is {y}")

x = ("ok", 100)
x = ("fail", 300)
match x:
    case("ok",code):
        print(f"code is {code}")
    case ("fail", code):
        print(f"fail code is {code}")

class Point:
    __match_args__ = ("x", "y")
    def __init__(self, x, y):
        self.x= x
        self.y  = y

z = Point(1,2)
z.x = 1
z.y = 2

match z:
    case Point(x , y):
        print(x, y)


