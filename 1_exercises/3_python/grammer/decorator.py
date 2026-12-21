#!/usr/local/bin/python3

def uppercase_decorator(function):
    def wrapper():
        func = function()
        print(type(func))
        print(func)

        make_uppercase = func.upper()
        return make_uppercase
    return wrapper


def say_hi():
    return "hello world"

decorate = uppercase_decorator(say_hi)
s=decorate()
print(s)


