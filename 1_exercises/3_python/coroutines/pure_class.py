
from abc import  ABC, abstractmethod

class ParentClass(ABC):
    @abstractmethod
    def method(self):
        print("In abstrace class")
        pass


class concrete(ParentClass):

    def method(self):
        print ("In concrete class")
        pass


c = concrete()
c.method()
