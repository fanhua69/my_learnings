point = (10,0)
match point:
    case (0,0):
        print("Origin")
    case (x, 0):
        print ("On X axis", x)
    case (0, y):
        print(" On y axis", y)
    case (x, y):
        print(f"Point:{x:<10}, {y:<10}")

data = [1,2,3,4,5]
match data:
    case [f,*s,r]:
        print (f,s)
        print(r)

user = { "name": "Caaa",
        "age": 30,
        "role": "admin"}

match user:
    case {"name": name, "age": age, **rest}:
        print("Nmae:", name)
        print("Age:", age)
        print(rest)