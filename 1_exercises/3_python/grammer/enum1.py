
from enum import IntEnum

class Country(IntEnum):
    Afghanistan = 1
    Albania = 2
    Algeria = 4
    Angorra = 3
    Angola = 5
    Antarctica = 6

print("The country {} is {}".format(Country.Albania.name, Country.Albania.value))

for data in Country:
    print('{:<35} = {:>45}'.format(data.name, data.value))


print('\n'.join(' '+c.name for c in sorted(Country)))

l = [3,1,3,5]
print(sorted(l))

l2=(1,6,7,8,3,4)
print(sorted(l2))

l3={2,3,4,5,1,2}
print(sorted(l3))
print(sorted(Country))

for data in sorted(Country):
    print (data.name, data.value)


l=[12,32,43,54,65,76]
print(l[Country.Albania])
print(Country.Albania.value)
print(Country.Albania.name)
