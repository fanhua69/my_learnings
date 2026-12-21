import random

print(random.random())

for i in range(110):
    print(i, random.uniform(10,20))


for i in range(100):
    print(i, random.normalvariate(10,0.1));

for i in range(10):
    print(i, random.randint(1,6))


l = ["rock", "sicisre", "cloth"]
for i in range(10):
    print(random.choice(l))


t = 1,
print(t)
print(type(t))
t=(10)
print(type(t))