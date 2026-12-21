class Command:
    START = "start"
    STOP = "stop"

    def __init__(self):
        self.START = "self_start"
        self.STOP = "self_stop"



print(type.__bases__)
print(type.__bases__[0].__bases__)
print(type.__mro__)
print(type(object.__bases__))