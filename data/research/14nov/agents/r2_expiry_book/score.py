"""score a lab trade table (column var) on one split's expiry days with arena.stats / arena.pool.
   py -3.13 score.py <trades.parquet> [split] [--record]
Per variant: alone; pooled with the cached champion (champion first on a tie); the zero-return null of the same trades
pooled with the champion (null_gain: what crowding the champion out alone is worth); contrib = pooled_gain - null_gain;
halves of the split by date; median trade; trades per day pooled."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s


def exp_days(split):
    return [d for d in arena.sessions(split) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def score(T, split, record=None, note=""):
    C = arena.champion_trades()
    days = exp_days(split)
    mid = days[len(days) // 2]
    H1 = [d for d in days if d < mid]; H2 = [d for d in days if d >= mid]
    Ce = C[C.day.isin(days)]
    sc = arena.stats(Ce, days)
    rows = []
    for v, g in T.groupby("var"):
        g = g.drop(columns="var")
        s = arena.stats(g, days)
        b = arena.stats(arena.pool(Ce, g), days)
        bn = arena.stats(arena.pool(Ce, g.assign(ret=0.0)), days)
        pg = round(b.get("day_sum", 0) - sc["day_sum"], 1); ng = round(bn.get("day_sum", 0) - sc["day_sum"], 1)
        r = dict(idea=v, split=split, days="expiry", **s, champ_trades=sc["trades"], champ_day_sum=sc["day_sum"], champ_winners=sc["winners"],
                 pooled_trades=b.get("trades", 0), pooled_per_day=b.get("per_day"), pooled_day_sum=b.get("day_sum", 0), pooled_winners=b.get("winners"),
                 pooled_t=b.get("t"), pooled_gain=pg, null_gain=ng, contrib=round(pg - ng, 1),
                 h1=arena.stats(g, H1).get("day_sum", 0), h2=arena.stats(g, H2).get("day_sum", 0),
                 med=round(float(g.ret.median()), 2) if len(g) else np.nan)
        rows.append(r)
        if record:
            arena.record("r2_expiry_book", record + v, pd.DataFrame([r]), note=note)
    return pd.DataFrame(rows), sc


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    split = a[-1] if a[-1] in arena.SPLITS else "found"
    for path in [x for x in a if x.endswith(".parquet")]:
        T = pd.read_parquet(os.path.join(HERE, path))
        pre = path.split("_")[0] + ":"
        R, sc = score(T, split, record=(pre if "--record" in sys.argv else None), note=f"{path} {split} expiry, run_day exact")
        R.to_csv(os.path.join(HERE, path.replace(".parquet", "_score.csv")), index=False)
        print("==", path, "champion:", sc)
        cols = ["idea", "trades", "per_day", "winners", "per_trade", "med", "day_sum", "t", "days_up", "h1", "h2", "pooled_per_day", "pooled_day_sum",
                "pooled_t", "pooled_gain", "null_gain", "contrib"]
        with pd.option_context("display.width", 250, "display.max_rows", 400):
            print(R[cols].to_string(index=False))
