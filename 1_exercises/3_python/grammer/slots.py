
class Human:
	__slots__=['name','age','sex']
	
	def __init__(self, name, age, sex):
		self.name = name
		self.age = age
		self.sex = sex

	def print(self):
		print(self.name)
		print(self.age)
		print(self.sex)

class Student (Human):
	__slots__=['grade','classname','textbook']
	def __init__(self, name, age, sex , grade, classname, textbook):
		Human.__init__(self, name, age, sex)
		self.grade = grade
		self.classname = classname
		self.textbook = textbook
	def print(self):
		Human.print(self)
		print("Grade:", self.grade)
		print("Class:", self.classname)
		print("Textbook:",self.textbook)

a=Student("John", 123, "M", "grade a", "class b", "text book c")

a.print()	
