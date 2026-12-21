
def bs(li, item):
    first = 0
    last = len(li)-1
    found = False
    while (first <= last and not found):
        mid = (first+last) //2
        if li[mid]==item:
            found = True
            break
        else:
            if item < li[mid]:
                last=mid-1
            else:
                first = mid+1
    return found



l = [1,2,3,4]
print(bs(l,3))
print(bs(l,-1))
print(bs(l,10))




