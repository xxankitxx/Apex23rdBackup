"""r2_orb_late_plus: a one-pass mirror of arena.evaluate for many variants (contexts loaded once per session, contract
prices memoised per session inside THIS process; arena.run_day, arena.stats and arena.pool are used unchanged), plus
the robustness extras: entry delays, a side-coin null at the same seconds, a random-time null at the same trade count,
top-5 shares and the champion trades an idea displaces in the pooled account."""
import os, sys, time, zlib
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, lab1s

THEME = "r2_orb_late_plus"
HERE = os.path.dirname(os.path.abspath(__file__))
_PC = {}; _DAY = [None]
_orig = arena._price


def _memo(D, K, side, mode):
    if D["day"] != _DAY[0]:
        _PC.clear(); _DAY[0] = D["day"]
    k = (K, side, mode)
    if k not in _PC:
        _PC[k] = _orig(D, K, side, mode)
    return _PC[k]


arena._price = _memo


def day_list(split, typ):
    days = arena.sessions(split)
    meta = lab1s.meta()
    return [d for d in days if d in meta and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def _rng(day, salt):
    return np.random.default_rng(zlib.crc32((day + salt).encode()))


def run_pass(split, variants, nulls=(), delays=(), log=None):
    """variants: {name: (fn, day_types)}; delays: [(base, sec)] -> name base+d{sec};
    nulls: [(base, kind, seeds)] kind 'rside' (same signals, coin side) or 'rtime' (same trades a day, random second in
    the base's own minute range, coin side, the base's exits) -> names base+'~rside'/'~rtime' with a 'seed' column."""
    out = {n: [] for n in variants}
    for b, s in delays:
        out[f"{b}+d{s}"] = []
    for b, k, _ in nulls:
        out[f"{b}~{k}"] = []
    t0 = time.time()
    days = arena.sessions(split)
    for n_d, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sigs, trs = {}, {}
        for name, (fn, dts) in variants.items():
            if typ not in dts:
                continue
            s = fn(ctx) or []
            sigs[name] = s
            t = arena.run_day(ctx, s)
            trs[name] = t
            out[name] += t
        for b, sec in delays:
            if b in sigs:
                s2 = [(x[0] + sec,) + tuple(x[1:]) for x in sigs[b]]
                out[f"{b}+d{sec}"] += arena.run_day(ctx, s2)
        for b, kind, seeds in nulls:
            if b not in sigs:
                continue
            S, Tb = sigs[b], trs[b]
            for sd in range(seeds):
                r = _rng(d, f"{b}{kind}{sd}")
                if kind == "rside":
                    s2 = [(x[0], "CE" if r.random() < 0.5 else "PE") + tuple(x[2:]) for x in S]
                    tt = arena.run_day(ctx, s2)
                else:
                    if not Tb:
                        continue
                    by_i = {x[0]: x for x in S}
                    lo = min(x[0] for x in S); hi = max(x[0] for x in S)
                    lo = min(lo, 60 * 60 + 59); hi = max(hi, 255 * 60)   # at least 10:15 .. 13:30
                    tt = []; free = lo
                    for t in Tb:
                        src = by_i.get(t["i_in"] - 1)
                        ex = src[3] if src is not None and len(src) > 3 else None
                        if free >= hi:
                            break
                        i = int(r.integers(free, hi))
                        side = "CE" if r.random() < 0.5 else "PE"
                        got = arena.run_day(ctx, [(i, side, "null", ex) if ex else (i, side, "null")])
                        if got:
                            tt += got; free = got[-1]["i_out"] + 60
                for t in tt:
                    t["seed"] = sd
                out[f"{b}~{kind}"] += tt
        if log and n_d % 20 == 0:
            print(f"{split} {n_d}/{len(days)} {d} {time.time() - t0:.0f}s", file=log, flush=True)
    return {k: pd.DataFrame(v) for k, v in out.items()}


_C = [None]


def champ():
    if _C[0] is None:
        _C[0] = arena.champion_trades()
    return _C[0]


def rows(name, T, split, dts):
    C = champ()
    R = []
    for typ in dts:
        dd = day_list(split, typ)
        Tt = T[T.day.isin(dd)] if len(T) and "day" in T else pd.DataFrame()
        r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        if len(Tt):
            dsum = Tt.groupby("day").ret.apply(lambda x: 100 * (np.prod(1 + x.to_numpy() / 100) - 1)).reindex(dd).fillna(0.0)
            tot = float(Tt.ret.sum())
            r["top5_trade_share"] = round(float(Tt.ret.nlargest(5).sum()) / tot, 2) if tot > 0 else None
            r["top5_day_share"] = round(float(dsum.nlargest(5).sum()) / float(dsum.sum()), 2) if dsum.sum() > 0 else None
            r["ex_top5_days"] = round(float(dsum.sum() - dsum.nlargest(5).sum()), 1)
            r["median_day_traded"] = round(float(dsum[dsum.index.isin(Tt.day.unique())].median()), 2)
            kept = set(zip(both.day, both.i_in)) if len(both) else set()
            disp = Ct[[(a, b) not in kept for a, b in zip(Ct.day, Ct.i_in)]]
            r["champ_displaced_n"] = int(len(disp)); r["champ_displaced_ret"] = round(float(disp.ret.sum()), 1)
            r["why"] = Tt.why.value_counts().to_dict().__repr__()
        R.append(r)
    return pd.DataFrame(R)


def null_rows(name, T, split, dts):
    """distribution over seeds of the null's day_sum / per_trade."""
    R = []
    for typ in dts:
        dd = day_list(split, typ)
        if not len(T):
            continue
        Tt = T[T.day.isin(dd)]
        ds, pt, nt = [], [], []
        for sd, g in Tt.groupby("seed"):
            s = arena.stats(g.drop(columns="seed"), dd)
            ds.append(s.get("day_sum", 0)); pt.append(s.get("per_trade", np.nan)); nt.append(s.get("trades", 0))
        if ds:
            R.append(dict(idea=name, split=split, days=typ, seeds=len(ds), trades_mean=round(float(np.mean(nt)), 1),
                          day_sum_mean=round(float(np.mean(ds)), 1), day_sum_sd=round(float(np.std(ds, ddof=1)), 1) if len(ds) > 1 else None,
                          day_sum_p90=round(float(np.percentile(ds, 90)), 1), day_sum_max=round(float(np.max(ds)), 1),
                          per_trade_mean=round(float(np.nanmean(pt)), 2)))
    return pd.DataFrame(R)


COLS = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
        "best_day", "pooled_gain", "champ_day_sum", "top5_trade_share", "top5_day_share", "ex_top5_days", "median_day_traded",
        "champ_displaced_n", "champ_displaced_ret"]


def show(R, fh=None):
    with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_rows", 500):
        s = R[[c for c in COLS if c in R]].to_string(index=False)
    print(s, flush=True)
    if fh:
        print(s, file=fh, flush=True)
