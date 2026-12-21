
class MyIter2:
    def __init__(self, n):
        self.count = n

    def __iter__(self):
        return self

    def __next__(self):
        if(self.count > 0):
            r = self.count
            self.count-=1
            return r
        else:
            raise StopIteration
        

ii = MyIter2(10)

for x in ii:
    print(x)