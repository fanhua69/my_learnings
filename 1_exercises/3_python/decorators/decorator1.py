

def repeat(n):
    print (n)
    def logging(fun):
        def logging_concrete(*a, **ks):
            print("before func")
            print(f"function name is :{fun.__name__}")
            print("ps:" , a)
            print("ks:" , ks)

            fun(*a, **ks)
            print("after func")
        
        return logging_concrete
    return logging
    
        
@repeat(3)
def work(project:str, employee: dict, t: str):
    print("working... on : ", project)
    print("employee:", employee)
    print("time:", t)

work("Aix", {"alice":12, "david": 22}, t="2222")
year = 1234
value=11234
s="Year {} rs 0x{:x}".format(year, value)
print(s)


l=[0,11,21,31,41];
n = l.pop(3)
print(l)
print(n)

def check(value):
    print(value)
    match value:
        case 0:
            print("Zero")
        case 1:
            print("one")
        case 2:
            print("thress")
        case _:
            print("other data")


for i in range(5):
    check(i)
