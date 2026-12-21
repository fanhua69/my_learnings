s1 = {1,2,3,4,5}
s2 = {3,4,5,6,7}

try:
    try:
        s1.remove(0)
    except KeyError as k:
        print("Key Error")
        raise RuntimeError("错误") from k
        raise ValueError from KeyError
    else:
        print("errors")
    finally:
        print("Finnaly")
        print(s1)
except KeyError:
    print ("Caught agina key error:")
except ValueError:
    print("Value Error")
finally:
    print(s1)
