import threading
import time

def worker(name, age = 1 , sex="male", city = ""):
    print(f"{name} starts working")
    print (f"age:{age}, sex:{sex}, city:{city}")
    time.sleep(1)
    print(f"{name} ends working")

t1 = threading.Thread(target = worker, args = ("thread1",))
t1.start();
t1.join()

worker("david", 1, "female", city = "calgary")