class Person:
    def __init__(self, name):
        self.name = name

    def __bool__(self):
        return bool(self.name)

p1 = Person("David")
p2=Person("")

print(bool(p1))
print(bool(p2))

class MyCollection:
    def __init__(self, items):
        self.items = items
    def __len__(self):
        return len(self.items)

c1 = MyCollection([11,2,3])
c2 = MyCollection([])

print(bool(c1))
print(bool(c2))