from typing import Union

a: Union[int, str] = 12
print(a)
a = "asdfasd'"
print(a)

a: int | str = "aaaa"
print(a)