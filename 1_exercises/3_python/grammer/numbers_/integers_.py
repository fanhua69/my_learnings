
import sys
import math

values = [
    False,
    None,
    0,
    0.0,
    0j,
    "",
    [],
    (),
    {},
    set([1,2,3])
]

for value in values:
    print(repr(value), bool(value))
    print(str(value))

value = "Hello\nPython"
print(str(value))
print(repr(value))