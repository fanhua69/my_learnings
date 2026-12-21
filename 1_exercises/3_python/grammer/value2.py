
def marks(list):
	list.clear()
	list.append([11,12,13,14,15])
	print("Value inside the function:" , list)
	return list

list = [10,20]
list2 = marks(list)
print("Values out side the function:" , list)
print("new list 2: " ,list2)


