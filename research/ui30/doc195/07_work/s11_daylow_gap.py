"""Does the OLD class miss a day low that is broken slowly? Smallest possible demonstration, then 24 December."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, tempfile
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"
sys.path.insert(0, "D:/ApexOptions")
from apex.engine import strike_levels as old
def feed(prices, t0=1_000_020.0):
    sl = old.StrikeLevels("2026-10-23"); ev = []
    for i, p in enumerate(prices): ev += sl.add(t0 + i, "K", p, 600)
    return [(e["label"], e["dir"], e["level"], e["px"]) for e in ev]
rise = [100.0] * 5 + [100 + .02 * i for i in range(400)]            # the low 100 was set at the start and stood over 6 minutes
print("one jump from 103 to 98      :", feed(rise + [103.0, 98.0]))
print("a slide 103 .. 98 in 0.2 steps:", feed(rise + [103 - .2 * i for i in range(26)]))
