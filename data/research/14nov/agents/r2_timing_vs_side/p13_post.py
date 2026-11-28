"""pass 13 (after the finalists' single judged / window run): decompose F1 / F3 into timing and side on each split.
  coin@entries   the side-averaged real-IV label at the finalist's own entry minutes (its timing with a coin side)
  coin@timing    the er20 >= 0.25 account with a random side per minute (300 draws; er20 = hist_wx/feat f_er20,
                 the same formula as lab1s X["er1200"], checked equal on found)
  random         random minutes with a coin at the finalist's trade rate (auditor a07's simulator)
usage: p13_post.py <tag> <split,split>"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import arena, p3_null
pd.set_option("display.width", 250)
tag = sys.argv[1]; splits = sys.argv[2].split(",")
assert "holdout" not in splits
L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\auditor\labels_realiv.parquet")
W = L.pivot_table(index=["split", "day", "typ", "minute"], columns="side", values="ret").reset_index()
IO = L.pivot_table(index=["split", "day", "minute"], columns="side", values="i_out").reset_index().rename(columns={"CE": "io_CE", "PE": "io_PE"})
W = W.merge(IO, on=["split", "day", "minute"]); W["avg"] = (W.CE + W.PE) / 2
FE = r"D:\ApexOptions\data\research\hist_wx\feat"
rng = np.random.default_rng(5)


def er_table(days):
    out = []
    for d in days:
        p = os.path.join(FE, f"{d}.parquet")
        if os.path.exists(p):
            out.append(pd.read_parquet(p, columns=["day", "minute", "f_er20"]))
    return pd.concat(out, ignore_index=True)


def coin_timing(S, typ, days, reps=300):
    S = S.sort_values(["day", "minute"]).reset_index(drop=True)
    on = (S.f_er20 >= 0.25).to_numpy()
    day = S.day.to_numpy(); mi = S.minute.to_numpy(); ce = S.CE.to_numpy(); pe = S.PE.to_numpy(); ioc = S.io_CE.to_numpy(); iop = S.io_PE.to_numpy()
    res = []
    for _ in range(reps):
        sd = rng.random(len(S)) < 0.5
        out = []; fd, free = None, -1
        for k in np.flatnonzero(on):
            i = 60 * mi[k] + 59
            if day[k] != fd:
                fd, free = day[k], -1
            if i < free:
                continue
            r, io = (ce[k], ioc[k]) if sd[k] else (pe[k], iop[k])
            if not np.isfinite(r):
                continue
            out.append(dict(day=day[k], ret=r)); free = int(io) + 60
        s = arena.stats(pd.DataFrame(out), days)
        res.append((s.get("day_sum", 0), s.get("per_trade", np.nan), s.get("per_day", 0)))
    return np.array(res)


rows = []
for sp in splits:
    for typ in ("normal", "expiry"):
        Wd = W[(W.split == sp) & (W.typ == typ)]
        days = sorted(Wd.day.unique())
        if not days:
            continue
        E = er_table(days)
        S = Wd.merge(E, on=["day", "minute"], how="left")
        N = coin_timing(S, typ, days)
        for k in ("F1_er25_ivatm", "F3_er25_fade20_normal"):
            p = os.path.join(HERE, f"trades_{tag}", f"{k}_{sp}.parquet")
            if not os.path.exists(p):
                continue
            T = pd.read_parquet(p); T = T[T.day.isin(days)]
            if not len(T):
                continue
            T["minute"] = (T.i_in - 60) // 60
            J = T.merge(Wd[["day", "minute", "CE", "PE", "avg"]], on=["day", "minute"], how="left")
            other = np.where(J.side == "CE", J.PE, J.CE)
            nl = p3_null.null_at(sp, typ, len(T) / len(days), reps=200)
            s = arena.stats(T, days)
            rows.append(dict(split=sp, days=typ, idea=k, trades=len(T), per_day=round(len(T) / len(days), 2), per_trade=s["per_trade"], day_sum=s["day_sum"],
                             label_match=round(float(np.nanmean(np.where(J.side == "CE", J.CE, J.PE) - J.ret)), 3),
                             coin_at_entries=round(float(J.avg.mean()), 2), other_side=round(float(np.nanmean(other)), 2),
                             coin_timing_day_sum_med=round(float(np.median(N[:, 0])), 1), coin_timing_p95=round(float(np.quantile(N[:, 0], .95)), 1),
                             coin_timing_per_trade=round(float(np.nanmedian(N[:, 1])), 2), idea_pct_vs_coin_timing=round(100 * float(np.mean(N[:, 0] < s["day_sum"])), 0),
                             random_day_sum_med=nl["day_sum_med"], random_p95=nl["day_sum_p95"], random_per_trade=nl["per_trade_med"]))
        print(pd.DataFrame(rows).tail(2).to_string(index=False), flush=True)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, f"post_{tag}.csv"), index=False)
print(R.to_string(index=False))
