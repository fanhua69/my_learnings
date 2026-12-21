import os
import csv
from datetime import datetime



f = os.path.join("file", "1.csv")

with open(f,newline='',encoding='utf-8') as fo:

    reader = csv.reader(fo)
    row = next(reader)
    for row in reader:
        print(row)
        if row[7]:
            d = datetime.strptime(row[7],'%Y-%m-%d')
            print(d)
