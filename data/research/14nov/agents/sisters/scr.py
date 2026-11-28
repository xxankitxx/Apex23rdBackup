"""sisters / scr: FAST SCREENING on the found split only. A rule's signals (day, minute, side, ladder) are walked one
position at a time (arena.run_day's rule: skip while i < previous exit + cool) through tab_found.parquet (each
entry's outcome computed by arena's own exit_ladder, identical to run_day), then scored alone and pooled with the
champion with arena.stats / arena.pool. Screening numbers are NOT the reported numbers: finalists go through
arena.evaluate / the sweep (arena.run_day on the real signal list)."""
import os, sys
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = r"D:\ApexOptions\data\research\14nov\agents\sisters"
_S = {}


def load(split="found"):
    if split in _S:
        return _S[split]
    T = pd.read_parquet(os.path.join(HERE, f"tab_{split}.parquet"))
    look = {(r.day, r.minute, r.side, r.lad): (r.i_in, r.i_out, r.ret) for r in T.itertuples()}
    days = arena.sessions(split)
    dd = {}
    for typ in ("normal", "expiry"):
        dd[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                   and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    C = arena.champion_trades()
    _S[split] = (look, dd, C, set(T.day.unique()))
    return _S[split]


def simulate(sig, split="found", cool=60):
    """sig: iterable of (day, minute, side, lad) -> trades DataFrame (one position at a time per day)."""
    look, dd, C, have = load(split)
    S = pd.DataFrame(list(sig), columns=["day", "minute", "side", "lad"]) if not isinstance(sig, pd.DataFrame) else sig
    out = []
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
    look, dd, C, have = load(split)
    rows = []
    for typ in types:
        Tt = T[T.day.isin(dd[typ])] if len(T) else T
        s = arena.stats(Tt, dd[typ])
        Ct = C[C.day.isin(dd[typ])]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd[typ]), arena.stats(both, dd[typ])
        rows.append(dict(name=name, days=typ, n=s.get("trades", 0), per_day=s.get("per_day"), win=s.get("winners"), per_trade=s.get("per_trade"),
                         day_sum=s.get("day_sum"), t=s.get("t"), up=s.get("days_up"), dn=s.get("days_down"), worst=s.get("worst_day"),
                         champ=sc.get("day_sum"), pooled=sb.get("day_sum"), gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1),
                         pwin=sb.get("winners"), cwin=sc.get("winners")))
    return rows


def show(rows):
    R = pd.DataFrame(rows)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 500):
        print(R.to_string(index=False))
    return R


# ── features per minute (only rows <= the decision minute are used) ────────────────────────────────────────────────
def feats(M):
    """derived sister features from one session's M (DataFrame, minutes 5..344). Every column at row m uses rows <= m."""
    g = M.copy().reset_index(drop=True)
    n1 = g.f_mom1.fillna(0.0).to_numpy()
    b1 = g.sis_ban1.fillna(0.0).to_numpy(); f1 = g.sis_fin1.fillna(0.0).to_numpy()
    g["npath"] = g.f_from_open
    g["bpath"] = np.cumsum(b1); g["fpath"] = np.cumsum(f1)
    g["rel_b"] = np.cumsum(b1 - n1); g["rel_f"] = np.cumsum(f1 - n1)
    g["relcum"] = 0.5 * (g.rel_b + g.rel_f)
    for W in (20, 60):
        for c in ("npath", "bpath", "fpath"):
            s = g[c]
            g[f"{c}_hi{W}"] = s.shift(1).rolling(W, min_periods=W // 2).max()
            g[f"{c}_lo{W}"] = s.shift(1).rolling(W, min_periods=W // 2).min()
    # rolling 30-min correlation of 1-min moves, nifty vs banknifty
    g["corr30"] = pd.Series(n1).rolling(30, min_periods=20).corr(pd.Series(b1)).to_numpy()
    # banknifty beta-adjusted lead: banknifty k-min move scaled by its rolling beta to nifty, minus nifty's
    vb = pd.Series(b1 * b1).rolling(60, min_periods=20).sum(); cb = pd.Series(b1 * n1).rolling(60, min_periods=20).sum()
    beta = (cb / vb.where(vb > 0)).clip(0.2, 1.5).fillna(0.6).to_numpy()
    g["beta_b"] = beta
    for k in (1, 3, 5, 15):
        bk = pd.Series(b1).rolling(k, min_periods=k).sum().to_numpy(); nk = pd.Series(n1).rolling(k, min_periods=k).sum().to_numpy()
        g[f"blead{k}"] = beta * bk - nk
    return g
