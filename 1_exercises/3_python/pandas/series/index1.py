import pandas as pd

s=pd.Series([1,2,3,4,5],index=['a','b','c','d','e'])
s2=pd.Series([10,20,30,40,50],index=['c1','d1','e1','f','g'])

s3=s+s2
s3.iloc[0] = 12345
s4=s3.bfill()
print(s4)
