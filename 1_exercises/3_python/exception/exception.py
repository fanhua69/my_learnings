
class Error(Exception):
    pass

class ValueTooSmallError(Error):
    pass

class ValueTooLargeError(Error):
    pass


number = 10

while True:
    try:
        i_num=int(input("enter a number:"))
        if i_num < number:
            raise ValueTooSmallError
        elif i_num > number:
            raise ValueTooLargeError
        break
    except ValueTooSmallError:
        print("This value is too small, try agian! -- ", i_num)
        print()
    except ValueTooLargeError:
        print("This value is too large, try again! -- ", i_num)
        print()
    except:
        print("something is wrong")


print("Congatulations! You guessed the number!")
