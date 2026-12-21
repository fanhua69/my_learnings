

def repeat(n):
    def decorator(func):
        def wrapper():
           for _ in range(n):
              func()

        return wrapper
  
    return decorator

@repeat(3)
def greet():
    print("Hello!")

greet()

# Output: Hello! Hello! Hello!

def repeat(func, n):  # This is the factory
    def decorator(func, n):  # This is the actual decorator
        for _ in range(n):
            func()
    return decorator


items= ("x1", "x2", "x3", "adsfa", "1234")
d = { i : item for i , item in enumerate(items)}
print(d)