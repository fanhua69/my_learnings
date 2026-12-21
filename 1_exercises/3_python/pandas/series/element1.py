import pandas as pd

s1=pd.Series([10,20,30,40,50],index=['a','b','c','d','e'])
print(s1)

s10 = s1.map(lambda x: x *2)
print(s10)

mapping={10:"ten",20:"twenty"}
s20=s1.map(mapping)
print(s20)

def label(x):
    if x < 20: return "low"
    elif x < 30: return "mid"
    else: return "hight"

print(s1.map(label))
print(s1.index.map(str.upper))


