
class Person:
    counter = 0

    def __init__(self, name):
        self.full_name = name
        Person.counter+=1
        self.counter = 123

    @classmethod
    def population(cls):
        print(f"The current population is {cls.counter}")
        print("population over")

p1 = Person("Andrew Turpie")
p2 = Person("James Subdd")


def hi(self):
    print(f"My name is : {self.full_name}")

def hin():
    print("no name")

Person.say_hi  = hi
p1.say_hi()
p2.say_hi()


p1.say= hin
p1.say()

import types
p1.say_hello = types.MethodType(hi,p1)
p1.say_hello()