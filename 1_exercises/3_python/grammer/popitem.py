
d={1:"j", 2:"k", 3:"l"}
while True:

    try:
        item=d.popitem()
        print(item)
    except KeyError:
        print("no more items")
        break



