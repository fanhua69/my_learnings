
class car() :
	def __init__(self, *args):
		self.speed = args[0]
		self.color = args[1]
	
audi = car(200,'red','sdfsd')
bmw = car(250, 'black')
mb = car(190, 'white')

print (audi.color)
print (bmw.speed)


