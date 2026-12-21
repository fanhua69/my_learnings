
colors={}
print(type(colors))
c2={1,2,3}
print (type(c2))
c3=set()
print(type(c3))


def insert(items):
    if items in colors:
        colors[items]+=1
    else:
        colors[items]=1


insert("Red")
insert("Green")
insert("Red")

print(len(colors))
print(colors)
print(type(colors))


print(float('-infinity'))
print(float('inf'))
