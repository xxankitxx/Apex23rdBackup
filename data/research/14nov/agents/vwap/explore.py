"""One pass over the FOUND sessions, many VWAP variants at once (tuning half only). Every variant is scored exactly as
arena.evaluate scores it (same run_day, same stats, same pooling with the cached champion) and logged with
arena.record("vwap", ...). Pricing is memoised per (day, strike, side) so variants share it (no change to results).

    py -3.13 explore.py <stage>"""
import os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena, lab1s
import vwap_lib as VL, sigs as S

_PC = {}
_orig_price = arena._price


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        if len(_PC) > 64:
            _PC.clear()
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price_memo

REV = dict(hold=2700, trail=30.0)              # a reversion ladder: shorter hold, tighter trail
REV2 = dict(hold=1800, trail=25.0, tp=0.30)


def variants(stage):
    V = {}
    if stage == 1:
        for z in (0.35, 0.5, 0.65, 0.8):
            V[f"fade_em{z}"] = (S.fade, dict(unit="em", z=z))
        for z in (1.5, 2.0, 2.5):
            V[f"fade_sd{z}"] = (S.fade, dict(unit="sd", z=z))
        for z in (1.0, 1.5, 2.0):
            V[f"fade_rv{z}"] = (S.fade, dict(unit="rv", z=z))
        for z in (0.5, 0.65):
            V[f"fade_em{z}_turn3"] = (S.fade, dict(unit="em", z=z, turn=3.0))
        V["fade_sd2.0_turn3"] = (S.fade, dict(unit="sd", z=2.0, turn=3.0))
        V["fade_em0.5_er0.35"] = (S.fade, dict(unit="em", z=0.5, er=0.35))
        V["hold_q0.9_b0.06"] = (S.hold, dict())
        V["hold_q0.8_b0.10"] = (S.hold, dict(q=0.8, b=0.10, b2=0.04))
        V["hold_q0.9_b0.06_rs12"] = (S.hold, dict(rs=12.0))
        V["reclaim_d0.25"] = (S.reclaim, dict(d=0.25))
        V["reclaim_d0.10_L600"] = (S.reclaim, dict(d=0.10, L=600))
        V["reclaim_d0.40_L3600"] = (S.reclaim, dict(d=0.40, L=3600))
        V["away_z0.3"] = (S.away, dict(z=0.3))
        V["away_z0.5"] = (S.away, dict(z=0.5))
    if stage == 2:
        C = dict(unit="sd", t1=16200)             # 13:45 cut: every stage-1 fade lost from 13:45 (4 of 4 variants)
        for z in (1.75, 2.0, 2.25):
            V[f"sd{z}_t13:45"] = (S.fade, dict(C, z=z))
        B = dict(C, z=2.0)
        V["sd2.0_t13:45_rev"] = (S.fade, dict(B, ex=dict(hold=2700, trail=30.0)))
        V["sd2.0_t13:45_trail60"] = (S.fade, dict(B, ex=dict(trail=60.0)))
        V["sd2.0_t13:45_sl20"] = (S.fade, dict(B, ex=dict(sl=0.20)))
        V["sd2.0_t13:45_tp30"] = (S.fade, dict(B, ex=dict(tp=0.30)))
        V["sd2.0_t13:45_stall"] = (S.fade, dict(B, ex=dict(stall=(900, 0.08, 0.04))))
        V["sd2.0_t13:45_gap900"] = (S.fade, dict(B, gap=900))
        V["sd2.0_t13:45_gap3600"] = (S.fade, dict(B, gap=3600))
        V["sd2.0_t13:45_t0_900"] = (S.fade, dict(B, t0=900))
        V["sd2.0_t13:45_t0_2700"] = (S.fade, dict(B, t0=2700))
        V["sd2.0_t13:45_emin0.15"] = (S.fade, dict(B, emin=0.15))
        V["sd2.0_t13:45_turn3"] = (S.fade, dict(B, turn=3.0))
        V["sd2.0_t13:45_turn1.5"] = (S.fade, dict(B, turn=1.5))
        V["roll2.0_t13:45"] = (S.fade, dict(B, anchor="roll"))
        V["roll2.5_t13:45"] = (S.fade, dict(B, anchor="roll", z=2.5))
    if stage == 3:
        B = dict(unit="sd", t1=16200, z=2.0)
        V["sd2.0_t13:45_trail50"] = (S.fade, dict(B, ex=dict(trail=50.0)))
        V["sd2.0_t13:45_trail80"] = (S.fade, dict(B, ex=dict(trail=80.0)))
        V["sd2.0_t13:45_emin0.10"] = (S.fade, dict(B, emin=0.10))
        V["sd2.0_t13:45_emin0.20"] = (S.fade, dict(B, emin=0.20))
        V["sd2.0_t13:45_emin0.15_trail60"] = (S.fade, dict(B, emin=0.15, ex=dict(trail=60.0)))
        V["sd2.0_t13:45_emin0.15_trail60_gap900"] = (S.fade, dict(B, emin=0.15, gap=900, ex=dict(trail=60.0)))
    if stage == 4:
        B = dict(unit="sd", t1=16200, z=2.0)
        V["sd2.0_t13:45_trail100"] = (S.fade, dict(B, ex=dict(trail=100.0)))
        V["sd2.0_t13:45_trail80_gap900"] = (S.fade, dict(B, gap=900, ex=dict(trail=80.0)))
        V["sd1.75_t13:45_trail80"] = (S.fade, dict(B, z=1.75, ex=dict(trail=80.0)))
        V["sd2.25_t13:45_trail80"] = (S.fade, dict(B, z=2.25, ex=dict(trail=80.0)))
    if stage == 5:                           # the three finalists through their own generator files, found, current data
        for f in ("gen_vband2.py", "gen_vband2_wide.py", "gen_vband2_wide_g15.py"):
            g = arena.load_gen(os.path.join(HERE, f))
            V["FOUNDRERUN_" + f[4:-3]] = ((lambda ctx, V_, _g=g: _g(ctx)), {})
    return V


def score(T, name):
    """rows exactly as arena.evaluate builds them, for the found split."""
    C = arena.champion_trades()
    days = arena.sessions("found")
    rows = []
    for typ in ("normal", "expiry"):
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split="found", days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
    return pd.DataFrame(rows)


def main(stage):
    VV = variants(stage)
    days = arena.sessions("found")
    out = {k: [] for k in VV}
    srcs = {}
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        V = VL.vwap(ctx)
        srcs[d] = V["src"]
        for k, (fn, kw) in VV.items():
            sg = fn(ctx, V, **kw)
            out[k] += arena.run_day(ctx, sg)
        _PC.clear()
        if n % 20 == 0:
            print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s", flush=True)
    allT = []
    res = []
    for k in VV:
        T = pd.DataFrame(out[k])
        R = score(T, k)
        arena.record("vwap", k, R, note=f"stage {stage} explore.py, found only; kw={VV[k][1]}")
        res.append(R)
        if len(T):
            allT.append(T.assign(variant=k))
    R = pd.concat(res, ignore_index=True)
    R.to_csv(os.path.join(HERE, f"stage{stage}_found.csv"), index=False)
    if allT:
        pd.concat(allT, ignore_index=True).to_parquet(os.path.join(HERE, f"stage{stage}_trades.parquet"))
    print("weights:", pd.Series(srcs).value_counts().to_dict())
    arena.report(R)
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]))
