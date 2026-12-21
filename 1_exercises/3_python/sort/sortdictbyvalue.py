
incomes={'apple':5600.00,'orange':3500,'banana':5000}

def by_value(item):
    return item[1]

for k,v in sorted(incomes.items(),key=lambda x: x[1], reverse= True):
    print(k,'--->', v)



