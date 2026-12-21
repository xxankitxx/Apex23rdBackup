"""16 Dec: are the summit study's December trades the live books' own trades? Read-only, idle priority."""
import ctypes, json, os, time
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__))
hm = lambda t: time.strftime("%H:%M:%S", time.gmtime(float(t) + 19800))
O = json.load(open(os.path.join(HERE, "ivoff.json")))
rows = [r for r in O["summit"]["refill"]["rows"] if r["day"] >= "2026-12-01"]; BOOKS = {r["book"] for r in rows}
cache = {}; tot = miss = 0; bb = {}
for r in rows:
    d = r["day"]
    if d not in cache:
        J = json.load(open(os.path.join(ROOT, "data", "paper", d + ".json"), encoding="utf-8"))
        cache[d] = {b: (J.get(b) or {}).get("trades") or [] for b in BOOKS}; del J
    m = [t for t in cache[d][r["book"]] if abs(float(t["t_in"]) - float(r["t_in"])) < 2 and t["rr"] == r["side"] and float(t["strike"]) == float(r["strike"])]
    same = bool(m) and abs(float(m[0]["entry"]) - r["entry"]) < 0.01 and abs(float(m[0]["exit"]) - r["exit"]) < 0.01
    tot += 1; miss += not same; b = bb.setdefault(r["book"], [0, 0, 0.0]); b[0] += 1; b[1] += r["pnl_rs"] <= 0; b[2] += r["pnl_rs"]
    if not same or d == "2026-12-08":
        print(d, hm(r["t_in"]), hm(r["t_out"]), r["book"], r["side"], int(r["strike"]), r["entry"], r["exit"], f"{r['ret_pct']:+.1f}%", r["pnl_rs"], str(r["reason"])[:16],
              "LIVE SAME" if same else ("LIVE DIFFERENT " + (str((m[0]["entry"], m[0]["exit"], str(m[0].get("reason"))[:16])) if m else "no such live trade")))
print("december summit trades", tot, "| not matching the live book trade", miss)
print({k: (v[0], v[1], round(v[2])) for k, v in bb.items()})
