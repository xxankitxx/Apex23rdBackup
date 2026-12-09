"""5 Dec: the ITM entry lead of study.py (part 3) on TWO YEARS OF REAL OPTION MINUTE BARS, days the recorded window
never saw. Same readings at one-minute scale (bars up to and including the decision bar, fill at the next bar's open):
  itm_vwap   ITM call (strike 100-150 under the forward) above its own session VWAP and ITM put below its own
  itm_avwap  call above its AVWAP from its session high and put under its AVWAP from its session low (and mirrored)
  fut_vwap   the future above / below its session VWAP
  E1 triple = all three;  E5 itm_avwap alone;  E6 itm_vwap + fut_vwap.   Signal: the first bar it holds after a bar it
  did not. Mirror = the other side at the same bars. The leader's pattern on the same sessions is printed beside them.
Nothing here was tuned: the rules are those of feats.py / study.py, written before the recorded-day tables.
    py -3.13 research/itm5dec/real.py"""
import os, sys
ROOT = r"D:\ApexOptions"
for p in (ROOT, os.path.join(ROOT, "research", "published"), os.path.join(ROOT, "data", "research", "14nov", "work")):
    sys.path.insert(0, p)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import h4, lab1, pub1 as P1
OUT = os.path.join(ROOT, "research", "itm5dec", "out")


def run_vwap(tp, v):
    w = np.cumsum(v, 0)
    return np.where(w > 0, np.cumsum(np.nan_to_num(tp) * v, 0) / np.where(w > 0, w, 1.0), np.nan)


def anchored(h, l, tp, v):
    """per column: AVWAP from the session high so far and from the session low so far, through each bar"""
    n, m = h.shape
    cpv = np.concatenate([np.zeros((1, m)), np.cumsum(np.nan_to_num(tp) * v, 0)]); cv = np.concatenate([np.zeros((1, m)), np.cumsum(v, 0)])
    hi, lo = np.full((n, m), np.nan), np.full((n, m), np.nan)
    ah, al = np.zeros(m, int), np.zeros(m, int); mh, ml = np.full(m, -np.inf), np.full(m, np.inf); col = np.arange(m)
    for b in range(n):
        up, dn = np.isfinite(h[b]) & (h[b] > mh), np.isfinite(l[b]) & (l[b] < ml)
        mh, ml = np.where(up, h[b], mh), np.where(dn, l[b], ml); ah, al = np.where(up, b, ah), np.where(dn, b, al)
        for out, a in ((hi, ah), (lo, al)):
            w = cv[b + 1] - cv[a, col]
            out[b] = np.where(w > 0, (cpv[b + 1] - cpv[a, col]) / np.where(w > 0, w, 1.0), np.nan)
    return hi, lo


def signals(D, q):
    grid = lab1._grid(D["day"]).strftime("%Y-%m-%d %H:%M:%S")
    q = q[q.expiry == q.expiry.min()].drop_duplicates(["ts", "strike", "right"])
    P = {c: q.pivot(index="ts", columns=["strike", "right"], values=c).reindex(grid) for c in ("h", "l", "c", "v")}
    cols = list(P["c"].columns); ix = {(float(k), r): j for j, (k, r) in enumerate(cols)}
    c = P["c"].ffill().to_numpy(float); h = P["h"].to_numpy(float); l = P["l"].to_numpy(float); v = P["v"].fillna(0).to_numpy(float)
    v = np.where(np.isfinite(h), v, 0.0); tp = (h + l + P["c"].to_numpy(float)) / 3.0
    vw = run_vwap(tp, v); hi, lo = anchored(h, l, tp, v)
    fv = run_vwap((D["h"] + D["l"] + D["c"]) / 3.0, D["v"])
    n = len(grid); F = D["c"] - D["basis"]
    iv, ia, fu = np.zeros(n), np.zeros(n), np.zeros(n)
    for b in range(n):
        jc, jp = ix.get((np.floor(F[b] / 50) * 50 - 100, "call")), ix.get((np.ceil(F[b] / 50) * 50 + 100, "put"))
        fu[b] = 1 if D["c"][b] > fv[b] else -1 if D["c"][b] < fv[b] else 0
        if jc is None or jp is None or not (np.isfinite(c[b, jc]) and np.isfinite(c[b, jp])):
            continue
        cc, pp = c[b, jc], c[b, jp]
        iv[b] = 1 if (cc > vw[b, jc] and pp < vw[b, jp]) else -1 if (cc < vw[b, jc] and pp > vw[b, jp]) else 0
        ia[b] = 1 if (cc > hi[b, jc] and pp < lo[b, jp]) else -1 if (pp > hi[b, jp] and cc < lo[b, jc]) else 0
    out = {}
    for s, side in ((1, "CE"), (-1, "PE")):
        for k, cnd in (("E1 triple", (iv == s) & (ia == s) & (fu == s)), ("E5 itm_avwap", ia == s), ("E6 itm_vwap + fut_vwap", (iv == s) & (fu == s))):
            on = np.where(cnd & ~np.r_[False, cnd[:-1]])[0]
            out.setdefault(k, []).extend((int(b), side, k) for b in on)
            out.setdefault(k + " MIRROR", []).extend((int(b), "PE" if side == "CE" else "CE", k) for b in on)
    return out


def main():
    ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
    C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
    pat = {d: [(int(r.b_in) - 1, r.side, "pat") for r in g.itertuples()] for d, g in C.groupby("day")}
    ot = lab1._tab("opt"); groups = {d: g for d, g in ot.groupby("day")}
    rows = []
    for D in ALL:
        d = D["day"]
        if d not in groups:
            continue
        lab1._C["opt"] = groups[d]
        Dr = lab1.load_day(d, exp=D["expiry"], dte=D["dte"], vix=D["vix"], with_opt=True)
        if Dr["opt"] is None:
            continue
        S = signals(Dr, groups[d]); S["leader's pattern"] = pat.get(d, [])
        for k, sg in S.items():
            rows += [dict(day=d, book=k, expiry=bool(D["dte0"]), b=int(t["b_in"]), side=t["side"], ret=float(t["ret"])) for t in lab1.run(Dr, sg, model=False)]
    lab1._C["opt"] = ot
    X = pd.DataFrame(rows); X.to_parquet(os.path.join(OUT, "real.parquet"))
    L = []
    for nm, x0 in (("NORMAL SESSIONS", X[~X.expiry]), ("EXPIRY DAYS", X[X.expiry])):
        ds = sorted(x0.day.unique()); m = ds[len(ds) // 2]
        L += ["", f"{nm}: {len(ds)} sessions with real option bars, {ds[0]} to {ds[-1]} (halves split at {m})",
              f"{'book':30s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'a trade':>8s} {'day sum':>9s} {'1st half':>9s} {'2nd half':>9s} {'up days':>7s} {'down':>5s}"]
        for k in sorted(x0.book.unique()):
            x = x0[x0.book == k]
            dp = x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
            L.append(f"{k:30s} {len(x):6d} {int((x.ret <= 0).sum()):6d} {100 * (x.ret <= 0).mean():4.0f}% {x.ret.mean():+7.2f}% {dp.sum():+9.1f} {dp[dp.index < m].sum():+9.1f} {dp[dp.index >= m].sum():+9.1f} {int((dp > 0).sum()):7d} {int((dp < 0).sum()):5d}")
    txt = "\n".join(L); print(txt)
    open(os.path.join(OUT, "real.txt"), "w", encoding="utf-8").write(txt + "\n")


if __name__ == "__main__":
    main()
