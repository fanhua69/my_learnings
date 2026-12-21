
from functools import lru_cache


def find_longest_path(m:list[list])->int:
    R, C = len(m), len(m[0])
    
    @lru_cache(None)
    def find_path_length(i, j):
        rl = 0
        for ri, ci in ((i-1, j), (i+1,j), (i, j-1), (i, j+1)):
            if  0 <= ri < R and  0 <= ci < C and m[ri][ci] > m[i][j] :
                rl = max(rl, find_path_length(ri, ci))

        return rl + 1

    return max(find_path_length(i,j) for i in range(R) for j in range(C))


l = [[1,2,3],[6,5,4],[7,8,9]]


print(find_longest_path(l))