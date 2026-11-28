import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
import numpy as np
for sp in ("found", "judged", "window"):
    ds = arena.sessions(sp)
    ne = [d for d in ds if arena.is_expiry(d)]
    print(sp, len(ds), "expiry", len(ne), "wx", sum(arena.has_wx(d) for d in ds), "wx expiry", sum(arena.has_wx(d) for d in ne))
ds = arena.sessions("found")
t = time.time()
ctx = arena.context(ds[10]); print("ctx s", round(time.time() - t, 2), ds[10])
print(ctx["meta"]); print("M", None if ctx["M"] is None else ctx["M"].shape)
if ctx["M"] is not None:
    print(list(ctx["M"].columns))
D = ctx["D"]; print(D["dte"], D["dte0"], D["iv"], D["expiry"], np.isfinite(D["fs"][:60]).sum())
t = time.time()
tr = arena.run_day(ctx, [(1000, "CE", "x"), (5000, "PE", "y")])
print("run_day s", round(time.time() - t, 2), tr)
m = lab1s.meta()[ds[10]]; print({k: v for k, v in m.items() if not hasattr(v, '__len__') or isinstance(v, str)})
