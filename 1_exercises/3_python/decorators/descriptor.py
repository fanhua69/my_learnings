
class MyDescriptor:
    
    x =1010
    y = 2020
    
    def __get__(self, instance, owner):
        print("get property")
        return self.x
    
    def __set__(self, instance, value):
        print (f"Set property {value}")
        self.x = value

    def __delete__(self, instance):
        print("Delete property")
        del self.x


class MyClass:
    data = 21344
    def __init__(self, name, age):
        self.name  = name
        self.age = age
    #v = MyDescriptor()


obj = MyClass("aaa", 2134)
print("dict:" , obj.__dict__)
#print(obj.v)
#obj.v = 1234
#print(obj.v)
#del obj.v

print(obj.__dict__)
print(MyClass.__dict__)

    