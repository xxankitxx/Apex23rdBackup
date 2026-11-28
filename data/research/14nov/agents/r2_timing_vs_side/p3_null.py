"""the random null at a given trade rate (auditor a07's simulator on the real-IV label table): each flat minute enters
with probability p, the side a coin, the arena's 60-s cooldown after each exit. p is solved so the null's trades per
day match the idea's. Labels are used ONLY to draw random entries (no rule of mine reads them here)."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\auditor\labels_realiv.parquet")


def tables(split, typ):
    S = L[(L.split == split) & (L.typ == typ)]
    out = {}
    for d, g in S.groupby("day"):
        r = np.full((345, 2), np.nan); io = np.full((345, 2), -1)
        s = (g.side == "PE").to_numpy().astype(int)
        r[g.minute.to_numpy(), s] = g.ret.to_numpy(); io[g.minute.to_numpy(), s] = g.i_out.to_numpy()
        out[d] = (r, io)
    return out


def sim(tab, p, rng, mmax, m0=5):
    day_res = []; trades = []
    for d, (r, io) in tab.items():
        m = m0; rets = []
        while True:
            m += int(rng.geometric(p)) - 1
            if m > mmax:
                break
            s = int(rng.random() < 0.5)
            if not np.isfinite(r[m, s]):
                m += 1; continue
            rets.append(r[m, s])
            m = max(m + 1, int(np.ceil((io[m, s] + 1) / 60.0)))      # 60 m + 59 >= i_out + 60 (cooldown)
        trades += rets
        day_res.append(100 * (np.prod(1 + np.array(rets) / 100) - 1) if rets else 0.0)
    dd = np.array(day_res)
    return dict(day_sum=dd.sum(), t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else 0.0,
                per_trade=np.mean(trades) if trades else np.nan, per_day=len(trades) / len(dd))


def null_at(split, typ, per_day, reps=300, seed=7):
    tab = tables(split, typ)
    if not tab:
        return None
    mmax = 324 if typ == "expiry" else 344
    rng = np.random.default_rng(seed)
    lo, hi = 1e-4, 1.0                       # bisect p on the mean trades per day
    for _ in range(14):
        p = (lo * hi) ** 0.5
        pdm = np.mean([sim(tab, p, rng, mmax)["per_day"] for _ in range(20)])
        lo, hi = (p, hi) if pdm < per_day else (lo, p)
    p = (lo * hi) ** 0.5
    S = pd.DataFrame([sim(tab, p, rng, mmax) for _ in range(reps)])
    return dict(split=split, days=typ, p=round(p, 4), per_day=round(S.per_day.mean(), 2), per_trade_med=round(S.per_trade.median(), 2),
                day_sum_med=round(S.day_sum.median(), 1), day_sum_p95=round(S.day_sum.quantile(0.95), 1), t_med=round(S.t.median(), 2),
                t_p95=round(S.t.quantile(0.95), 2))


if __name__ == "__main__":
    req = json.loads(sys.argv[1])            # [[split, typ, per_day], ...]
    rows = [null_at(*x) for x in req]
    R = pd.DataFrame([r for r in rows if r])
    print(R.to_string(index=False))
    R.to_csv(os.path.join(HERE, sys.argv[2] if len(sys.argv) > 2 else "null_same_rate.csv"), index=False)
