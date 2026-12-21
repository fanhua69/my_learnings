from collections import namedtuple

Person = namedtuple("XXX", ["name","age","job"])
print(type(Person))
p = Person("Alice", 33, "Engineer")
print(p.name)
print(p.age)
print(p.job)
