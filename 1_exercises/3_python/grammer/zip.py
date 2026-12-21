

objects=['blue','red','green']
fruits=['berry','apple','banana']


d = {key:value for key, value in zip(fruits,objects)}

print(d)


d2 = {value:key for key, value in d.items()}
print(d2)

d3 = {key:value for key, value in d.items() if key != 'apple'}

print(d3)


d4={"j":2, "k":3,"o":5}

s=sum([value for value in d4.values()])
print(s)

s2=sum(d4.values())
print(s2)

nd={k:d4[k] for k in d4.keys() - "j"}
print(nd)


d5={1:"j", 5:'jj', 2:'fff'}
print(d5)
print("sorted:", sorted(d5))
d6={k:d5[k] for k in sorted(d5)}
print(d6)

for key in sorted(d5):
    print(key, '->', d5[key])



