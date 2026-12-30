"""30 Dec: the REAL mem_day class (apex/engine/council/mem_day.py) on every recorded day: bought at the ask one second
after its BUY, sold at the bid of its SELL, sold by force at 15:20 (15:00 on expiry). Beside it a no-reason yardstick:
the at-the-money call and put bought every 15 minutes with the same exit. One process a day-group.
Reads research files and a levels file; writes only its own csv.   py -3.13 research/setups16dec/mem_day_check.py <levels.json> <out.csv>"""
import os, sys, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "conductor"))
NS = 22500
def ncdf(x):
    from math import erf, sqrt
    return 0.5 * (1 + np.vectorize(erf)(x / sqrt(2)))
def one(a):
    d, LV = a
    from apex.engine.council import LiveDay, mem_day as MD
    import fall_levels as FLV
    z = np.load(os.path.join(FLV.SRC, f"opt_{d}.npz"), allow_pickle=True); K = z["K"].astype(float); exp = str(z["expiry"])
    g = {f: FLV._ff(z[f][:NS].astype(float)) for f in ("ltp", "bid", "ask", "ttq")}
    C, P = g["ltp"][:, :, 0], g["ltp"][:, :, 1]; df = np.abs(C - P); ok = np.isfinite(df).any(axis=1); F = np.full(NS, np.nan); IV = np.full(NS, np.nan)
    j = np.argmin(np.where(np.isfinite(df), df, np.inf)[ok], axis=1); r = np.where(ok)[0]; F[r] = K[j] + C[r, j] - P[r, j]
    dte = (pd.Timestamp(exp) - pd.Timestamp(d)).days; T = (dte * 1440 + (NS - np.arange(NS)) / 60 + 1) / (365 * 1440)
    IV[r] = (C[r, j] + P[r, j]) / (0.8 * F[r] * np.sqrt(T[r]))                      # straddle approximation, enough to rank deltas
    F, IV = pd.Series(F).ffill().bfill().values, pd.Series(IV).ffill().bfill().clip(0.03, 3).values
    D = LiveDay(d, exp); n = 0
    for jj, k in enumerate(K):
        dc = ncdf((np.log(F / k) + 0.5 * IV * IV * T) / (IV * np.sqrt(T)))
        for q, rr in ((0, "CE"), (1, "PE")):
            if n >= D.ltp.shape[1] or not np.isfinite(g["ltp"][:, jj, q]).any(): continue
            D.col[(int(k), rr)] = n
            for f in g: getattr(D, f)[:NS, n] = g[f][:, jj, q]
            D.delta[:NS, n] = dc if q == 0 else dc - 1; n += 1
    flat = (15 * 60 if D.dte0 else 15 * 60 + 20)
    def buy(i, key):
        jn = D.col[key]; e = next((float(D.ask[x, jn]) for x in range(i + 1, min(NS, i + 6)) if np.isfinite(D.ask[x, jn]) and D.ask[x, jn] > 0), None)
        return None if e is None else {"j": jn, "entry": e, "i_in": i + 1, "peak_bid": 0.0, "st": {}}
    class S(MD.Strategy): PATH = LV
    s = S(); pos = tr = None; rows = []
    for i in range(NS):
        if pos is not None:
            b = float(D.bid[i, pos["j"]])
            if b == b: pos["peak_bid"] = max(pos["peak_bid"], b)
        a = s.on_second(i, D, pos)
        if pos is not None and not (a and a[0] == "SELL") and D.hm[i] >= flat: a = ("SELL", "end of day")
        if a and a[0] == "BUY" and pos is None:
            pos = buy(i, (a[1], a[2]))
            if pos: tr = dict(day=d, i=i, strike=a[1], rr=a[2], entry=pos["entry"], why=a[3], src="today" if ", today)" in a[3] else "older")
        elif a and a[0] == "SELL" and pos is not None:
            b = float(D.bid[i, pos["j"]]); tr.update(ret=100 * (b / pos["entry"] - 1), mins=(i - pos["i_in"]) / 60, peak=100 * (pos["peak_bid"] / pos["entry"] - 1), out=a[1].split(":")[0].replace("MEMORY DAY ", "")); rows.append(tr); pos = None
    base = []
    for i in range(899, (flat - 555) * 60 - 300, 900):
        for rr in ("CE", "PE"):
            c = [(abs(D.delta[i, jn]), k) for (k, x), jn in D.col.items() if x == rr and abs(D.delta[i, jn]) >= 0.5 and D.ltp[i, jn] >= 10]
            p = buy(i, (min(c)[1], rr)) if c else None
            if not p: continue
            e, x = p["entry"], D.bid[p["i_in"]:(flat - 555) * 60 + 1, p["j"]].astype(float); pk = 0.0; ret = None
            for v in x:
                if v != v: continue
                pk = max(pk, v / e - 1); f = MD.trail(pk)
                if v <= 0.9 * e or (f is not None and v <= e * (1 + f) + 1e-9): ret = v; break
            if ret is None: f = x[np.isfinite(x)]; ret = f[-1] if len(f) else e
            base.append(dict(day=d, i=i, rr=rr, ret=100 * (ret / e - 1)))
    return rows, base, d, s.n_old
if __name__ == "__main__":
    import fall_levels as FLV
    days = sorted(f[4:14] for f in os.listdir(FLV.SRC) if f.startswith("opt_2026") and f.endswith(".npz"))
    with ProcessPoolExecutor(5) as ex: res = list(ex.map(one, [(d, sys.argv[1]) for d in days]))
    T = pd.DataFrame([x for r in res for x in r[0]]); B = pd.DataFrame([x for r in res for x in r[1]]); T.to_csv(sys.argv[2], index=False); FEE = 0.27
    def line(n, x):
        w, l = x[x > 0].sum(), -x[x <= 0].sum(); print(f"{n:<26} {len(x):>5} trades | lost {(x <= 0).sum():>4} won {(x > 0).sum():>4} ({100 * (x > 0).mean():.0f} %) | average {x.mean():+.2f} % | gained/lost {w / l if l else 9:.2f}")
    print("recorded days", len(days), days[0], days[-1], "| days with older falls", sum(1 for r in res if r[3]), "| charges taken:", FEE, "% a trade")
    T["ret"] -= FEE; B["ret"] -= FEE
    line("mem_day", T.ret); line("no-reason yardstick", B.ret)
    for n, g in (("  falls of today", T[T.src == "today"]), ("  older falls", T[T.src == "older"]), ("  before 10:00", T[T.i < 2700]), ("  from 10:00", T[T.i >= 2700]), ("  calls", T[T.rr == "CE"]), ("  puts", T[T.rr == "PE"])):
        if len(g): line(n, g.ret)
    h = days[len(days) // 2]; line("  first half of days", T[T.day < h].ret); line("  second half of days", T[T.day >= h].ret)
    dd = T.groupby("day").ret.sum(); print("days down", int((dd <= 0).sum()), "up", int((dd > 0).sum()), "without a trade", len(days) - len(dd), "| biggest trades", T.ret.nlargest(4).round(0).tolist())
    acc = T.sort_values(["day", "i"]).groupby("day").ret.apply(lambda x: 100 * (np.prod(1 + x / 100) - 1)); print("a day all-in: average %+.2f %%, median %+.2f %%" % (acc.mean(), acc.median()))
    print(T.out.value_counts().to_dict())
