
import logging
logging.basicConfig(filename="sample.log", 
                    level = logging.DEBUG, 
                    format = '%(asctime)s:%(name)s:%(message)s')


num_1 = 123
num_2 = 333
logging.debug('Add: {} + {} = {} '.format(num_1, num_2, num_1 + num_2))

l=( x for x in range(1000000000))
print(type(l))

print(next(l))
print(next(l))
for n in l:
    print(n)