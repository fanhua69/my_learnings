from collections import deque
from typing import List

class sliding_window():
    def __init__(self, maxsize):
        self.q = deque(maxlen = maxsize)

    def move(self, data):
        self.q.append(data);
        return(sum(self.q)/len(self.q))
    

w = sliding_window(3)
print(w.move(4))


    
    
    