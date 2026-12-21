
import functools

def dec_hello(func):

    @functools.wraps(func)
    def wrapper(*args, **kargs):
        print("Before function:")
        func(*args, **kargs)
        print("End function")

    return wrapper



@dec_hello
def hello(name :str, say: str):
    """ This is hello note 
        line 1 note
        line 2 note
        line 3 note
        Hello note ended.
    """
    print(f"Hello! {name}, {say}")


hello(name="David", say=" how are you ?")

print (hello.__name__)
print(hello.__doc__)
