
f = open("t.txt","r")
i=0
while i < 5:
	print(f.readline())
	i=i+1

data = f.readlines()
for row in data:
	print("row :" ,row)
	word = row.split()
	print(type(word))
	print(word)

f.close()
