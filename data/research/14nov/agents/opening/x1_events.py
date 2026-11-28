"""Opening theme, exploration pass (FOUND split only): every opening event of every found session priced through
arena.run_day (the harness's own fills, strike picker, real-IV / model pricing and exit ladder), each event traded as
a single trade in BOTH directions and under three exit ladders, so conditioning can be studied afterwards without
re-pricing. Rows <= i only: every event's decision second i is a minute's last second and reads fs[:i+1] only.

Events
  orb{N}_b1   first minute-end close of the smoothed forward outside the N-minute opening range (N = 5,10,15,30,60)
  orb{N}_b2   the first break of the OTHER side after b1 (the failed-break reversal)
  drv{T}      a fixed decision at minute T (30, 45, 60, 90): the move since the open is a feature
  gap{T}      a fixed decision at minute T (1, 5): the gap is a feature
Outputs: x1_trades.parquet (one row per event x direction x exit), x1_days.parquet (day features)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
_PC = {}
_orig_price = arena._price


def _price_memo(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PC:
        if len(_PC) > 400:
            _PC.clear()
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price_memo

EXITS = {"base": {}, "h40": dict(hold=2400), "tp25": dict(tp=0.25, hold=2700)}
UNTIL = {5: 150, 10: 150, 15: 150, 30: 150, 60: 255}


def first_valid(fs):
    w = np.flatnonzero(np.isfinite(fs))
    return int(w[0]) if len(w) else None


def events(ctx):
    D = ctx["D"]; fs = D["fs"]
    ev = []
    for Nm in (5, 10, 15, 30, 60):
        r = Nm * 60
        seg = fs[:r]; seg = seg[np.isfinite(seg)]
        if len(seg) < r // 2:
            continue
        hi, lo = float(seg.max()), float(seg.min())
        b1 = None
        for i in range(r + 59, UNTIL[Nm] * 60, 60):
            f = fs[i]
            if f != f:
                continue
            if b1 is None:
                if f > hi:
                    b1 = (i, 1); ev.append(dict(ev=f"orb{Nm}_b1", i=i, dirn=1, N=Nm, orw=hi - lo, ext=f - hi))
                elif f < lo:
                    b1 = (i, -1); ev.append(dict(ev=f"orb{Nm}_b1", i=i, dirn=-1, N=Nm, orw=hi - lo, ext=lo - f))
            else:
                if b1[1] == 1 and f < lo:
                    ev.append(dict(ev=f"orb{Nm}_b2", i=i, dirn=-1, N=Nm, orw=hi - lo, ext=lo - f, t_b1=b1[0])); break
                if b1[1] == -1 and f > hi:
                    ev.append(dict(ev=f"orb{Nm}_b2", i=i, dirn=1, N=Nm, orw=hi - lo, ext=f - hi, t_b1=b1[0])); break
    for T in (30, 45, 60, 90):
        ev.append(dict(ev=f"drv{T}", i=T * 60 + 59, dirn=0))
    for T in (1, 5):
        ev.append(dict(ev=f"gap{T}", i=T * 60 + 59, dirn=0))
    return ev


def dayfeat(ctx):
    D = ctx["D"]; fs = D["fs"]; m = lab1s.meta()[ctx["day"]]; mt = ctx["meta"]
    em = mt["em"] or np.nan
    j = first_valid(fs)
    op = float(fs[j]) if j is not None else np.nan
    o_raw = float(m["o"][0]) if m.get("o") is not None else np.nan
    ph, pl, pc = mt["ph"], mt["pl"], mt["pc"]
    f = dict(day=ctx["day"], typ="expiry" if D["dte0"] else "normal", dte=int(D["dte"]), em=em, iv=D["iv"], rv20=mt["rv20"],
             gap=mt["gap"], gz=(mt["gap"] / em) if mt["gap"] is not None else np.nan, prng=m.get("prng"),
             prz=(m.get("prng") / em) if m.get("prng") else np.nan,
             opos=((o_raw - pl) / (ph - pl)) if (ph and pl and ph > pl) else np.nan, open=op, hasM=ctx["M"] is not None,
             wx=arena.has_wx(ctx["day"]))
    for Nm in (5, 10, 15, 30, 60):
        seg = fs[:Nm * 60]; seg = seg[np.isfinite(seg)]
        f[f"or{Nm}"] = (seg.max() - seg.min()) / em if len(seg) else np.nan
        f[f"om{Nm}"] = (seg[-1] - op) / em if len(seg) else np.nan        # move open -> end of the N minutes
    return f


def main():
    days = arena.sessions("found")
    rows, F = [], []
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        fe = dayfeat(ctx); F.append(fe)
        fs = ctx["D"]["fs"]; em = fe["em"]
        for e in events(ctx):
            i = e["i"]
            mv = (fs[i] - fe["open"]) / em if fs[i] == fs[i] else np.nan
            sides = ("CE", "PE")
            for side in sides:
                if e["dirn"] != 0:
                    rule = "follow" if (side == "CE") == (e["dirn"] > 0) else "fade"
                else:
                    rule = side
                for xn, ex in EXITS.items():
                    tr = arena.run_day(ctx, [(i, side, e["ev"], ex)])
                    if not tr:
                        continue
                    t = tr[0]
                    rows.append(dict(day=d, typ=typ, ev=e["ev"], i=i, dirn=e["dirn"], N=e.get("N"), orw=e.get("orw"), ext=e.get("ext"),
                                     t_b1=e.get("t_b1"), mv=mv, side=side, rule=rule, exitv=xn, ret=t["ret"], why=t["why"], peak=t["peak"],
                                     i_in=t["i_in"], i_out=t["i_out"], hold_s=t["hold_s"], price=t["price"]))
        if n % 10 == 0:
            print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s trades {len(rows)}", flush=True)
    T = pd.DataFrame(rows); Fd = pd.DataFrame(F)
    T.to_parquet(os.path.join(OUT, "x1_trades.parquet")); Fd.to_parquet(os.path.join(OUT, "x1_days.parquet"))
    print("done", len(T), len(Fd), f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
