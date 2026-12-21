

import re

def checkcount(filename: str, top_n: int) -> dict[str, int]:

    try:
        d = dict()
        with open(filename) as f:
            for line in f:
                print("Line:", line, end="")
                for x in re.split(r"[ ,\n]+", line):
                    if x:
                        d[x]=d.get(x, 0) + 1

    except FileNotFoundError:
        print("File not found")
        pass
    except Exception as e:
        print(type(e).__name__)
        print(e)
        pass
    else:
        pass
    finally:
        print("Finally")
        pass

    d = sorted(d.items(), key = lambda x : x[1], reverse = True)

    return d[:top_n]


filename = input("Enter a file name:")

d = checkcount(filename, 15)

print(d)
                

