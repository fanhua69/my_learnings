import sys
print(sys.stdin.fileno())
print(sys.stdout.fileno())
print(sys.stderr.fileno())

a = 1
b = 2

n = (a := 10)
print(n)

for i in range(10):
    print(f"data: {i:>10}")

try:
    res = 10/0
except ZeroDivisionError:
    print("Devided by zero")
else:
    print("no division error")
finally:
    print("finished")
try:
    age = a + b
    print ("Good plus")
except ValueError:
    print('Error plus')
    print ("invalid input")

print('result:', age)

age = 29
category = "Adult" if age >= 18 else "Minor"



line = sys.stdin.readline()
print("you entered:", line)

print("hello ,python!", file = sys.stdout)
print("error message:" , file = sys.stderr)

with open("1.txt", "w") as f:
    print("sadf", "cc", "dd", sep = ",", end = "AAA", flush = False, file = f)

print(f"my name is {age}")
print(f"ma name is [{age:<10}]")
print(f"ma name is [{age:>}]")
print(f"ma name is [{age:^10}]")

number = 1234567890
print(f"{number:,} is the number")