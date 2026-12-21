from queue import Queue, PriorityQueue
import time
import threading

q = Queue()

def worker(name, age):


    while True:
        print(f"{name}, age:{age} is working")
        data = q.get()
        if data == None:
            q.task_done()
            break

        print(f"name {name} got data {data}")
        time.sleep(1)
        q.task_done()

    print(f"{name}, age:{age} working is over")

for i in range(5):
    name = "david " + str(i)
    t = threading.Thread(target=worker, args = (name, i));
    t.start()


time.sleep(2)

for i in range(15):
    q.put(i*10)



q.join()

for i in range(5):
    q.put(None)



print("work all is done")







