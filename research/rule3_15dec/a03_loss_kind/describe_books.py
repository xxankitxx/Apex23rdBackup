"""big sample: every one of the 120 books' paper trades. After a book's own losing trade, its next same-side trade within 60 min."""
import lk, json, collections, time
import numpy as np
R = lk.R
t0 = time.time(); rows = []; base = []
for d in R.K.DAYS:
    allb, _ = R.L.books_for(d, None)
    for b, v in allb.items():
        tr = sorted(v["trades"], key=lambda t: float(t["t_in"]))
        for i, t in enumerate(tr):
            try: nx = lk.ret(t)
            except Exception: continue
            base.append((d, nx))
            for x in reversed(tr[:i]):
                if float(x["t_out"]) > float(t["t_in"]): continue
                gap = (float(t["t_in"]) - float(x["t_out"])) / 60
                if gap >= 60: break
                if x["rr"] != t["rr"]: continue
                if lk.ret(x) <= 0:
                    x2 = dict(x, src=b); f = lk.feats(d, x2); f.update(day=d, gap=gap, next=nx, book=b, fam=R.fam(b), afterwin=False); rows.append(f)
                else:
                    rows.append({"day": d, "gap": gap, "next": nx, "book": b, "fam": R.fam(b), "afterwin": True, "ret": lk.ret(x)})
                break
print("secs", round(time.time() - t0), "trades", len(base), "pairs", len(rows))
json.dump(rows, open(lk.HERE + "/describe_books.json", "w"), default=str)
def st(name, rs):
    if not rs: print(f"{name:40s} n=0"); return
    n = np.array([r["next"] for r in rs]); days = len({r["day"] for r in rs})
    h1 = [r["next"] for r in rs if r["day"] <= R.K.DAYS[17]]; h2 = [r["next"] for r in rs if r["day"] > R.K.DAYS[17]]
    print(f"{name:40s} n={len(n):5d} days {days:2d} lost {100*(n<=0).mean():5.1f}% avg {n.mean():6.2f}% big(>=20) {100*(n>=20).mean():4.1f}% | first18 avg {np.mean(h1) if h1 else 0:6.2f} last18 avg {np.mean(h2) if h2 else 0:6.2f}")
b = np.array([x[1] for x in base]); print(f"ALL trades n={len(b)} lost {100*(b<=0).mean():.1f}% avg {b.mean():.2f}% big {100*(b>=20).mean():.1f}%")
L = [r for r in rows if not r["afterwin"]]
st("after a same-side WIN <60m", [r for r in rows if r["afterwin"]]); st("after a same-side win under +2 %", [r for r in rows if r["afterwin"] and r["ret"] < 2])
st("after any same-side LOSS <60m", L)
for lo, hi in ((-3, 0), (-5, -3), (-10, -5), (-20, -10), (-999, -20)): st(f"loss {lo}..{hi} %", [r for r in L if lo < r["ret"] <= hi])
for k in sorted({r["kind"] for r in L}): st("ended by " + k, [r for r in L if r["kind"] == k])
for lo, hi in ((0, 2), (2, 5), (5, 15), (15, 40), (40, 999)): st(f"held {lo}-{hi} min", [r for r in L if lo <= r["mins"] < hi])
P = [r for r in L if r["peak"] is not None]
for lo, hi in ((-99, 1), (1, 3), (3, 7), (7, 15), (15, 999)): st(f"best gain before losing {lo}..{hi} %", [r for r in P if lo <= r["peak"] < hi])
for lo, hi in ((0, 5), (5, 15), (15, 30), (30, 60)): st(f"gap {lo}-{hi} min after the loss", [r for r in L if lo <= r["gap"] < hi])
st("quick (<3m) and never up (peak<1)", [r for r in P if r["mins"] < 3 and r["peak"] < 1])
st("never up (peak<1) and loss worse -10", [r for r in P if r["ret"] <= -10 and r["peak"] < 1])
st("was up >=7 then lost", [r for r in P if r["peak"] >= 7])
for fm in ("Leader", "Pullback", "Opening range", "noise_brk"): st("family " + fm, [r for r in L if r["fam"] == fm])
