"""16 Dec: the Leader trades that come back with iv_line off - how high did each one's bid go before it was sold?
Read-only on data/. Runs at idle priority (market hours).  py -3.13 research/summit16dec/ivoff_peaks.py"""
import ctypes, json, os, sys, time
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"; t0 = time.time()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import numpy as np
import akit as AK
O = json.load(open(os.path.join(HERE, "ivoff.json")))
k = lambda r: (r["day"], round(float(r["t_in"])), r["side"], float(r["strike"]))
on = {k(r) for r in O["summit"]["refill"]["rows"]}
add = [r for r in O["summit_iv_off"]["refill"]["rows"] if k(r) not in on]
hm = lambda t: time.strftime("%H:%M", time.gmtime(float(t) + 19800)); out = []
for r in add:
    src = AK._D.get(r["day"]) or AK._N.get(r["day"]) or {}
    tr = (src.get("books") or {}).get(r["book"]) or []
    m = [t for t in tr if abs(float(t["t_in"]) - float(r["t_in"])) < 2 and t["rr"] == r["side"] and float(t["strike"]) == float(r["strike"])]
    row = {"day": r["day"], "in": hm(r["t_in"]), "out": hm(r["t_out"]), "side": r["side"], "strike": int(r["strike"]), "entry": r["entry"], "exit": r["exit"], "ret_pct": r["ret_pct"]}
    b = AK.path(r["day"], m[0]) if m else None
    if b is None: row["path"] = False; out.append(row); continue
    e = float(r["entry"]); n = int(round(float(r["t_out"]) - float(r["t_in"]))); seg = np.asarray(b[:max(1, min(n, len(b)))], float)
    ok = np.isfinite(seg); row["secs"] = int(n); row["seen"] = int(ok.sum())
    if ok.any():
        i = int(np.nanargmax(seg)); row["peak_bid"] = round(float(seg[i]), 2); row["peak_pct"] = round(100 * (seg[i] / e - 1), 1); row["peak_min"] = round(i / 60, 1)
        for x in (3, 5):
            hit = np.where(ok & (seg >= e * (1 + x / 100)))[0]; row[f"hit{x}_min"] = round(int(hit[0]) / 60, 1) if len(hit) else None
    out.append(row)
json.dump(out, open(os.path.join(HERE, "ivoff_peaks.json"), "w"), indent=1, default=str)
for r in out: print(r)
print("secs", round(time.time() - t0))
