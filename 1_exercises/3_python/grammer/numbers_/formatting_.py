

import sys

original_stdout = sys.stdout

try:
    with open("output.txt", "w", encoding="utf-8") as f:
        sys.stdout = f
        print("This goes to a file.")
finally:
    sys.stdout = original_stdout

print("This goes to the terminal.")