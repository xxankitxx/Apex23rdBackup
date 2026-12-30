"""Lead: the pair's first signal of the day, only on expiry day and its eve, sold at +10 % after charges. Does a stop help? All stops shown."""
import sys, json, re, pickle, sqlite3, numpy as np, collections
from datetime import datetime
R = "D:/ApexOptions/research/"; sys.path.insert(0, R + "fewest30dec"); s = open(R + "windays30dec/older.py", encoding="utf-8").read(); exec(s[:s.index("def oneday")])
ST = {f"stop -{x}" if x else "no stop": (10, x, 0, 0, 1) for x in (0, 20, 30, 40, 50, 60)}; EX.clear(); EX.update(ST); con = sqlite3.connect(DB, uri=True); old = []
for l in open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8"):
    j = json.loads(l)
    if j["day"] >= "2026-10-17" or "skip" in j: continue
    k = int(np.busday_count(j["day"], j["exp"])); t = sorted((t["i"], n, t) for n, b in enumerate(("apex_edge", "spot_orb45")) for t in j.get(b + ":path") or [])[:1] 
    if k <= 1 and t: t = [t[0][2]]; old.append((j["day"], k, t[0]["rr"], [x[0] for x in exits(bars(con, j["exp"], t[0]["K"], "call" if t[0]["rr"] == "CE" else "put", j["day"])[0], t[0]["i"], t[0]["o"], t[0]["e"], t[0]["ret"])], t[0]["i"]))
b = open(R + "windays30dec/build.py", encoding="utf-8").read(); exec(b[b.index("def first(c)"):b.index("def day(a)")].replace("FEE", ".30")); import conditions as C
ob = pickle.load(open(R + "loss30/orb_right.pkl", "rb")); new = []
for d in C.days:
    if not (C.W[d]["exp"] or C.W[d]["eve"]): continue
    t0 = datetime.fromisoformat(d + "T09:15:00+05:30").timestamp(); q = sorted(((t["t_in"], n, t) for n, x in enumerate(("apex_edge", "spot_orb45")) for t in C.D[d].get(x) or []), key=lambda v: v[:2])
    if not q: print("no signal", d); continue
    t = q[0][2]; i = int(t["t_in"] - t0); K = t.get("strike") or next(o["strike"] for o in ob if o["day"] == d and o["rr"] == t["rr"] and abs(o["a"] - 900 - i) < 2)
    z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); k = list(z["K"]).index(int(K)); c = 0 if t["rr"] == "CE" else 1; bid, ask = z["bid"][:, k, c], z["ask"][:, k, c].copy()
    if not ask[i] > 0: a0 = [x for x in ask[i:i + 30] if x > 0]; print("  ask missing at the fill second", d, t["rr"], K, "recorded entry", t.get("entry"), "next ask", a0[:1]); ask[i] = t.get("entry") or (a0 or [np.nan])[0]
    p = price(bid, ask, i, i + 60)
    if p is None: print("  NOT PRICED", d, t["rr"], K, i, np.isfinite(bid[i:]).sum()); continue
    new.append((d, 0 if C.W[d]["exp"] else 1, t["rr"], [x[0] for x in p], i)); print(d, "expiry" if C.W[d]["exp"] else "eve   ", t["rr"], f"{(i+33300)//3600:02}:{(i+33300)%3600//60:02}", "held min", (p[0][1] - i) // 60, " ".join(f"{x[0]:+.0f}" for x in p), "| lowest on the way %.0f %%" % (100 * np.nanmin(np.where(z["bid"][i:p[0][1] + 1, k, c] > 0, z["bid"][i:p[0][1] + 1, k, c], np.nan)) / ask[i] - 100))
rg = np.random.default_rng(1)
for x, n in enumerate(ST):
    for nm, S in (("older", old), ("recent", new), ("both", old + new)):
        v = np.array([r[3][x] for r in S]); m = v[rg.integers(0, len(v), (5000, len(v)))].mean(1); g = np.cumprod(1 + np.clip(v, -100, None) / 100); print(f"{n:9} {nm:6} won {(v>0).sum():3} of {len(v):3} ({100*(v>0).mean():3.0f} %) {v.mean():+5.2f} a day traded (range {np.percentile(m,5):+.2f} to {np.percentile(m,95):+.2f}) sum Rs lakh {v.sum()/100:+6.2f} worst {v.min():+.0f} avg loss {v[v<=0].mean() if (v<=0).any() else 0:+.0f} | 1 lakh growing: {g[-1]:.2f} lakh")
pickle.dump(dict(old=old, new=new, stops=list(ST)), open(R + "windays30dec/lead.pkl", "wb"))
l = [i for i, r in enumerate(old) if r[3][0] > 0]; run = best = 0
for r in old: run = run + 1 if r[3][0] > 0 else 0; best = max(best, run)
print("longest winning run in the older years:", best, "| losses fell on", [(r[0], round(r[3][0])) for r in old if r[3][0] <= 0][-12:])
