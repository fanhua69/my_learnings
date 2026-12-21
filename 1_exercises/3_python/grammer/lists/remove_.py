l=[1,2,3,4,5,5,6,7,]
print(l)
l.remove(5)
print(l)
# l.remove(10) ValueError
n = l.pop(2)
print(n, l)
n = l.pop()
print(n, l)
l.clear()
print(l)

# n = l.index(5) # ValueError

l.count(5)
l = [5,4,3,3,2,1]
print(id(l))
l.sort(reverse = True)
print(l, id(l))

l = [1,2,3]
l.sort(key=lambda s: 1/ s)
print(l)

students = [
    {"name": "Alice", "age": 25},
    {"name": "Bob", "age": 20},
    {"name": "Charlie", "age": 23}
]
students.sort(key = lambda s : s["name"])
print(students)

students = [
    {"name": "Bob", "age": 20},
    {"name": "Alice", "age": 20},
    {"name": "Charlie", "age": 23}
]

students.sort(key=lambda s: [s["age"], s["name"]])

print(students)

students = [
    {"name": "Bob", "age": 20},
    {"name": "Alice", "age": 20},
    {"name": "Charlie", "age": 23}
]
students.sort(key = len)
print(students)

print(len(students[0]))

s = students.copy()
print(s)
students[0]["name"] = "TTT"
print(students)
print(s)

print ("0999999---------------7654rt------------999999============-00999")

for index, value in enumerate(students, start =12):
    print(index, value)


import copy
s2 = copy.deepcopy(students)
print(s2)
print(s2 is students)