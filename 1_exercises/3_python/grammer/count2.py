
names = ["a","a","c","c","c","d"]
d={}

print(type(d))

for i in names:
	if i not in d.keys():
		d[i] = 1
	else:
		d[i] = d[i]+1	

print(d)

