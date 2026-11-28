"""Run many kcp variants over one split in ONE pass over the sessions (each session loaded once), score each exactly as
arena.evaluate does (arena.run_day / arena.stats / arena.pool, champion pooled), and arena.record every variant.

    py -3.13 sweep.py <variants module> [split]       the module defines VARIANTS = {name: signals(ctx) function}
"""
import os, sys, time, json, importlib.util
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "kalman_cp"

# per-day memo of the contract price series (pure caching, the pricing itself is arena's)
_orig = arena.realiv_series
_MEMO = {}


def _memo_realiv(D, K, side):
    key = (D["day"], float(K), side)
    if key not in _MEMO:
        if len(_MEMO) > 64:
            _MEMO.clear()
        _MEMO[key] = _orig(D, K, side)
    return _MEMO[key]


arena.realiv_series = _memo_realiv


def day_lists(days):
    out = {}
    for typ in ("normal", "expiry"):
        out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return out


def run(variants, split="found", day_types=("normal", "expiry"), note="", save=True):
    days = arena.sessions(split)
    T = {k: [] for k in variants}
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for k, g in variants.items():
            T[k] += arena.run_day(ctx, g(ctx) or [])
        if n % 20 == 0:
            print(f"  {split} {n}/{len(days)} {time.time() - t0:.0f}s", flush=True)
    C = arena.champion_trades()
    DL = day_lists(days)
    allR = []
    for k in variants:
        Tk = pd.DataFrame(T[k])
        rows = []
        for typ in day_types:
            dd = DL[typ]
            Tt = Tk[Tk.day.isin(dd)] if len(Tk) else Tk
            r = dict(idea=k, split=split, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            rows.append(r)
        R = pd.DataFrame(rows)
        arena.record(THEME, k, R, note or f"sweep {split}")
        allR.append(R)
        if save and len(Tk):
            Tk.assign(variant=k, split=split).to_parquet(os.path.join(HERE, "trades", f"{split}__{k}.parquet"))
    R = pd.concat(allR, ignore_index=True)
    print(f"done {split} in {time.time() - t0:.0f}s")
    return R


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "trades"), exist_ok=True)
    spec = importlib.util.spec_from_file_location("vmod", sys.argv[1])
    vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
    split = sys.argv[2] if len(sys.argv) > 2 else "found"
    R = run(vm.VARIANTS, split, note=getattr(vm, "NOTE", ""))
    out = os.path.join(HERE, f"R_{os.path.basename(sys.argv[1]).replace('.py', '')}_{split}.csv")
    R.to_csv(out, index=False)
    arena.report(R)
