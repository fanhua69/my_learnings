import re


def rep(s):
	return re.sub(r'[.:;-?]',"",s)
	
rep("...P")

sl=["1.23:123","sadf,sdf.sdaf?"]

for ss in sl:
	print(ss)
	sss = rep(ss)
	print(type(sss))
	print(sss)
