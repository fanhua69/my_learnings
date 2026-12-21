
class Person:
	def __init__(self,fname):
		self.firstname=fname
	def printname(self):
		print(self.firstname)

class Student(Person):
	il = 5
	age = 5
	sex = "asd"


s = Student("Mike")
s.printname()
print(s.age)
print(s.sex)

print("david".upper())



