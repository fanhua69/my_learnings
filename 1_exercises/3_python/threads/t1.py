import threading
def cpu_task(id):
    x = 0
    for i in range(10**7):
        x += i
    print(x, id)

threads = [threading.Thread(target = cpu_task, args = (i,) ) for i in range(4)]
for t in threads:
    t.start()

for t in threads:
    t.join()
