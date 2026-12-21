
import csv

def readCSV(filename: str):
    try:
        ds = []
        ps = []
        with open(filename) as f:
            d = csv.DictReader(f)
            for r in d:
                print(type(r))
                print (r)
                ds.append(r["date"])
                ps.append(r["price"])



    except Exception as e:
        print(e)
    finally:
        print("done")

    return d



filename = "stock.csv"

d = readCSV(filename)
