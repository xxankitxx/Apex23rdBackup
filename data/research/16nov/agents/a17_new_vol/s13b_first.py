"""s13b: the first second with a forward on each session (the class's start-of-day gap handling was fixed mid-run:
sessions whose first seconds have no forward had to be re-played for ch_break; see log_s13_fix_5_6.txt)."""
import numpy as np
import common as C
for day in C.DAYS:
    D = C.load(day)
    ok = np.flatnonzero(np.isfinite(D["fwd"]))
    print(day, "first forward at row", int(ok[0]), "| rows without a forward in the first 20 min:", int((~np.isfinite(D["fwd"][:1200])).sum()))
