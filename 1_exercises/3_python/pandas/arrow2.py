

import pandas as pd

# Create Series explicitly with PyArrow string storage
s = pd.Series(['a', 'b', 'c', 'd'], dtype="string[pyarrow]")
print("Series with pyarrow backend:")
print(s)
print()

# Set backend BEFORE creating DataFrame
pd.options.mode.dtype_backend = "pyarrow"

# This DataFrame will now use pyarrow string dtype
df = pd.DataFrame({'col': ['x', 'y', 'z']})
print("DataFrame dtypes with pyarrow backend:")
print(df.dtypes)
