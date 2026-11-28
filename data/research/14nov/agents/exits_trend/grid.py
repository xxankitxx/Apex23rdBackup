"""exits_trend grid on the FOUND split only: trend entries x exit ladders, priced by arena.run_day (the harness's own
P&L code). One pass over the sessions, pricing memoised per (day, strike, side) so many ladders cost one load."""
import sys, os, time, json
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, fam, lab1s
from xlib import rv15, opt_at, sl_of, tp_of

_orig = arena._price; _MEMO = {}
def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig(D, K, side, mode)
    return _MEMO[k]
arena._price = _price

NO = 999.0
def em(c, i): return float(c["X"]["em15"][i])

NV = {   # normal-day ladders: name -> f(ctx, i, side) -> exits overrides (base = fastlab.NORM)
 "base": lambda c, i, s: {},
 "tr25": lambda c, i, s: dict(trail=25.0),
 "tr60": lambda c, i, s: dict(trail=60.0),
 "tr80s25": lambda c, i, s: dict(trail=80.0, sl=0.25),
 "h300": lambda c, i, s: dict(hold=300),
 "h300w": lambda c, i, s: dict(hold=300, sl=0.30, trail=NO, floor=None),
 "h600": lambda c, i, s: dict(hold=600),
 "h1200": lambda c, i, s: dict(hold=1200),
 "h2700": lambda c, i, s: dict(hold=2700),
 "sl10": lambda c, i, s: dict(sl=0.10),
 "sl25": lambda c, i, s: dict(sl=0.25),
 "nofl": lambda c, i, s: dict(floor=None),
 "pexfl": lambda c, i, s: dict(floor="pex"),
 "ptr": lambda c, i, s: dict(ptrail=True),
 "tp20": lambda c, i, s: dict(tp=0.20),
 "tp40": lambda c, i, s: dict(tp=0.40),
 "mr": lambda c, i, s: dict(tp=0.35, sl=0.30, trail=NO, floor=None, hold=2700),
 "vt10": lambda c, i, s: dict(trail=1.0 * rv15(c["D"], i)),
 "vt15": lambda c, i, s: dict(trail=1.5 * rv15(c["D"], i)),
 "vt25s": "vt25s",
 "fl1": "fl1",
 "fl2": "fl2",
 "stall9": lambda c, i, s: dict(stall=(900, 0.08, 0.04)),
 "stall6": lambda c, i, s: dict(stall=(600, 0.05, 0.05)),
 "dt65": lambda c, i, s: dict(dt=0.65),
}
EV = {   # expiry-day ladders (base = fastlab.EXP)
 "base": lambda c, i, s: {},
 "h1800": lambda c, i, s: dict(hold=1800),
 "h3600": lambda c, i, s: dict(hold=3600),
 "h5400": lambda c, i, s: dict(hold=5400),
 "h3600tr40": lambda c, i, s: dict(hold=3600, trail=40.0),
 "h3600tr60s25": lambda c, i, s: dict(hold=3600, trail=60.0, sl=0.25),
 "norm": lambda c, i, s: dict(sl=0.15, trail=40.0, hold=5400, floor="ramp", ptrail=False),
 "tr15": lambda c, i, s: dict(trail=15.0),
 "tr40": lambda c, i, s: dict(trail=40.0),
 "sl10": lambda c, i, s: dict(sl=0.10),
 "sl25": lambda c, i, s: dict(sl=0.25),
 "noptr": lambda c, i, s: dict(ptrail=False),
 "ramp": lambda c, i, s: dict(floor="ramp"),
 "nofl": lambda c, i, s: dict(floor=None),
 "tp30": lambda c, i, s: dict(tp=0.30),
 "tp60": lambda c, i, s: dict(tp=0.60),
 "vt15": lambda c, i, s: dict(trail=1.5 * rv15(c["D"], i)),
 "stall": lambda c, i, s: dict(stall=(300, 0.08, 0.05)),
 "cool300": lambda c, i, s: dict(cool=300),
 "cool900": lambda c, i, s: dict(cool=900),
 "h300w": lambda c, i, s: dict(hold=300, sl=0.30, trail=NO, floor=None),
 "fl1": "fl1",
}


def fwd_ladder(c, i, s, kind, dt):
    o = opt_at(c["D"], i, s, dt)
    e = em(c, i)
    if o is None or not (e == e and e > 0):
        return {}
    if kind == "fl1":
        return dict(sl=sl_of(o, 1.0 * e), trail=1.5 * e)
    if kind == "fl2":
        return dict(sl=sl_of(o, 2.0 * e), trail=2.5 * e, floor=None, hold=2700)
    if kind == "vt25s":
        r = rv15(c["D"], i)
        return dict(trail=2.5 * r, sl=sl_of(o, 2.5 * r)) if r == r else {}
    return {}


def entries(D, X):
    if D["dte0"]:
        return {"exp": lab1s.sig_exp(D, X)}
    return {"pb": fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0),
            "brk": fam.sig_brk(D, X, W=1200, vmin=40.0, gap=900),
            "dayx": fam.sig_dayx(D, X)}


def main(split="found"):
    t0 = time.time(); out = []
    days = arena.sessions(split)
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        _MEMO.clear()
        D, X = c["D"], c["X"]
        V = EV if typ == "expiry" else NV
        base = arena.EXP if typ == "expiry" else arena.NORM
        for en, sig in entries(D, X).items():
            for vn, f in V.items():
                s2 = []
                for (i, side, tag) in sig:
                    ex = fwd_ladder(c, i, side, f, base["dt"]) if isinstance(f, str) else f(c, i, side)
                    ex = {k: v for k, v in ex.items() if v == v} if ex else {}
                    s2.append((i, side, tag, ex))
                for t in arena.run_day(c, s2):
                    t["ent"] = en; t["var"] = vn; out.append(t)
        if n % 10 == 0:
            print(n, d, typ, round(time.time() - t0, 1), len(out), flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(f"grid_{split}.parquet")
    print("done", round(time.time() - t0, 1))


if __name__ == "__main__":
    main(*(sys.argv[1:]))
