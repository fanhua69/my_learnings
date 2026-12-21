#!/usr/local/bin/python3

def myf(*p):
    print (len(p))
    print(type(p))
    for i in range(len(p)):
        print(p[i])


myf(1, 2, 3, 4, 5)

