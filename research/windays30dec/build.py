"""30 Dec 2026. Every recorded trade of every book, priced from the stored second-by-second bid and ask under 25 exits. No replay.
Buy at the ask of the fill second, sell at the bid one second after the exit triggers, 0.30 % charges. Also makes the luck table:
the same number of trades a day per book, same holding time, but a random minute and a random side."""
import sys, numpy as np, pickle, zlib, time, collections
from datetime import datetime
from multiprocessing import Pool
sys.path.insert(0, "D:/ApexOptions/research/fewest30dec")
R = "D:/ApexOptions/research/"; FEE = 0.30
# name -> (target, stop, floor trigger, floor level, ignore the book's own exit)
EX = {"own": (0, 0, 0, 0, 0)}
for t in (3, 5, 8, 10, 15, 20, 30): EX[f"sell +{t}"] = (t, 0, 0, 0, 0)
for t in (5, 8, 10, 15, 20): EX[f"sell +{t}, stop -10"] = (t, 10, 0, 0, 0)
EX["stop -5"] = (0, 5, 0, 0, 0); EX["stop -10"] = (0, 10, 0, 0, 0)
EX["after +5 keep +1"] = (0, 0, 5, 1, 0); EX["after +10 keep +3"] = (0, 0, 10, 3, 0)
for t in (3, 5, 8, 10): EX[f"wait for +{t}, stop -30"] = (t, 30, 0, 0, 1)
for t in (3, 5, 8, 10): EX[f"wait for +{t}, no stop"] = (t, 0, 0, 0, 1)
NX = list(EX); FACTS = ("rv15_spot", "breadth_dir", "vix", "er60", "range_vs_norm", "day_move", "vwap_side_with", "gex_regime", "spread_pct", "mv300", "agree_same", "agree_other")
def first(c): 
    k = int(np.argmax(c)); return k if c[k] else 10**9
def price(bid, ask, i, j):
    e = ask[i]; last = 22200                                              # 15:25
    if not e > 0: return None
    r = 100 * (bid[i + 1:last + 1] / e - 1); ok = np.isfinite(r) & (bid[i + 1:last + 1] > 0)
    if ok.sum() < 5: return None
    ix = np.where(ok, np.arange(len(r)), 0); np.maximum.accumulate(ix, out=ix); r = r[ix]; jj = max(1, min(j - i - 1, len(r) - 1)); out = []
    hit = {}
    def up(t): return hit.setdefault(("u", t), first(r >= t + FEE))        # the target is after charges
    def dn(s): return hit.setdefault(("d", s), first(r <= -s))
    for t, s, a, b, ig in EX.values():
        k = jj if not ig else len(r) - 1; q = 10**9
        if t: q = min(q, up(t))
        if s: q = min(q, dn(s))
        if a:
            u = up(a)
            if u < len(r) - 2: q = min(q, u + 1 + first(r[u + 1:] <= b + FEE))
        x = min(k, q + 1) if q < k else k; x = min(x, len(r) - 1); out.append((r[x] - FEE, i + 1 + x))
    return out
def day(a):
    d, tr = a; z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); K = {float(k): n for n, k in enumerate(z["K"])}; B, A, L = z["bid"], z["ask"], z["ltp"]
    t0 = datetime.fromisoformat(d + "T09:15:00+05:30").timestamp(); rng = np.random.default_rng(zlib.crc32(d.encode())); real = []; luck = []; miss = 0
    med = np.nanmean(L, axis=0)
    for b, t in tr:
        i, j = int(t["t_in"] - t0), int(t["t_out"] - t0); k = K.get(float(t.get("strike") or 0)); c = 0 if t["rr"] == "CE" else 1
        if k is None or not 0 <= i < 22100: miss += 1; continue
        p = price(B[:, k, c], A[:, k, c], i, j)
        if p is None: miss += 1; continue
        w = t.get("weather_trig") or {}; f = {n: w.get(n) for n in FACTS}; f["regime"] = w.get("regime") or t.get("regime")
        real.append((d, b, t["rr"], i, t["ret_pct"], p, f))
        i2 = int(rng.integers(600, 20400)); c2 = int(rng.integers(0, 2)); gap = np.abs(L[i2, :, 0] - L[i2, :, 1])
        if np.isfinite(gap).any():
            p2 = price(B[:, int(np.nanargmin(gap)), c2], A[:, int(np.nanargmin(gap)), c2], i2, i2 + j - i)
            if p2: luck.append((d, b, "CE" if c2 == 0 else "PE", i2, p2[0][0], p2, {}))
    return d, real, luck, miss
if __name__ == "__main__":
    import conditions as C
    t = time.time(); jobs = []
    for d in C.days: jobs.append((d, [(b, {k: x.get(k) for k in ("t_in", "t_out", "strike", "rr", "ret_pct", "regime")} | {"weather_trig": {n: (x.get("weather_trig") or {}).get(n) for n in FACTS + ("regime",)}}) for b, v in C.D[d].items() for x in v if x.get("t_out") and x.get("ret_pct") is not None]))
    # corrected opening range rows carry no strike: put it back
    o = {(q["day"], q["rr"], q["a"]): q["strike"] for q in pickle.load(open(R + "loss30/orb_right.pkl", "rb"))}
    for d, v in jobs:
        z0 = datetime.fromisoformat(d + "T09:00:00+05:30").timestamp()
        for b, x in v:
            if x["strike"] is None: x["strike"] = next((s for (dd, rr, a), s in o.items() if dd == d and rr == x["rr"] and abs(z0 + a - x["t_in"]) < 1), None)
    with Pool(6) as P: out = P.map(day, jobs, chunksize=1)
    real = [r for o in out for r in o[1]]; luck = [r for o in out for r in o[2]]
    pickle.dump(dict(days=C.days, W=C.W, ex=NX, real=real, luck=luck), open(R + "windays30dec/table.pkl", "wb"))
    own = np.array([r[5][0][0] for r in real]); rec = np.array([r[4] for r in real]) - .52
    print(len(real), "trades priced,", sum(o[3] for o in out), "not priced; own exit: recorded", rec.mean().round(2), "path", own.mean().round(2), "corr", np.corrcoef(own, rec)[0, 1].round(3), "median gap", np.median(np.abs(own - rec)).round(2), "| luck own", np.mean([r[5][0][0] for r in luck]).round(2), "| sec", round(time.time() - t))
    for n in ("real", "luck"):
        X = real if n == "real" else luck; print(n)
        for m, e in enumerate(NX): v = np.array([r[5][m][0] for r in X]); print(f"  {e:26} won {100*(v>0).mean():5.1f} %  avg {v.mean():+.2f}  avg loss {v[v<=0].mean():+.1f}")
