import ast

source = """
x = 10
y = 20
result = x + y
"""

tree = ast.parse(source)
print(ast.dump(tree, indent = 4))
