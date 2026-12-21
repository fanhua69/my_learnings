
def print_msg(msg):
	def printer():
		msg.join("sdfsd")
		print(msg)

	return printer

another = print_msg("Hello")

another()

