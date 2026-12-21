
from math import sqrt

class test:
    def __init__(self):
        self.x1 = 0
        self.y1 = 0
        self.x2 = 100
        self.y2 = 100

    @property
    def length(self):
        d1 = self.x2 - self.x1
        d2 = self.y2 - self.y1

        return sqrt(d1 * d1 + d2 * d2)
    
    @length.setter
    def length(self, value):
        self.x1 = value

    @length.deleter
    def length(self):
        del self.y2
    

a = test()

print(a.length)
a.length = 1200
del a.length


