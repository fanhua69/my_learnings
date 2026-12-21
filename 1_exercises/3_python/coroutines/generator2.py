
def read_log_lines(filepath):
    with open(filepath) as f:
        for line in f:
            yield line.strip()

for line in read_log_lines("words.txt"):
    print (line)
