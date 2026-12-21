
def add(f : int, t : int)->int:
    s = 0
    i = f
    while (i < t):
        s = s + i
        i = i + 1

    return s


N = add (1,100)

print ("N=",N)

