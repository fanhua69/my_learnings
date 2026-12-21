
import os
fp = "1.csv"
try:
    print("current dir:" , os.path.curdir)
    print("Current cwd:", os.getcwd())
    if not os.path.exists(fp):
        base_dir = os.path.dirname(__file__)

        fp = os.path.join(base_dir, "1.csv")
    
    lines = [line for line in open(fp)]

except TypeError as e:
    print(e)

finally:
    print("file opened")



dataset = [line.strip().split(',') for line in lines]
print(dataset, end = "\n")