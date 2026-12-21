

import re

def check_log(filename:str):
    with open(filename) as f:
        pattern=r"^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2},\d{3})\s+(\w+)\s+(.*)$"
        for line in f:
            print(line, end="")
            match = re.match(pattern, line)
            if match:
                date, time, level, message = match.groups()
                print (date, time, level, message)

            


check_log("access.log")


