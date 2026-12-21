
from collections import defaultdict
from collections import Counter
from typing import Dict

def find_max_sub_str_same_freq(s: str) -> str:
    n = len(s)
    ans = ""
    
    for i in range(n):
        freq = [0] * 26
        for j in range(i, n):
            freq[ord(s[j]) - ord('a')] += 1
            
            # 检查当前窗口所有非零频率是否相等
            vals = [f for f in freq if f > 0]
            if vals and all(x == vals[0] for x in vals) and vals[0] > 1:
                if j - i + 1 > len(ans):
                    ans = s[i:j+1]
                    
    return ans

print(find_max_sub_str_same_freq("xyzabcabcdefabc"))


l=[2,2,2,2,2]

if l and all( x == l [0] for x in l):
    print("All same")

print(ord('a'))
print(chr(97))


