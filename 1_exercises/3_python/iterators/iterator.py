
class MyIterator:
    def __init__(self, total):
        self.value = 0
        self.total = total

    def __iter__(self):
        return self
    
    def __next__(self):
        if self.value == self.total:
            raise StopIteration
        
        n = self.value
        self.value += 1
        return n
    
it = MyIterator(100)

for i in it:
    print(i)


lst = [1,2,3]
it = iter(lst)

print(next(it))
print(next(it))
print(next(it))


a = 100
b = 100
print(id(a))
print(id(b))

print(a is b)  # True — both use cached int object

a = 100110111231111
b = 100110111231111
print(id(a))
print(id(b))

print(a is b)  # False — new objects created

for i in range(100):
    a += 1 
    print(i, id(a))

l=[1,2,3]
print(id(l[0]))
print(id(l[1]))

def changel(ll):
    ll[0]+=1

changel(l)
print(id(l[0]))
print(id(l[1]))

from dataclasses import dataclass

#@dataclass (frozen = True)
class FrozenBox:
    cvalue:int = 22

x = FrozenBox()
x.cvalue = 44
print(x.cvalue)
print(FrozenBox.cvalue)
print(id(FrozenBox.cvalue))


y = FrozenBox()
print(y.cvalue)
print(id(y.cvalue))
print(FrozenBox.__dict__)
print(x.__dict__)


