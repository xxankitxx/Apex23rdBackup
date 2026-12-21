import os, sys, time, cProfile, pstats
os.environ["APEX_PORT"] = "8990"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t0 = time.time()
import r3kit as R
print("import", round(time.time() - t0, 1))
t0 = time.time(); by, ref = R.run(None); print("first run", round(time.time() - t0, 2))
t0 = time.time(); by, ref = R.run(R.rest_rule()); print("second run", round(time.time() - t0, 2))
pr = cProfile.Profile(); pr.enable(); R.run(R.rest_rule()); pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(18)
d = R.K.DAYS[5]; allb, _ = R.L.books_for(d, None)
print(d, len(allb), list(allb)[:5])
t = allb["ts_c20_9y"]["trades"][0] if allb["ts_c20_9y"]["trades"] else None
print(sorted(t.keys()) if t else None)
print({k: t[k] for k in t if k not in ("weather_trig", "signal_trig", "weather")} if t else None)
print(R.L.C.load()[d].keys())
