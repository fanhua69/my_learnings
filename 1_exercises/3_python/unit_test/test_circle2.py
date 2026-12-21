
from functools import cached_property

class CircleData:
    data = 1111

    def __init__(self):
        self.data = 2222
        self.data2 = 3333 

    @classmethod
    def pdc(self):
        print("Class data:", self.data)
  
    @cached_property
    def cached_data2(self):
        print("instance data:", self.data)
        return self.data2
   
    @property
    def pd(self):
        return self.data;

    @pd.setter
    def pd(self, value):
        self.data = value

    @pd.deleter
    def pd(self):
        del self.data

t = CircleData()
