
import numpy as np
import pandas as pd
print(pd.__version__)
print(pd.__file__)

data = {'name': ['Alice', 'Bob','Charlie','Ada'],
        'age': [23,23,33,45]}

df = pd.DataFrame(data)

print(df)

print(df['age'].mean())
print(df[df['age'] == 23])
print(df.sort_values('name'))

s = pd.Series([5,2.5,2,3,3,4,1],index=['h','j','a','b','c','f','g'])
print(type(s))
print(s)
l=list(s)
print(type(l))
print(l)

print(s[2])
print("Index:", s.index)
print("Values:", s.values)
print("name:", s.name)
print("dtype:", s.dtype)
print("shape:", s.shape)
print("ndim:",s.ndim)

print("head:", s.head(3))
print("tail:", s.tail(4))
print("sample:", s.sample(2))
print("info:", s.info())
print("memery_usage:", s.memory_usage())
print("sum:",s.sum())
print("mean:", s.mean())
print("median:", s.median())
print("std:",s.std())
print("var:",s.var())
print("min:",s.min())
print("max:",s.max())
print("idxmin:",s.idxmin())
print("idxmax:",s.idxmax())
print("mode:",s.mode())
print("abs:",s.abs())
print("cumsum:",s.cumsum())
print("cumprod:",s.cumprod())
print("cummin:", s.cummin())
print("cummax:", s.cummax())

s2=pd.Series([2,3,4,5,6,7,8,9])
print("corr:", s.corr(s2))
print("cov:",s.cov(s2))


# Indexing and Selection
print("loc:", s.loc['a'])
print("iloc:", s.iloc[2])
print("loc a:f", s.loc['a':'f'])
f = s.loc['a':'b']
print(type(f))
print(list(f))

print("at:", s.at['c'])
print("iat")

print("get:", s.get('a'))

# Transformation & mapping:
print("map:", s.map(lambda x: x * 2))
print("map with dict:", s.map({1:'a', 2:'b', 3:'c', 3:'d'}))

def ff(x):
    return x + 3

print("apply:", s.apply(ff))
print("replace:", s.replace(1,2))
print("where:", s.where(lambda x : x > 2))
print("mask:", s.mask(lambda x : x > 2, 10))
print("clip:", s.clip(3,4))
print("round:",s.round(2))

# Sorting and Ranking:
print("sort_values:", s.sort_values())
print("sort_index:", s.sort_index())
print("ori s:", s)
print("rank max:", s.rank(method='max'))
print("rank min:", s.rank(method='min'))

#String operations:
ss=s.astype(str)
print("str.lower:\n", ss.str.lower())
print("str.upper:\n", ss.str.upper())
print("str.strip:", ss.str.strip())
print("str.contains:", ss.str.contains('2'))
print("str.replace:", ss.str.replace('2','Z'))
print("std.len:", ss.str.len())
print("std.split:", ss.str.split('.'))
print("str.startswith:", ss.str.startswith('2'))
print("str.endswith:", ss.str.endswith('2'))


# DataTime Accesssor
sd = pd.Series(["2025-01-11","2023-01-22"])
sdd=pd.to_datetime(sd)
print("dt:", sdd)
print("type of dt:", type(sdd))
print("type of dt[0]:", type(sdd[0]))
print("str dt:", str(sdd))

print("dt.year:", sdd.dt.year)
print("dt.month, dt.day, dt.hour, dt.minute, dt.second:", sdd.dt.year, sdd.dt.month, sdd.dt.day, sdd.dt.hour, sdd.dt.minute, sdd.dt.second)
sdd = pd.to_datetime(sd)
print("dt.weekday", sdd.dt.weekday)
print("dt.date:", sdd.dt.date)
print("dt.normalize():",sdd.dt.normalize())

# Logical and Boolean
print("All:", ss.all())
print("Any:", ss.any())
print("ss:", ss)
ss=pd.Series([1,2,3,4, np.nan])
print("isin:", ss.isin([1,2,3,4]))
print("isna():", ss.isna())
print("notna():", ss.notna())

ss=pd.Series([1,2,2,2, np.nan])
print("duplicated:", ss.duplicated())
print("between :", ss.between(1,1))

# Cleaning and Missing Data
print("fillna:", ss.fillna(12))

ss=pd.Series([1,2,3,4, np.nan])
print("dropna:", ss.dropna())

ss=pd.Series([1,2,3,4, np.nan, 6])
print("interpolate:", ss.interpolate())


# Combining and Joining:
ss2=pd.Series([7,8,9,10,11])
print("concat:", pd.concat([ss,ss2]))

print("version:", pd.__version__)

print("Combine:", ss.combine(ss2, max))
print("combine first:", ss.combine_first(ss2))

# Utility and Conversion
print("astype:", ss2.astype(float))
print("to_list:", ss2.to_list())
print("to_numpy:", ss2.to_numpy())
print("to_dict:", ss2.to_dict())
ss3 = ss2.copy()
print("after copy:", ss3)

print("pipe:", ss2.pipe(lambda x : x * 2))
print("chain pipe:", ss2.pipe(lambda x : x * 2).pipe(lambda x: x + 1))

def add_and_multiply(series, add_val, multi_val):
    return (series + add_val) * multi_val
s=pd.Series([1,2,3])
result = s.pipe(add_and_multiply, 2, 10).pipe(add_and_multiply, 11,5)
print("pipe with arguments:", result)

s=pd.Series([10,20,30], index = ['a','b','c'])
sr = s.rename({'a': 'x', 'b':'y'})
print("renames:", sr)

s=pd.Series([1,2,3], name = "old_name")
sr = s.rename("new_name")
print("rename series name :", sr)

s.rename("new_name", inplace = True)
print("renames:", s)
