source= "print (10 + 20)"
code = compile ( source, "<string>", "exec")
print(type(code))