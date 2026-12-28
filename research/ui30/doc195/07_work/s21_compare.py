"""24 December before and after: where did every old record go, what is new, and is the 'after' record right? The outcome is
recomputed here straight from the archive with other code (arrays, not the class)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, sys, pickle
from collections import Counter, defaultdict
import numpy as np
def rd(p): return [json.loads(l) for l in open(p, encoding="utf-8")]
O, N, KP = rd("s17_old.jsonl"), rd("s17_new.jsonl"), rd("s17_keep.jsonl")
def cnt(X, f): return Counter(f(e) for e in X)
print("BEFORE", len(O), dict(cnt(O, lambda e: e["label"]).most_common()))
print("  before 09:30 called OR:", sum(e["label"].startswith("OR") and e["time"] < "09:30:00" for e in O), "| from 09:30:", sum(e["label"].startswith("OR") and e["time"] >= "09:30:00" for e in O))
print("  same second, contract, side and price more than once:", sum(c - 1 for c in cnt(O, lambda e: (e["t"], e["key"], e["dir"], e["level"])).values()),
      "| same price and side again later in the day:", sum(1 for k, v in (lambda d: d.items())(defaultdict(set)) or []) )
seen, later = {}, 0
for e in O:
    k = (e["key"], e["dir"], e["level"])
    if k in seen and seen[k] != e["t"]: later += 1
    seen.setdefault(k, e["t"])
print("  same price and side written again later:", later)
for nm, X in (("AFTER", N), ("AFTER, levels kept over the 12:50 restart", KP)):
    b = [e for e in X if e["ev"] == "break"]; g = [e for e in X if e["ev"] == "range grows"]
    print(nm, len(X), "| breaks", len(b), dict(cnt(b, lambda e: e["label"]).most_common()), "| range grows", len(g))
    print("  breaks with 2 or more names:", sum(len(e["names"]) > 1 for e in b), "| same id twice:", len(b) - len({e["id"] for e in b}), "| breaks named OR before 09:30:", sum(any(n.startswith("OR") for n in e["names"]) and e["time"] < "09:30:00" for e in b),
          "| break of anything before 09:30:", sum(e["time"] < "09:30:00" for e in b), dict(cnt([e for e in b if e["time"] < "09:30:00"], lambda e: tuple(e["names"]))), "| after a silence:", sum("gap_s" in e for e in b))
# where every old record went
newk = {(e["key"], e["dir"], e["level"], round(e["t"])): e for e in N}; first = {}
for e in N: first.setdefault((e["key"], e["dir"], e["level"]), e)
go = Counter(); odd = []
for e in O:
    k = (e["key"], e["dir"], e["level"]); n = newk.get(k + (round(e["t"]),))
    if n is not None:
        go["same moment, as 'range grows'" if n["ev"] == "range grows" else "same moment, name in the list"
           if e["label"] in n["names"] else f"same moment, but {e['label']} not among {n['names']}"] += 1
    elif k in first and first[k]["t"] < e["t"]: go["already written earlier for this price and side"] += 1
    elif k in first: go["written later"] += 1; odd.append(e)
    else: go["gone"] += 1; odd.append(e)
print("WHERE THE OLD RECORDS WENT", dict(go)); print("  examples", odd[:3])
oldk = {(e["key"], e["dir"], e["level"]) for e in O}
extra = [e for e in N if (e["key"], e["dir"], e["level"]) not in oldk]
print("NEW PRICES", len(extra), dict(cnt(extra, lambda e: (e["ev"], tuple(e["names"]))).most_common()))
for e in extra[:3]: print("  ", e["time"], e["id"], e["names"], "at", e["px"])
# the outcome again, straight from the archive
z = np.load("D:/ApexOptions/research/books25dec/px/2026-12-24.npz"); K = [str(x) for x in z["keys"]]; base = int(z["base"]); A = np.round(z["a"][:, :, 0].astype(float), 2); G = z["age"] <= 5
for nm in ("new", "keep"):
    X = {e["id"]: e for e in rd(f"s17_{nm}.jsonl") if e["ev"] == "break"}; F = {a["id"]: a for a in rd(f"s17_{nm}_after.jsonl")}
    ok = bad = none = 0; W = Counter()
    for i, e in X.items():
        r = K.index(e["key"]); s0 = int(e["t"] - 0.7) - base; end = 13833 if nm == "new" and s0 < 13833 else 900 + 390 * 60
        ix = np.flatnonzero(G[r, s0 + 1:end]) + s0 + 1; p = A[r, ix]; up = e["dir"] == "UP"; prev = np.r_[s0, ix[:-1]]
        back = p <= e["level"] if up else p >= e["level"]; res = None
        for j in range(len(ix)):
            if back[j]: res = ("came back", ix[j] - s0); break
            if ix[j] - prev[j] > 60: res = ("not seen", ix[j] - s0); break
            if ix[j] - s0 >= 300: res = ("stayed beyond", ix[j] - s0); break
        f = F.get(i); got = (f["after"], f["s"]) if f else None
        if res == got or (res and got and res[0] == got[0] and abs(res[1] - got[1]) <= 1): ok += 1; W[res[0] if res else "still open at the stop"] += 1
        else: bad += 1; print("   differs", i, res, got)
        none += got is None
    print("OUTCOMES", nm, dict(W), "| recomputed the same:", ok, "different:", bad)
    tb = defaultdict(list)
    for i, a in F.items():
        if i in X: tb[X[i]["label"]].append(a)
    for lab, v in sorted(tb.items(), key=lambda x: -len(x[1])):
        c = Counter(a["after"] for a in v); s = [a["s"] for a in v if a["after"] == "came back"]
        print(f"   {lab:12s} {len(v):4d}  came back {c['came back']:4d} ({100 * c['came back'] / len(v):.0f} %), half of them within {int(np.median(s)) if s else 0} s | stayed {c['stayed beyond']:3d} | not seen {c['not seen']}")
# tomorrow's prior levels
o, n, k = (pickle.load(open(f"s17_{m}_end.pkl", "rb")) for m in ("old", "new", "keep"))
print("same end-of-day file as shipped:", o[0] == n[0], "| the view fields the same:", o[1] == n[1])
L = {K[r]: (np.nanmax(np.where(G[r], A[r], np.nan)[900:900 + 390 * 60]), np.nanmin(np.where(G[r], A[r], np.nan)[900:900 + 390 * 60])) for r in range(len(K)) if "|OPT|" in K[r]}
for m, d in (("shipped", o[0]), ("kept over the restart", k[0])):
    print(f"  whole-day high and low right in tomorrow's file, {m}:", sum(abs(d["levels"][x]["hi"] - h) < .011 and abs(d["levels"][x]["lo"] - l) < .011 for x, (h, l) in L.items() if x in d["levels"]), "of", len(L))
