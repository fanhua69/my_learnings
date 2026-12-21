class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

person = Person('David', 30)

match person:
    case Person(name="David", age = age1) if age1 > 30:
        print("Davids age:",  age1)
    case _:
        print("not known")


number = 15
match number:
    case n if n < 0:
        print("neg")
    case n if n == 0:
        print("0")
    case n if n > 0:
        print("positive")

point = (10,20)
match point:
    case (x,y) if x == y:
        print ("on diagonal")
    case (x,y ) if x > y:
        print ("above diagonal")
    case (10, y):
        print ("10")
    case (x, 20):
        print ("20")
    case(x,y) :
        print("Below ")