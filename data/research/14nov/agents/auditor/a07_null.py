"""auditor a07: what random entries score in the arena (the null), what a lucky one scores after the run's multiple
testing, what a trade costs by time of day, and how far the model option is from real-IV on the same trades."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
L = pd.read_parquet(os.path.join(HERE, "labels_realiv.parquet"))
pd.set_option("display.width", 250)


def tables(split, typ):
    S = L[(L.split == split) & (L.typ == typ)]
    out = {}
    for d, g in S.groupby("day"):
        r = np.full((345, 2), np.nan); io = np.full((345, 2), -1)
        s = (g.side == "PE").to_numpy().astype(int)
        r[g.minute.to_numpy(), s] = g.ret.to_numpy(); io[g.minute.to_numpy(), s] = g.i_out.to_numpy()
        out[d] = (r, io)
    return out


def sim(tab, p, rng, mmax):
    """random entries: each flat minute enters with prob p, side a coin; the arena's 60-s cooldown after each exit."""
    day_res = []; trades = []
    for d, (r, io) in tab.items():
        m = 5; rets = []
        while True:
            m += int(rng.geometric(p)) - 1
            if m > mmax:
                break
            s = int(rng.random() < 0.5)
            if not np.isfinite(r[m, s]):
                m += 1; continue
            rets.append(r[m, s])
            m = max(m + 1, int(np.ceil((io[m, s] + 1) / 60.0)))
        trades += rets
        day_res.append(100 * (np.prod(1 + np.array(rets) / 100) - 1) if rets else 0.0)
    dd = np.array(day_res)
    return dict(day_sum=dd.sum(), t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), per_trade=np.mean(trades) if trades else np.nan,
                per_day=len(trades) / len(dd), winners=100 * np.mean(np.array(trades) > 0) if trades else np.nan)


rng = np.random.default_rng(2026)
res = []
for split in ("found", "judged", "window"):
    for typ in ("normal", "expiry"):
        tab = tables(split, typ)
        if not tab:
            continue
        mmax = 324 if typ == "expiry" else 344
        for p in (0.005, 0.02, 0.1, 1.0):
            S = pd.DataFrame([sim(tab, p, rng, mmax) for _ in range(400 if split == "found" else 200)])
            q = S.quantile([0.05, 0.5, 0.95]).T
            # a lucky one among K tries (K = the run's variants, ~450): the 95th percentile of the max of K t's
            K = 3000
            mx = [S.t.sample(K, replace=True, random_state=int(rng.integers(1e9))).max() for _ in range(300)]
            res.append(dict(split=split, days=typ, sessions=len(tab), p_enter=p, per_day=round(S.per_day.mean(), 2), per_trade_med=round(q.loc["per_trade", 0.5], 2),
                            day_sum_p5=round(q.loc["day_sum", 0.05], 1), day_sum_med=round(q.loc["day_sum", 0.5], 1), day_sum_p95=round(q.loc["day_sum", 0.95], 1),
                            t_med=round(q.loc["t", 0.5], 2), t_p95=round(q.loc["t", 0.95], 2), t_max3000_p95=round(float(np.quantile(mx, 0.95)), 2),
                            winners_med=round(q.loc["winners", 0.5], 1)))
        print(pd.DataFrame(res).tail(4).to_string(index=False), flush=True)
N = pd.DataFrame(res)
N.to_csv(os.path.join(HERE, "null_random.csv"), index=False)

print("\n=== a trade's average result by entry time (both sides averaged = the cost of being long an option then) ===")
L["hh"] = (555 + L.minute) // 60 * 100 + ((555 + L.minute) % 60) // 30 * 30
T = L.pivot_table(index=["split", "typ", "hh"], columns="side", values="ret", aggfunc="mean").round(2)
T["both"] = ((T.CE + T.PE) / 2).round(2)
T["best_side_oracle"] = L.groupby(["split", "typ", "hh", "day", "minute"]).ret.max().groupby(["split", "typ", "hh"]).mean().round(2)
print(T.to_string())
print("\n=== by sessions to expiry (normal days), all minutes ===")
print(L[L.typ == "normal"].pivot_table(index=["split", "dte"], columns="side", values="ret", aggfunc=["mean", "size"]).round(2).to_string())

print("\n=== model option vs real-IV on the SAME trade (same day, entry second, side; a02 generators, days with minute bars) ===")
A = pd.read_parquet(os.path.join(HERE, "trades_all.parquet"))
R = A[(A["mode"] == "real") & (A.price == "realiv")][["gen", "typ", "day", "i_in", "side", "ret", "why"]]
M = A[(A["mode"] == "model")][["gen", "day", "i_in", "side", "ret", "why"]]
J = R.merge(M, on=["gen", "day", "i_in", "side"], suffixes=("_real", "_model"))
J["d"] = J.ret_model - J.ret_real
print(J.groupby("typ").apply(lambda g: pd.Series(dict(n=len(g), real=g.ret_real.mean(), model=g.ret_model.mean(), model_minus_real=g.d.mean(),
                                                       corr=np.corrcoef(g.ret_real, g.ret_model)[0, 1], same_exit=(g.why_real == g.why_model).mean()))).round(3).to_string())
J["split"] = J.day.map(lambda d: next((s for s, (a, b) in arena.SPLITS.items() if a <= d <= b), "?"))
print(J.groupby(["split", "typ"]).d.agg(["size", "mean"]).round(2).to_string())
