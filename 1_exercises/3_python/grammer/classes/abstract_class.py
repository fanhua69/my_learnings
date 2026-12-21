
from abc import ABC, abstractmethod

class Animal(ABC):
    def __init__(self):
        self.name = "animal"

    @abstractmethod
    def sound(self):
        pass


a = Animal()
a.sound();

