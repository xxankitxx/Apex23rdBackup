"""sim: one account from the candidate cache (s1_cache.py), taken EXACTLY as arena.run_day takes a generator's
signals: sorted by second (family priority on a tie, champion first), one position at a time, a signal is skipped if
it comes before the previous exit + that trade's cool or outside the day type's window, a signal without a trade
(no strike / price) is skipped without blocking. Scored with arena.stats on the evaluate day lists."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
PRIO = {"champ": 0, "w10": 1, "w60": 2, "f10": 3, "orb": 4, "xf": 5, "f3": 6, "f60": 7}
_C = {}


def load(split):
    if split not in _C:
        c = pd.read_parquet(os.path.join(HERE, f"cand_{split}.parquet"))
        dd = pd.read_parquet(os.path.join(HERE, f"days_{split}.parquet"))
        c = c.merge(dd.drop(columns=["typ", "dte"]), on="day", how="left")
        c["prio"] = c.fam.map(PRIO)
        c = c.sort_values(["day", "i", "prio"], kind="stable").reset_index(drop=True)
        _C[split] = (c, dd)
    return _C[split]


def account(c, allow):
    """allow: boolean mask over c. Returns the taken trades."""
    x = c[allow & c.ok.astype(bool)]
    out = []
    for day, g in x.groupby("day", sort=False):
        base = arena.EXP if g.typ.iat[0] == "expiry" else arena.NORM
        free = base["t0"]
        for r in g.itertuples(index=False):
            if r.i < free or r.i < base["t0"] or r.i > base["t1"]:
                continue
            out.append(dict(day=day, typ=r.typ, fam=r.fam, i_in=int(r.i_in), i_out=int(r.i_out), side=r.side, ret=float(r.ret), pb=r.pb, why=r.why))
            free = int(r.i_out) + int(r.cool)
    return pd.DataFrame(out, columns=["day", "typ", "fam", "i_in", "i_out", "side", "ret", "pb", "why"])


CH = None


def score(T, split, name, dd):
    global CH
    if CH is None:
        CH = arena.champion_trades()
    rows = []
    for typ in ("normal", "expiry"):
        days = dd[dd.typ == typ].day.tolist()
        Tt = T[T.day.isin(days)] if len(T) else T
        s = arena.stats(Tt, days)
        cs = arena.stats(CH[CH.day.isin(days)], days)
        rows.append(dict(idea=name, split=split, days=typ, **s, champ_trades=cs.get("trades", 0), champ_per_day=cs.get("per_day"),
                         champ_day_sum=cs.get("day_sum", 0), champ_t=cs.get("t"), champ_winners=cs.get("winners"),
                         gain_vs_champ=round(s.get("day_sum", 0) - cs.get("day_sum", 0), 1)))
    days = dd.day.tolist()
    s = arena.stats(T, days); cs = arena.stats(CH[CH.day.isin(days)], days)
    rows.append(dict(idea=name, split=split, days="both", **s, champ_trades=cs.get("trades", 0), champ_per_day=cs.get("per_day"),
                     champ_day_sum=cs.get("day_sum", 0), champ_t=cs.get("t"), champ_winners=cs.get("winners"),
                     gain_vs_champ=round(s.get("day_sum", 0) - cs.get("day_sum", 0), 1)))
    return pd.DataFrame(rows)


def show(R):
    cols = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
            "champ_per_day", "champ_day_sum", "champ_t", "gain_vs_champ"]
    with pd.option_context("display.width", 260, "display.max_columns", 40):
        print(R[[k for k in cols if k in R]].to_string(index=False))
