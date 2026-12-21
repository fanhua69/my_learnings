
def find(phonebook, name):
    for n in phonebook.keys():
        if n == name:
            return phonebook[n]
    return None


phonebook={"Jone":"123", "me":"21443"}


print(find(phonebook,"Jone"))


