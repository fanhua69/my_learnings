

def cut_binary_string(s:str)->int:
    n = 0
    for i in range(1, len(s)):
        if s[i] != s[i-1]:
            n+=1
    return n


print(cut_binary_string("1110001100111"))
print(cut_binary_string(""))



def checkone(n):
    N = 0
    while n:
        n&=(n-1)
        N+=1
    return N

n = 0o777
print(checkone(n))
print(bin(n))
print(n)

