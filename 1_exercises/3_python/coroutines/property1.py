
from math import sqrt


class Circle:
    def __init__(self, radius):
        self._r = radius

    @property
    def radius(self):
        return self._r

    @radius.setter
    def radius(self, value):
        self._r = value

    @property
    def area(self):
        return 3.14 * self._r * self._r

    @area.setter
    def area(self, value):
        self._r = sqrt(value / 3.14)

    @property
    def length(self):
        return 2 * 3.14 * self._r

    @length.setter
    def length(self, value):
        self._r = value /( 2 *3.14)



c = Circle(10)

print(c.radius)
print(c.area)
print(c.length)

c.radius = 20
print(c.radius)
c.area = 3.14 * 30 * 30
print(c.radius)
c.length = 2 * 3.14 * 50
print(c.radius)

