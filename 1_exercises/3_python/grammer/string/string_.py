
path=R"C:\users\huafan\Docuemnts"
p=list(path)
print(p)
p[5]="G"
s2="".join(p)

s= "Python"
print(id(s))
s="Java"
print(id(s))


print(s * 3)
print("h" in path)
s="你好"
print(len(s))
print(len(s.encode()))

age=30
s=str(age)
print(type(s))
print(type(chr(20013)))

print(path.upper())
print(path.lower())
print(path.capitalize())
print(path.title())
s = path.title()
s2=s.swapcase()
print(s2)
s= "    white    "
print(s.strip())
print(s.lstrip())
print(s.rstrip())
n=s.find("h")
print(n)
n = s.find("java")
print(n)
print(s.index("it"))

s="banana"
print(s.count("a"))
print(s.count("n"))

s="I like Java"
result = s.replace("Java", "Python")
print(id(s), id(result))

s="one one one"
print(s.replace("one", "two", 2))

s = "apple, banana, orange"
result=s.split(",")
print(result, type(result))
t=tuple(result)
print(t, type(t))

s = "apple banana orange"
l=s.split()
print(l, type(l))

s="one-two-three"
l=s.rsplit("-", 1)
print(l)

words=["hello", "python", "world"]
result = " ".join(words)
print(type(result), result)

s="Python"
print(s.isalnum())
print(s.isalpha())
print(s.isdigit())
s="1234"
print(s.isdigit())
print(s.isnumeric())

print(s.islower())
print(s.isupper())
s="We Are Safe"
print(s.istitle())

print("⅕".isnumeric())    # True
print("123".isdecimal())  # True
print("²".isdigit())      # True
print("²".isdecimal())    # False
print("⅕".isnumeric())    # True

print(s.center(20,"-"))
print(s.ljust(20,'-'))
print(s.rjust(20,'-'))
print(s.zfill(40))