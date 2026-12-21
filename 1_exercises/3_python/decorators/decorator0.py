


def dec_fun(fun_ori):
    def wrapper():
        print("dec_func 1")
        fun_ori()
        print("dec_func 2")
    
    return wrapper

@dec_fun
def fun1():
    print("orginal function")


fun1()
