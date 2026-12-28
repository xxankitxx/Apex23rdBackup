# Does the sender's last line work on the engine's real snapshot type?
import numpy as np
from apex.table import ROW_DTYPE, copy_rows
import inspect
a = np.zeros(512, ROW_DTYPE)
print("itemsize", ROW_DTYPE.itemsize, "bytes", a.nbytes)
try:
    mv = memoryview(a).cast("B")
    print("cast ok", len(mv))
except Exception as e:
    print("cast FAILED", type(e).__name__, e)
print(inspect.getsource(copy_rows))
