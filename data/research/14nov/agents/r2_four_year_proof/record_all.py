"""record every variant this theme scored (arena.record, the multiple-testing log): found (arm A = the arena itself,
pooled with the champion priced the same way) and the pre-holdout four-year port (arm C, calibrated)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import port, arena, analyze as A

OUT = port.HERE
offs = json.load(open(os.path.join(OUT, "haircut.json")))
F = pd.read_parquet(os.path.join(OUT, "trades_found.parquet"))
P = pd.read_parquet(os.path.join(OUT, "trades_pre.parquet"))
assert P.day.max() < port.HOLD0


def rows(v, T, C, split, daylist, off=0.0):
    out = []
    for typ in ("normal", "expiry"):
        dl = daylist(typ)
        Tt = T[T.day.isin(dl)].assign(ret=lambda x: x.ret - off) if len(T) else T
        Ct = C[C.day.isin(dl)].assign(ret=lambda x: x.ret - off) if len(C) else C
        r = dict(idea=v, split=split, days=typ, **arena.stats(Tt, dl))
        both = arena.pool(Ct, Tt) if len(Tt) and len(Ct) else (Ct if len(Ct) else Tt)
        sc, sb = arena.stats(Ct, dl), arena.stats(both, dl)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), pooled_trades=sb.get("trades", 0),
                 pooled_day_sum=sb.get("day_sum", 0), pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        out.append(r)
    return out


if __name__ == "__main__":
    for v in sorted(F.variant.unique()):
        if v == "champion":
            continue
        fa = F[(F.variant == v) & (F.arm == "A")]; ca = F[(F.variant == "champion") & (F.arm == "A")]
        pc = P[P.variant == v]; cc = P[P.variant == "champion"]
        R = rows(v, fa, ca, "found", A.found_daylist) + rows(v, pc, cc, "pre4y_1m_model_raw", A.pre_daylist)
        for typ in ("normal", "expiry"):
            R += [r for r in rows(v, pc, cc, "pre4y_1m_model_cal", A.pre_daylist, offs[typ]) if r["days"] == typ]
        R = pd.DataFrame(R)
        arena.record(port.THEME, f"port4y_{v}", R, note="unchanged generator; found = arena (arm A); pre4y = 1-minute bars before 2024-11-14, "
                     f"synthetic per-second path, snapped to minute close, model option; cal = minus {offs} per trade")
        print(v, "recorded")
    # second pass: the three-fade book with its three exit ladders
    F3 = pd.read_parquet(os.path.join(OUT, "trades_found_fade3.parquet")); P3 = pd.read_parquet(os.path.join(OUT, "trades_pre_fade3.parquet"))
    assert P3.day.max() < port.HOLD0
    for v in sorted(F3.variant.unique()):
        fa = F3[(F3.variant == v) & (F3.arm == "A")]; ca = F[(F.variant == "champion") & (F.arm == "A")]
        pc = P3[P3.variant == v]; cc = P[P.variant == "champion"]
        R = rows(v, fa, ca, "found", A.found_daylist) + rows(v, pc, cc, "pre4y_1m_model_raw", A.pre_daylist)
        for typ in ("normal", "expiry"):
            R += [r for r in rows(v, pc, cc, "pre4y_1m_model_cal", A.pre_daylist, offs[typ]) if r["days"] == typ]
        arena.record(port.THEME, f"port4y_{v}", pd.DataFrame(R), note="second pass (exits_fade book), same port and haircut")
        print(v, "recorded")
    for nm in ("buckets_pre", "buckets_found"):
        B = pd.read_csv(os.path.join(OUT, nm + ".csv"))
        arena.record(port.THEME, f"tod_{nm}", B, note="time-of-day test: 5 price triggers x follow/fade + random, one bucket at a time; "
                     "pre = 1-minute port before 2024-11-14 (calibrated), found = arena (A) and port (C)")
        print(nm, "recorded", len(B), "cells")
