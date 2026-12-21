import sys
print(sys.executable)
print(sys.getfilesystemencoding())

try:
    1 / 0
except Exception as e:
    print("exc_info:", sys.exc_info())
    print("e:", e)
    print("e.args:", e.args)
    print("type(e):", type(e))

else:
    pass
finally:
    pass



sys.exit(123)
