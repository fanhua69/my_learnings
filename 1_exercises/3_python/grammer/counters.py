
from collections import Counter

#print(Counter(['B','B','A','B','C','A','B','B','A','C']))

#print(Counter({'A':3, 'B':5, 'C':2}))

#print(Counter(A=3,B=5,C=2))

c = Counter(A=3,B=5,C=2)
for item in  c:
	print(type(item))
	print(item)

