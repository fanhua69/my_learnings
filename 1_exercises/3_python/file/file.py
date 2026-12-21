
with open ("t.txt") as f:
    for line in f.readlines():
        print (line)
    f.close()

with open("t.txt") as f:
    for i in range (0,5):
        s=f.readline()
        print(s)
    f.close()

with open("t2.txt","w") as f:
    f.write("1 apple 1.21\n")
    f.write("2 pear 3.22\n")
    f.write("3 orange 5.43\n")
    f.close()

with open("t.txt","r") as f:
    s=f.read(10)
    print("10 position:",f.tell())
    f.seek(0)
    print("begn position:",f.tell())
    f.read(13)
    print("13 position:",f.tell())
    print(s)
    print(f.read(10))
    print(f.read())
    f.close()

with open("t.txt","r") as f:
    for line in f:
        print(line)
    f.close()

with open("t2.txt","r") as file:
    print(file.readable())
    print(file.fileno())
