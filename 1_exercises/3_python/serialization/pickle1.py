
import pickle
import json


data = {'name': 'Alice', 'age': 30, 'skills': ['Python', 'ML']}

with open('data.pkl', 'wb') as f:
    pickle.dump(data, f)

with open('data.pkl', 'rb') as f:
    loaded_data = pickle.load(f)

print(loaded_data)

class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

p = Person("Alice", 33)

with open ("person.pkl", "wb") as f:
    pickle.dump(p, f)

with open("person.pkl", "rb") as f:
    loaded_p = pickle.load(f)

print (loaded_p.name)

