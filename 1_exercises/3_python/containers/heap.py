#!/usr/local/bin/python3

import sys

class MinHeap:
    def __init__ (self, maxsize):
        self.maxsize = maxsize
        self.size=0
        self.Heap=[0]*(self.maxsize+1)
        self.Heap[0]=-1*sys.maxsize
        self.FRONT=1

    # function to return the parent position  for the node pos:
    def parent(self,pos):
        return pos//2

    #return the position of the left child for node pos:
    def leftChild(self, pos):
        return 2*pos
    def rightChild(self, pos):
        return 2*pos+1

    #returns true if the passed node is a lead node:
    def isLeaf(self,pos):
        return pos*2>self.size

    #function to swap two nodes of the heap:
    def swap(self, fpos, spos):
        self.Heap[fpos], self.Heap[spos]=self.Heap[spos], self.Heap[fpos]

    #function to heapify the node at pos:
    def minHeapify(self, pos):
        #if the node is a non-leaf node and greater
        #than any of its child:
        ln      =self.leftChild(pos)
        rn      =self.rightChild(pos)
        cv      =self.Heap[pos]
        lnv     =self.Heap[ln]
        rnv     =self.Heap[rn]
        isleaf  =self.isLeaf(pos)

        if not isleaf:
            if cv > lnv or cv > rnv :
                
                #swap with the left child and heapify
                #the left child:
                if lnv  < rnv:
                    self.swap(pos,ln)
                    self.minHeapify(ln)
                else:
                    self.swap(pos, rn)
                    self.minHeapify(pos,rn)

    def insert(self, element):
        if self.size >= self.maxsize:
            return;

        self.size+=1
        self.Heap[self.size]=element
        current=self.size

        while self.Heap[current] < self.Heap[self.parent(current)]:
            self.swap(current, self.parent(current))
            current=self.parent(current)

    def Print(self):
        for i in range(1, (self.size//2)+1):
            print( "Parent:" + str(self.Heap[i]) + " Left Child:" +
                                str(self.Heap[2*i]) + ",   Right child: " +
                                str(self.Heap[2*i+1]))

    
    #function to build the min heap using 
    #the minHeapify funtion:
    def minHeap(self):
        for pos in range (self.size//2, 0, -1):
            self.minHeapify(pos)

    
    #function to remove and return the minumum
    #element from the heap:
    def remove(self):
        popped = self.Heap[self.FRONT]
        self.Heap[self.FRONT] = self.Heap[self.size]
        self.size-=1
        self.minHeapify(self.FRONT)
        return popped

#driver code:
if __name__ == "__main__":
    print('The minheap is :' )
    minHeap = MinHeap(15)
    minHeap.insert(5)
    minHeap.insert(3)
    minHeap.insert(17)
    minHeap.insert(10)
    minHeap.insert(84)
    minHeap.insert(19)
    minHeap.insert(6)
    minHeap.insert(22)
    minHeap.insert(9)
    minHeap.minHeap()

    minHeap.Print()
    print("The min val is " + str(minHeap.remove()))



