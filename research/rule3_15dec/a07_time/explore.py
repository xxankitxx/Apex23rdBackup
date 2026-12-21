import os, sys, json, time
os.environ["APEX_PORT"] = "8987"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import r3kit as R
import numpy as np
t0 = time.time()
by, ref = R.run(None)
sc = R.K.evaluate(by)
print(R.K.line("four", sc)); print(time.time() - t0)
print(list(sc.keys())); print(sc["all36"]); print(len(R.K.DAYS), R.K.DAYS[:3], R.K.DAYS[-3:])
d = R.K.DAYS[5]; tr = by[d]
print(json.dumps(tr[0], default=str)[:1500])
D = R.fl(d); print({k: (getattr(v, "shape", v) if hasattr(v, "shape") else str(v)[:60]) for k, v in D.items()})
print(D["fwd"][:5], D["fmid"][:5], D["t_open"])
src = R.L.C.load()[d]["books"]["ts_c20_9y"][0]; print(json.dumps(src, default=str)[:2500])
print(sc["day_by_day"][:2] if isinstance(sc["day_by_day"], list) else list(sc["day_by_day"].items())[:2])
print(sc["ledger"][:2])
