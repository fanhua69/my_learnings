
def mergesort(li):
    print("Splittin ", li)
    if len(li) > 1:
        mid=len(li)//2
        l=li[:mid]
        r=li[mid:]
        mergesort(l)
        mergesort(r)

        i=j=k=0
        while i < len(l) and j < len(r):
            if l[i] < r[j]:
                li[k]=l[i]
                i=i+1
            else:
                li[k]=r[j]
                j=j+1
            k=k+1

        while i < len(l):
            li[k]=l[i]
            i=i+1
            k=k+1

        while j < len(r):
            li[k]=r[j]
            j=j+1
            k=k+1
    print("Merging:", li)


l=[6,5,3,2,1]
mergesort(l)
print(l)
