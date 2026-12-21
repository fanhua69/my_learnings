import os

folder = os.path.dirname(__file__)
file   = os.path.join(folder, "numbers.txt")
print("current working folder:" , os.getcwd())


def read_numbers(file_path):
    with open(file_path) as f:
        for line in f:
            yield int(line.strip())

def filter_even(numbers):
    for n in numbers:
        if n % 2 == 0:
            yield n

def square_numbers(numbers):
    for n in numbers:
        yield n * n

nums = read_numbers(file)
evens = filter_even(nums)
squares=square_numbers(evens)

for num in squares:
    print(num)

folder = os.path.dirname(__file__)
file = os.path.join(folder, "sdfds")
print(file)
