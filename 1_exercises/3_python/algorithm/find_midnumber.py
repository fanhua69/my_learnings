#5. 最近 K 个数的中位数
#设计一个结构，支持：
#add(x)
#查询最近 K 个元素的 中位数
#K 固定。
#提示：双堆 + 滑动窗口。

#中位数（median）是统计学里的一个概念，用来表示一组数的“中间位置”的数值。
#给一组 有序 的数据：
#奇数个数值 → 中位数就是正中间的那个数
#偶数个数值 → 中位数是中间两个数的平均值
#中位数就是“排好序后正中间的数”，如果中间有两个，就取它们平均值。

import heapq

#def find_mid_for_K(K:int)->int:
#    if K % 2 == 0:



h1 = []
heapq.heappush(h1,1)
heapq.heappush(h1,2)
heapq.heappush(h1,3)
heapq.heappush(h1, 4)
print(len(h1))


