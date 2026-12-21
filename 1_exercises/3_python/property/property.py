
class Shape:
    def __init__(self):
        self.name = "Shape"

    def say(self):
        print("Say shape")


class Circle(Shape):
    type = "Circle"

    def __init__(self, r):
        self._radius = r
        self.__var = "ssss"

    def say(self):
        print("say circle")
        super().say()

    @property
    def radius(self):
        return self._radius
    
    @radius.setter
    def radius(self, r):
        self._radius = r

    @radius.deleter
    def radius(self):
        del self._name

    @classmethod
    def change_shape(cls, ns):
        cls.shape = ns

    def __ttt__(self):
        return self._radius


    
    @staticmethod
    def add(a, b):
        return a + b;



c = Circle(10)
print(c.radius)
print(c._Circle__var)

c.radius = 1234
print(c.radius)

print(c.__ttt__())
Shape.say(c)
c.say()