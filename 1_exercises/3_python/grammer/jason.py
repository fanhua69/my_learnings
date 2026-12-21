import json
# some json:
x = '{"name":"John", "age":30, "city":"New york"}'

#parse x:
y = json.loads(x)

print(y["age"])

print(y["name"])

for items in y.values():
    print(items)


x = ('key1', 'key2','key3')
y = 0

thisdict = dict.fromkeys(x,y)

print(thisdict)
