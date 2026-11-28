"""score gap rules on the event library (found split only), with the harness's stats and pool."""
import os, sys, pickle, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))
SP = "found"
EV = pd.read_parquet(os.path.join(HERE, f"ev_{SP}.parquet"))
INFO = pickle.load(open(os.path.join(HERE, f"info_{SP}.pkl"), "rb"))
META = lab1s.meta(); KS = sorted(META)
EVD = {d: g.set_index(["k", "side"]) for d, g in EV.groupby("day")}
C = arena.champion_trades()


def bars(d):
    """1-minute future bars minus basis, spot-corrected gap (em units), prior close / high / low in the same units."""
    m = META[d]; P = META[KS[KS.index(d) - 1]]
    b = m["basis"]; o, h, l, c = (np.asarray(m[k], float) - b for k in "ohlc")
    pcs = P["c"][-1] - P["basis"]; phs = P["h"].max() - P["basis"]; pls = P["l"].min() - P["basis"]
    em = m["em"]
    return dict(o=o, h=h, l=l, c=c, pc=pcs, ph=phs, pl=pls, em=em, g=(o[0] - pcs) / em, prng=(phs - pls) / em, dte=m["dte"])


BARS = {d: bars(d) for d in INFO}
DAYS = arena.sessions(SP)
DT = {typ: [d for d in DAYS if d in META and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))] for typ in ("normal", "expiry")}


def run(rule, var="def", cool=60, days=None):
    out = []
    for d in (days or INFO):
        B = BARS[d]
        sig = rule(B) or []
        if d not in EVD:
            continue
        E = EVD[d]; free = 0
        for k, side, *tag in sorted(sig):
            i = 60 * k + 59
            if i < free or (k, side) not in E.index:
                continue
            r = E.loc[(k, side)]
            if not np.isfinite(r[f"ret_{var}"]):
                continue
            out.append(dict(day=d, i_in=i + 1, i_out=int(r[f"out_{var}"]), ret=float(r[f"ret_{var}"]), side=side, k=k,
                            why=r[f"why_{var}"], tag=tag[0] if tag else ""))
            free = int(r[f"out_{var}"]) + cool
    return pd.DataFrame(out)


def score(rule, name, var="def", show=True, types=("normal", "expiry")):
    T = run(rule, var)
    res = []
    for typ in types:
        dd = DT[typ]
        Tt = T[T.day.isin(dd)] if len(T) else T
        s = arena.stats(Tt, dd)
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        s.update(name=name, var=var, typ=typ, pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), champ=sc.get("day_sum"))
        res.append(s)
    R = pd.DataFrame(res)
    if show:
        cols = ["name", "var", "typ", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day", "pooled_gain"]
        print(R[[c for c in cols if c in R]].to_string(index=False, header=show == "h"))
    return R


def log(theme_rows, note):
    R = pd.concat(theme_rows, ignore_index=True)
    arena.record("gap", "library-scan", R.assign(split=SP), note)
