"""score the grid: every (day type, stream, ladder) alone and pooled with the champion (arena.stats / arena.pool, the
harness's scoring), its gain over the same entries on the champion's ladder, and the same ladder on random entries.
Every variant is logged with arena.record (the multiple-testing count). Writes score_<split>.csv."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "r2_fade_exits"


def day_list(split, typ):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def daily(T, dd):
    if T is None or not len(T):
        return pd.Series(0.0, index=dd)
    T = T[T.day.isin(dd)]
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(dd).fillna(0.0)


def row(name, split, typ, T, C, dd):
    Ct = C[C.day.isin(dd)]
    Tt = T[T.day.isin(dd)] if len(T) else T
    r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
    r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
             pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
             pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
    g = daily(both, dd) - daily(Ct, dd)
    r["gain_t"] = round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2) if g.std(ddof=1) > 0 else np.nan
    if len(both) and "_p" in both:
        r["champ_kept"] = int((both._p == 0).sum())
    a = daily(Tt, dd)
    h = len(dd) // 2
    r["half1"], r["half2"] = round(a.iloc[:h].sum(), 1), round(a.iloc[h:].sum(), 1)
    return r


def main(split="found", rec=True):
    G = pd.read_parquet(os.path.join(HERE, f"grid_{split}.parquet"))
    C = arena.champion_trades()
    rows = []
    for typ in ("normal", "expiry"):
        dd = day_list(split, typ)
        g = G[G.typ == typ]
        for (sn, vn), T in g.groupby(["stream", "var"]):
            T = T.drop(columns=[c for c in ("stream", "var", "typ", "rk") if c in T])
            if sn == "rnd":
                Tt = T[T.day.isin(dd)]
                rows.append(dict(idea=f"{sn}:{vn}", stream=sn, var=vn, split=split, days=typ, trades=len(Tt),
                                 per_trade=round(Tt.ret.mean(), 2), winners=round(100 * (Tt.ret > 0).mean(), 1),
                                 hold_min=round(Tt.hold_s.mean() / 60, 1)))
                continue
            r = row(f"{sn}:{vn}", split, typ, T.reset_index(drop=True), C, dd)
            r.update(stream=sn, var=vn, hold_min=round(T.hold_s.mean() / 60, 1))
            rows.append(r)
            if rec:
                arena.record(THEME, f"{sn}:{vn}:{typ}", pd.DataFrame([{k: v for k, v in r.items() if k not in ("stream", "var")}]),
                             note=f"grid {split}: stream {sn}, ladder {vn}")
    S = pd.DataFrame(rows)
    # gain of each ladder over the champion's ladder on the same entries, and the same on random entries
    ref = S[S["var"] == "CH"].set_index(["days", "stream"])
    S["vs_CH_daysum"] = [round(r.day_sum - ref.loc[(r.days, r.stream)].day_sum, 1) if r.stream != "rnd" and (r.days, r.stream) in ref.index else np.nan
                         for r in S.itertuples()]
    S["vs_CH_trade"] = [round(r.per_trade - ref.loc[(r.days, r.stream)].per_trade, 2) if (r.days, r.stream) in ref.index else np.nan
                        for r in S.itertuples()]
    rn = S[S.stream == "rnd"].set_index(["days", "var"])
    S["rnd_trade"] = [rn.loc[(r.days, r.var)].per_trade if (r.days, r.var) in rn.index else np.nan for r in S.itertuples()]
    S["edge_vs_rnd"] = (S.per_trade - S.rnd_trade).round(2)
    S.to_csv(os.path.join(HERE, f"score_{split}.csv"), index=False)
    return S


def show(S, typ, streams=None, cols=None):
    cols = cols or ["idea", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "half1", "half2", "pooled_gain", "gain_t",
                    "vs_CH_daysum", "vs_CH_trade", "rnd_trade", "edge_vs_rnd", "hold_min"]
    x = S[S.days == typ]
    if streams:
        x = x[x.stream.isin(streams)]
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_rows", 500):
        print(x[[c for c in cols if c in x]].to_string(index=False))


if __name__ == "__main__":
    S = main(sys.argv[1] if len(sys.argv) > 1 else "found", rec=(len(sys.argv) < 3))
    for typ in ("normal", "expiry"):
        print("=====", typ)
        show(S, typ)
