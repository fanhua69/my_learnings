import pandas as pd

s1=pd.Series([1,2,3],index=['a','b','c'])
print(s1)

def add_mean(series, x):
    return series + series.mean() + x

result = s1.pipe(add_mean, 10)
print(result)

def shrink(series):
    return series.max()

result = s1.pipe(add_mean, 20).pipe(shrink)
print(result)
