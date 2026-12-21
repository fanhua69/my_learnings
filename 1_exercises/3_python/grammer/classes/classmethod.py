

from abc import ABC, abstractmethod

class aaa(ABC):
    c_value = "abcdata"
    def __init__(self, value):
        self.m_value = value
    
    @classmethod
    def myclassmethod(cls,value):
        cls.c_value = value

    @staticmethod
    def mystaticmethod(x, y):
        return x + y

a = aaa(333)
b = aaa(3444)

print("before: " , a.c_value, b.c_value)

a.myclassmethod(12111)

print("after:", a.c_value, b.c_value)

c = a.mystaticmethod(1,2)
print(c)

aaa.myclassmethod(2134)
aaa.mystaticmethod(12,234)