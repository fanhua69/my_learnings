from abc import ABC, abstractmethod

class myabc(ABC):
    @abstractmethod
    def myab(self):
        pass

class mycon(myabc):
    def __init__(self):
        self.name = "aaa";

    def myab(self):
        print("myab self")

c = mycon()
