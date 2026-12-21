
import numpy as np
import pandas as pd

data = {
    'Name'  : ['Alice', 'Bob', 'Charlie', "David"],
    'Age'   : [23, 30, 35, 45],
    'Score' : [85.5, 90.0, 95.2, 110]
}

df = pd.DataFrame(data)

print(type(df))
print("DataFrame:", df)

print("type of values:", type(df.values))
print("values:", df.values)

d1=df.to_numpy()
print("to_numpy type:", type(d1))
print("to_numpy data:", d1)

print("data types per column:", df.dtypes)
print(".index:", df.index)
print(".columns:", df.columns)
print(".dtypes:", df.dtypes)

# Common methods:
print("head:", df.head(2))
print("tail:", df.tail(2))
print("info:")
print("info:", df.info())
print("describe:", df.describe())
print("value_counts:", df.value_counts())
print("isnull().sum()", df.isnull().sum())

#Clean data
print("dropna:", df.dropna())
print("fillna:", df.fillna(12))
print("replace:", df.replace('?', np.nan))
print("astype:", df.astype({'Age': 'float32'}))

# Adding and removing:
df['new_col'] = df['Age'] + 2
print("new_col df:", df)
df2 = df.drop('new_col', axis = 1);
print("drop:", df2)
df3 = df.drop(1, axis = 0)
print("drop:", df3)
df.insert(1, 'C', df['Age']  * 2)
print("insert:", df)

print("row2 :", df.loc[2])
print("len:", len(df))
new_row={'Name':"Smith", "Age": 23, "Score": 90}
df.loc[len(df)] = new_row
print("new row:", df)
new_row2=pd.DataFrame([new_row])
df = pd.concat([df.iloc[:1], new_row2, df[1:]])
df = df.reset_index()
print("insered row:", df)
df = df.reset_index(drop=True)
print("insered row:", df)
print(df.describe())

# Iterating:
print("Iterating:")
for index, row in df.iterrows():
    print(index, type(index), row['Name'], row['Age'])

for col in df:
    print("col", col, type(col), type(df[col]), df[col])

#Combining DataFrames
df2 = df.copy()
df3 = df 
print(df2 is df)
print(id(df2), id(df))
print("concat:", pd.concat([df, df2]))
print("concat axis = 1:", pd.concat([df,df2], axis = 1))

df1 = pd.DataFrame({
    'id': [1, 2, 3],
    'name': ['Alice', 'Bob', 'Charlie']
})

df2 = pd.DataFrame({
    'id': [1, 2, 4],
    'score': [90, 85, 88]
})

merged = pd.merge(df1, df2, left_on = 'id', right_on = 'id')
print(merged)