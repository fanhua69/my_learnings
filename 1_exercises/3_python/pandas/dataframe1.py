
import pandas as pd
import matplotlib.pyplot as plt

d = {"a": [11,22,33], "b": [21,31,41], "c": [31,41,51]}
print(d)
d["d"] = [41,51,61];

df=pd.DataFrame(d)
print(df.iloc[0])
print(df.iloc[1])

print(df)

print(df['c'])
df.plot(x='a',y=['b','c','d'])
df.T.plot()
plt.show()
