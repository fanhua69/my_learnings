

class test:
    class_attr="DAVID Class ARRR"

    def __init__(self, name, age):
        self.name = name;
        self.age = age
        self.class_attr=name


t1 = test("david", 33)
t2 = test("smith", 33)
print(t1.class_attr)
print(t2.class_attr)
print(test.__dict__)
print(t1.__dict__)
print(t2.__dict__)
