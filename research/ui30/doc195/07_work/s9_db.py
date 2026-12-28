import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sqlite3
c = sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1", uri=True)
for n, s in c.execute("select name, sql from sqlite_master where type in ('table','index')"): print(n, "|", (s or "")[:300])
for t in [r[0] for r in c.execute("select name from sqlite_master where type='table'")]:
    print(t, [r for r in c.execute(f"select * from {t} limit 2")])
