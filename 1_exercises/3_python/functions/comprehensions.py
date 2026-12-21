class Parent:
    classValue = 1111

    @staticmethod
    def greet():
        Parent.classValue = 3333

    @classmethod
    def cgreet(cls):
        cls.classValue = 4444

class Child(Parent):
    classValue = 2222

        
Child.greet()
print(Parent.classValue)
print(Child.classValue)
print("--------------")
Parent.cgreet()
print(Parent.classValue)
print(Child.classValue)

c =Child()
print(isinstance(c, Child))
print(issubclass(Child, Parent))
print(Parent is Child)

a=[1,2,3]
c=[1,2,3]
print(id(a), id(c))
print(a is c)