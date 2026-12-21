

def find_max_sub(l:list, k:int)->[]:
    
    left=0
    right = 0
    ws = 0
    maxsuml = []
    while right < len(l):
        ws+=l[right]
        while ws > k:
            ws-=l[left]
            left+=1

        if right - left + 1 > len(maxsuml):
            maxsuml=l[left:right + 1]

        right+=1

    return maxsuml


l=[10, 3,1,1,3,4,1,6,7,8,9]
k = 10

print(find_max_sub(l,k))

