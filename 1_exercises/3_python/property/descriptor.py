
class MyDescriptor:
    def __init__(self):
        self.value = 1234;

    def __get__(self, instance,ower):
        print("get property david")
        return self.value;
    
    def __set__(self, instance, value):
        print(f"setting property to {value}")
        self.value = value;

    def __delete__(self, instance):
        print("delete property")
    
class MyClass:
    x = MyDescriptor()

obj = MyClass()

print(obj.x)
obj.x = 2345

print(obj.x)

del obj.x

print(obj.x)