

import re
import json

def checklog(filename: str):
    d = {}
    pattern=r"^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2},\d{3})\s+(\w+)\s+(.*)"
    with open(filename) as f:
        for line in f:
            print (line)
            match = re.match(pattern, line)
            if match:
                print("Date:", match.group(1))
                print("Time:", match.group(2))
                print("level:", match.group(3))
                print("Rest:", match.group(4))
                d[match.group(3)] = d.get(match.group(3), 0 ) + 1

    return d

def write_json(d: dict[str, int], filename: str):
    c = ",\n".join([f"\"{k}\":{v}" for k, v in d.items()])
    cc = "{\n" + c + "\n}\n"

    with open(filename, "w") as f:
        f.write(cc)
        

def write_json(d:dict[str,int], filename: str):
    with open (filename, "w") as f:
        json.dump(d,f, indent =4 )
    

def read_json(filename:str):
    with open(filename) as f:
        d = json.load(f)
    return d

d = checklog("access.log")

jf = "report.json"
write_json(d, jf)
d = read_json(jf)
print(d)
