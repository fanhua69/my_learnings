
class Computer:
    def __init__(self):
        self.__maxprice=900

    def sell(self):
        print("Selling price: {}".format(self.__maxprice))

    def setMaxPrice(self,price):
        self.__maxprice=price

try:
    c=Computer()
    c.sell()

    c.__maxprice=31000
    c.sell()

    c.setMaxPrice(2000)
    c.sell()
except:
    print("Error")

