

import re

def checklog(filename:str):
    
    with open(filename) as f:
        pattern = r"^(\d{4}-\d{2}-\d{2})(.*)"
        for line in f:
            match = re.match(pattern, line)
            if match:
                print("Date:", match.group(1))
                print("rest:", match.group(2))


checklog("access.log")
