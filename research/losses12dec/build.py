"""12 Dec (owner: "find out the reason for loss trades in the current conductor and how can it be reduced. Do not at all
compromise with winning trades"). The account's trades under TODAY's rules on the 36 counted days (26 replayed, 10 live),
rebuilt from the saved books with the engine's own account twin; plus what the rules refused. Reads only; writes out/acct.pkl."""
import copy, os, pickle, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners")); sys.path.insert(0, os.path.join(ROOT, "research", "books12dec"))
import analyse as AN
import system_report as SR
from apex.engine import conductor as cond
cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = cond.REGIME_V4_FROM = cond.REGIME_NOISE_FROM = "2026-10-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
import json
sys.path.insert(0, os.path.join(ROOT, "research", "books12dec"))
import build as B12
TW = ("c20_9y", "pgb_c20_9y", "st15_c20_9y", "rx_c20_9y", "tp_c20_9y", "lw_c20_9y", "fr_c20_9y", "pm_c20_9y")
FL = pickle.load(open(os.path.join(SR.OUT, "noise_fl.pkl"), "rb"))
D = {}
for d, src, p in B12.day_files():
    J = json.load(open(p, encoding="utf-8"))
    books = {}
    for b in ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk") + TW:
        x = J.get(b)
        if isinstance(x, dict) and "trades" in x:
            books[b] = sorted([t for t in x["trades"] if t.get("exit") is not None and t.get("rr") in ("CE", "PE")
                               and t.get("ret_pct") is not None and t.get("t_in")], key=lambda t: t["t_in"])
    if "noise_brk" not in J:
        exp = next((t.get("expiry") for tr in books.values() for t in tr if t.get("expiry")), None)
        books["noise_brk"] = SR.noise_trades(d, FL, exp) if exp else []
    D[d] = {"src": src, "books": books}
NOW4 = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")
rows, res = [], {}
for d in sorted(D):
    bk = {n: {"trades": copy.deepcopy(D[d]["books"][n])} for n in NOW4 if n in D[d]["books"]}
    r = SR.account(d, bk, [n for n in NOW4 if n in bk])
    res[d] = {k: v for k, v in r.items() if k != "trades"}
    if d == sorted(D)[3]:
        print(r["counts"], r["log"][:6])
    for i, t in enumerate(r["trades"]):
        rows.append(dict(t, day=d, kind=D[d]["src"], seq=i))
    if d == sorted(D)[0]:
        print({k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in r.items()})
pickle.dump({"trades": rows, "res": res, "books": {d: D[d]["books"] for d in D},
             "kind": {d: D[d]["src"] for d in D}}, open(os.path.join(OUT, "acct.pkl"), "wb"))
n = len(rows); lose = sum(1 for t in rows if float(t["ret_pct"]) <= 0)
print(n, lose, sorted({k for t in rows for k in t})[:0])
import collections
print(collections.Counter((t["kind"], t.get("src")) for t in rows))
print(collections.Counter(t.get("reason") for t in rows).most_common(25))
print("has peak", sum(1 for t in rows if (t.get("rules") or {}).get("peak_pct") is not None), "worst", sum(1 for t in rows if t.get("worst_pts") is not None), "hold marks", sum(1 for t in rows if t.get("weather_hold")))
