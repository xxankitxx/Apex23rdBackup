"""levels 00: probe meta coordinates (pc/ph/pl/open vs the session forward) on a few found days."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lab1s
days = arena.sessions("found")
print(len(days), days[0], days[-1])
m = lab1s.meta()[days[5]]
print({k: (v if not hasattr(v, '__len__') or isinstance(v, str) else (type(v).__name__, len(v))) for k, v in m.items()})
for d in days[5:9]:
    t = time.time()
    c = arena.context(d)
    if c is None:
        print(d, None); continue
    D = c["D"]; me = c["meta"]
    fs = D["fs"]
    print(d, "ctx %.1fs" % (time.time() - t), "dte", D["dte"], "fs0 %.1f fs_end %.1f hi %.1f lo %.1f" % (fs[60], fs[-2], np.nanmax(fs), np.nanmin(fs)),
          {k: (round(v, 1) if isinstance(v, (int, float)) and v is not None else v) for k, v in me.items()},
          "M", None if c["M"] is None else c["M"].shape)
# prior-day consistency: does today's pc equal yesterday's last fs (+basis diff)?
prev = None
for d in days[10:16]:
    c = arena.context(d)
    if c is None: continue
    m = lab1s.meta()[d]
    print(d, "pc", m.get("pc"), "basis", m.get("basis"), "o0", m["o"][0] if "o" in m else None, "open(meta-basis)", c["meta"]["open"], "fs[1]", c["D"]["fs"][1], "fs[300]", c["D"]["fs"][300])
    if prev is not None:
        print("   prev last fs", prev[0], "prev hi", prev[1], "prev lo", prev[2])
    prev = (c["D"]["fs"][-2], np.nanmax(c["D"]["fs"]), np.nanmin(c["D"]["fs"]))
