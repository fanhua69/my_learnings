import io
import tokenize

source = "result = 10 + 20"
tokens = tokenize .generate_tokens(io.StringIO(source).readline)

for token in tokens:
    print(token)