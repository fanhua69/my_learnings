class Dog:
    species="Canine"

    def __init__(self, name, *args, **kargs):
        self.name = name

d1 = Dog("Buddy")
d2 = Dog("Max")

print(d1.species)
print(d2.species)
print(d1.name)
print(d2.name)

