
my_list = [ {'x':2, 'y':4, 'z':8}, {'x':5, 'y':8, 'z':18},{'x':48, 'y':5, 'z':15}, 
	    {'x':12,'y':21,'z':2}]

print("n_list:", str(my_list))

s = [d for d in my_list if d['z'] > 12]

print("selected :", str(s))

dd={"J":1, "K":2}
def findDict(d, k):
    for key in d.keys():
        if key== "J":
            return d[key]

print(findDict(dd, "J"))

def findDict2(d, k2):
    for k , d in d.items():
        if k == k2:
            return d;




print(dd)
del dd["J"]
print("after deletion:", dd)


