class A:
    def show(self):
        print("class A")

class B(A):
    def show(self):
        super().show()
        print("class B")

class C(B, A):
    def show(self):
        super().show()
        print("class C")

c = C()

c.show()
print(C.mro())
