#!/usr/local/bin/python3

import sys

class MinHeap:
    def __init__ (self, maxsize):
        self.heap=[0]*maxsize
        self.size=0
        self.MAX_SIZE=maxsize
    
    def isLeaf(self, pos):
        print("isLeaf, size: ", self.size, " pos:" , pos)
        if pos >= self.size:
            return False
        elif pos*2 > self.size:
            return True
        else:
            return False

    
    def parent(self,pos):
        return (pos-1)//2

    def leftChild(self, pos):
        print("left child:pos:", pos)
        n=pos*2+1
        if n>=self.size:
            return -1
        else:
            return n

    def rightChild(self, pos):
        n=pos*2+2
        if n>= self.size:
            return -1
        else:
            return n

    def swap(self, pos1,pos2):
        self.heap[pos1], self.heap[pos2] = self.heap[pos2], self.heap[pos1]

        
    def minHeapify(self,pos):

        if pos >=self.size:
            return

        ln=self.leftChild(pos)
        rn=self.rightChild(pos)
        if ln==-1 and rn==-1:
            return

        v=self.heap[pos]
        
        if ln != -1 and rn != -1:
            lv=self.heap[ln]
            rv=self.heap[rn]
        
            if v > lv or v >rv:
                if lv < rv:
                    self.swap(pos,ln)
                    self.minHeapify(ln)
                else:
                    self.swap(pos,rn)
                    self.minHeapify(rn)
        elif rn == -1:
            lv = self.heap[ln]
            if v > lv:
                self.swap(pos,ln)
                self.minHeapify(ln)
        elif ln == -1:
            rv=self.heap[rn]
            if v > rv:
                self.swap(pos,rn)
                self.minHeapify(rn)


    def insert(self,element):
        if self.size>=self.MAX_SIZE:
            return
        else:
            self.heap[self.size]=element
            self.size+=1
            current = self.size-1
            while self.heap[current] < self.heap[self.parent(current)]:
                self.swap(current,self.parent(current))
                current=self.parent(current)

    def minHeap(self):
        for pos in range((self.size()-1)//2, -1,-1):
            self.minHeapify(pos)


    def pop(self):
        popped = self.heap[0]
        self.heap[0]=self.heap[self.size-1]
        self.size-=1
        self.minHeapify(0)
        return popped



if __name__ == "__main__":
    h=MinHeap(15)
    h.insert(10)
    h.insert(9)
    h.insert(8)
    h.insert(7)
    h.insert(6)
    h.insert(5)
    h.insert(4)
    h.insert(3)
    h.insert(2)
    h.insert(1)
    while h.size>0:
        p=h.pop()
        print("minimum is :", p)


