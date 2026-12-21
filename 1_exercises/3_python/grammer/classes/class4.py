class Person:
    def __init__(self, name, age):
        self.name = name
        self._nickname = "nick"
        self.__secret="hidden"
        self.__secret2__="hidden2"

p = Person("Alice",23)

print(p.name)
print(p._nickname)
#print(p.__secret)

print(p._Person__secret)
print(p.__secret2__)
