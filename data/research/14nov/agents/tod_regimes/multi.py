"""Score several variants of the time-of-day generator in ONE pass over the found split, exactly as arena.evaluate does
(arena.context, arena.run_day, arena.pool, arena.stats, the cached champion trades), with arena's pricing memoised per
day. Every variant is logged with arena.record (the multiple-testing count)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, lab1s
import tod

_orig = arena._price
_memo = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _memo:
        _memo[k] = _orig(D, K, side, mode)
    return _memo[k]


arena._price = _price
H = os.path.dirname(os.path.abspath(__file__))


def score(variants, split="found", day_types=("normal", "expiry"), theme="tod_regimes", note=""):
    days = arena.sessions(split)
    C = arena.champion_trades()
    allT = {k: [] for k in variants}
    for d in days:
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _memo.clear()
        for k, g in variants.items():
            allT[k] += arena.run_day(ctx, g(ctx) or [])
    out = {}
    for k in variants:
        T = pd.DataFrame(allT[k])
        rows = []
        for typ in day_types:
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=k, split=split, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            rows.append(r)
        R = pd.DataFrame(rows)
        arena.record(theme, k, R, note)
        if len(T):
            T.to_parquet(os.path.join(H, f"trades_{split}_{k}.parquet"))
        out[k] = R
    return out


if __name__ == "__main__":
    T1 = tod
    V = {
        "A_base": tod.make(),
        "B_plus_brk60_morning": tod.make(regimes=tod.BASE["regimes"] + [(tod.T0945, tod.T1100, "fade", ["BRK60"])]),
        "D_fade_only": tod.make(regimes=[tod.BASE["regimes"][0]]),
        "E_follow_only": tod.make(regimes=[tod.BASE["regimes"][1]]),
        "F_minimal_S10fade_S60follow": tod.make(regimes=[(tod.T0945, tod.T1300, "fade", ["S10"]), (tod.T1300, tod.T1430, "follow", ["S60"])]),
        "G1_looser_z": tod.make(z=dict(S10=0.15, S60=0.4, S20H=0.4)),
        "G2_tighter_z": tod.make(z=dict(S10=0.25, S60=0.6, S20H=0.6)),
        "H_follow_to_1500": tod.make(regimes=[tod.BASE["regimes"][0], (tod.T1300, 22501, "follow", ["S60", "S20H", "DAYX"])]),
        "I_fade_from_0915": tod.make(regimes=[(0, tod.T1300, "fade", ["S10", "ORB15", "DAYX"]), tod.BASE["regimes"][1]]),
    }
    t0 = time.time()
    res = score(V, note="found-only tuning pass 1 (multi.py)")
    R = pd.concat(res.values(), ignore_index=True)
    R.to_csv(os.path.join(H, "multi_found_pass1.csv"), index=False)
    arena.report(R)
    print("secs", round(time.time() - t0))
