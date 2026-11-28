"""heavyweights / scrn: FAST SCREENING on the found split only. Signals (day, minute, side, lad) are walked one position
at a time (arena.run_day's rule: skip while i < previous exit + cool) through the outcome tables (each entry exited by
arena's own exit_ladder): x4_tab_found.parquet (H5/H10/H20 fixed holds, S20) and sisters/tab_found.parquet (A = the
harness default ladder, B, C). Scored alone and pooled with the champion with arena.stats / arena.pool.
Screening numbers are NOT the reported numbers: finalists go through arena.evaluate."""
import os, sys
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
_S = {}


def load(split="found"):
    if split in _S:
        return _S[split]
    T1 = pd.read_parquet(os.path.join(HERE, f"x4_tab_{split}.parquet"))
    T2 = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\sisters\tab_found.parquet")
    T = pd.concat([T1[["day", "minute", "side", "lad", "i_in", "i_out", "ret"]], T2[["day", "minute", "side", "lad", "i_in", "i_out", "ret"]]])
    look = {(r.day, r.minute, r.side, r.lad): (r.i_in, r.i_out, r.ret) for r in T.itertuples()}
    days = arena.sessions(split)
    dd = {}
    for typ in ("normal", "expiry"):
        dd[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                   and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    C = arena.champion_trades()
    _S[split] = (look, dd, C)
    return _S[split]


def simulate(sig, split="found", cool=60):
    look, dd, C = load(split)
    S = sig if isinstance(sig, pd.DataFrame) else pd.DataFrame(list(sig), columns=["day", "minute", "side", "lad"])
    out = []
    if not len(S):
        return pd.DataFrame(columns=["day", "minute", "side", "lad", "i_in", "i_out", "ret"])
    for d, g in S.sort_values(["day", "minute"]).groupby("day", sort=False):
        free = 60
        for r in g.itertuples():
            i = 60 * r.minute + 59
            if i < free:
                continue
            t = look.get((d, r.minute, r.side, r.lad))
            if t is None:
                continue
            out.append(dict(day=d, minute=r.minute, side=r.side, lad=r.lad, i_in=t[0], i_out=t[1], ret=t[2]))
            free = t[1] + cool
    return pd.DataFrame(out, columns=["day", "minute", "side", "lad", "i_in", "i_out", "ret"])


def score(T, split="found", name="", types=("normal", "expiry")):
    look, dd, C = load(split)
    rows = []
    for typ in types:
        Tt = T[T.day.isin(dd[typ])] if len(T) else T
        s = arena.stats(Tt, dd[typ])
        Ct = C[C.day.isin(dd[typ])]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd[typ]), arena.stats(both, dd[typ])
        rows.append(dict(name=name, days=typ, n=s.get("trades", 0), per_day=s.get("per_day"), win=s.get("winners"), per_trade=s.get("per_trade"),
                         day_sum=s.get("day_sum"), t=s.get("t"), up=s.get("days_up"), dn=s.get("days_down"), worst=s.get("worst_day"),
                         champ=sc.get("day_sum"), pooled=sb.get("day_sum"), gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1)))
    return rows


def show(rows, sort=None):
    R = pd.DataFrame(rows)
    if sort:
        R = R.sort_values(sort, ascending=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 500):
        print(R.to_string(index=False))
    return R
