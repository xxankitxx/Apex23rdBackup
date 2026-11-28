"""expiry agent lab: shared helpers (my folder only).

* memoised contract pricing inside THIS process (arena._price wrapped; identical numbers, nothing shared edited);
* feats(ctx): causal per-minute features at the decision second i = 60*m + 59 (rows <= i only);
* table(days, exits): every minute x side x exit ladder priced and exited by arena.run_day (one signal per call), so
  rule ideas can be explored on the harness's own trade outcomes;
* evaluate_many(variants, split): many generators scored in one pass over the sessions with arena.run_day,
  arena.stats and arena.pool exactly as arena.evaluate does, each variant logged with arena.record.
"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL

THEME = "expiry"
OUT = r"D:\ApexOptions\data\research\14nov\agents\expiry"
N = FL.N
_pc = {}
_orig = arena._price


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached

EXITS = {
    "E": {},                                                   # the champion's expiry ladder (sl .15, trail 25, 15 min, pex, ptrail, dt .65)
    "E52": {"dt": 0.52},                                       # same ladder, at the money
    "W": {"sl": 0.30, "trail": 40.0, "hold": 1800},            # wider stop / trail, 30 minutes
    "L": {"sl": 0.35, "trail": 60.0, "hold": 3600},            # fade-style: room to work, an hour
}


def expiry_days(split):
    return [d for d in arena.sessions(split) if arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def feats(ctx):
    """per minute 1..324 (decision second i = 60m+59): causal features."""
    D, X, M, me = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
    fs = D["fs"]
    mins = np.arange(1, 325)
    rows = mins * 60 + 59
    em = float(me["em"]) if me.get("em") else np.nan
    f = fs[rows]
    F = pd.DataFrame({"day": ctx["day"], "m": mins, "i": rows, "f": f, "em": em})
    for L in (300, 600, 900, 1200, 1800, 3600):
        F[f"z{L // 60}"] = X[f"mom{L}"][rows] / em
    for W in (300, 1200, 3600):
        F[f"er{W // 60}"] = X[f"er{W}"][rows]
    for W in (900, 1800, 3600):
        rg = X[f"rng{W}"][rows]
        F[f"pos{W // 60}"] = (f - X[f"lo{W}"][rows]) / np.where(rg > 0, rg, np.nan) - 0.5
        F[f"rngz{W // 60}"] = rg / em
    dhi = pd.Series(fs).cummax().to_numpy(); dlo = pd.Series(fs).cummin().to_numpy()
    F["daypos"] = (f - dlo[rows]) / np.where(dhi[rows] - dlo[rows] > 0, dhi[rows] - dlo[rows], np.nan) - 0.5
    F["dayrngz"] = (dhi[rows] - dlo[rows]) / em
    op = me["open"]
    F["fromopen_z"] = (f - op) / em
    F["gap_z"] = (me["gap"] or 0.0) / em
    pc = me["pc"]
    # opening range 09:15-09:30 (rows 0..899), known from row 899 on
    orh, orl = np.nanmax(fs[:900]), np.nanmin(fs[:900])
    F["or_up"] = np.where(rows >= 900, (f - orh) / em, np.nan); F["or_dn"] = np.where(rows >= 900, (orl - f) / em, np.nan)
    # realised vs implied: 15-minute realised sd of 1-second changes (points) vs the model sigma for 15 min
    r1 = np.diff(fs, prepend=np.nan); r1 = np.where(np.isfinite(r1), r1, 0.0)
    rv15 = np.sqrt(FL.roll_sum(r1 * r1, 900))[rows]
    F["rv15_rel"] = rv15 / X["em15"][rows]
    F["k100"] = ((f + 50) % 100) - 50                         # signed distance from the nearest 100 strike
    F["k50"] = ((f + 25) % 50) - 25
    if M is not None:
        Mm = M.set_index("minute")
        for c in ("o_iv", "o_iv5", "o_iv15", "o_iv_rich", "o_skew", "o_pcr", "o_wall_call", "o_wall_call_dist", "o_wall_put", "o_wall_put_dist",
                  "o_oi_call15", "o_oi_put15", "o_vol_pace", "hw_lead5", "hw_lead15", "sis_lead5", "sis_lead15", "hw_brd5", "f_vwap_d"):
            if c in Mm:
                F[c] = Mm[c].reindex(mins).to_numpy()
    return F


def table(days, exits=EXITS, every=1):
    rows = []
    t0 = time.time()
    feats_all = []
    for n, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        Fd = feats(ctx)
        feats_all.append(Fd)
        for m, i in zip(Fd.m.to_numpy()[::every], Fd.i.to_numpy()[::every]):
            for side in ("CE", "PE"):
                for ek, ex in exits.items():
                    T = arena.run_day(ctx, [(int(i), side, "t", ex)])
                    if T:
                        t = T[0]
                        rows.append(dict(day=d, m=int(m), i=int(i), side=side, ex=ek, ret=t["ret"], peak=t["peak"], hold=t["hold_s"],
                                         why=t["why"], i_out=t["i_out"], i_in=t["i_in"], K=t["K"], e=t["e"]))
        _pc.clear()
        print(" ", n, d, len(rows), round(time.time() - t0), flush=True)
    return pd.DataFrame(rows), pd.concat(feats_all, ignore_index=True)


def rows_for(name, sp, T, days, C, day_types=("expiry",)):
    rows = []
    for typ in day_types:
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split=sp, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
    return rows


def evaluate_many(variants, split="found", day_types=("expiry",), record=True, note="", save_trades=None):
    days = arena.sessions(split)
    C = arena.champion_trades()
    acc = {k: [] for k in variants}
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for k, g in variants.items():
            acc[k] += arena.run_day(ctx, g(ctx) or [])
        _pc.clear()
    out = {}; allT = []
    for k in variants:
        T = pd.DataFrame(acc[k])
        if len(T):
            T["split"] = split; T["variant"] = k
            allT.append(T)
        R = pd.DataFrame(rows_for(k, split, T, days, C, day_types))
        out[k] = R
        if record:
            arena.record(THEME, k, R, note)
    if save_trades and allT:
        pd.concat(allT, ignore_index=True).to_parquet(save_trades)
    print("  evaluate_many", split, len(variants), "variants", round(time.time() - t0), "s", flush=True)
    return out


def show(out):
    R = pd.concat(out.values(), ignore_index=True) if isinstance(out, dict) else out
    cols = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up",
            "worst_day", "best_day", "champ_day_sum", "pooled_day_sum", "pooled_gain", "pooled_winners", "champ_winners"]
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_rows", 400):
        print(R[[c for c in cols if c in R]].to_string(index=False))
    return R
