"""exits_fade grid, FOUND split only: the three fade entries (fixed) x exit ladders, priced by arena.run_day (the
harness's own P&L code). One pass over the sessions; pricing memoised per (day, strike, side) so many ladders cost
one load. Writes grid_<split>.parquet (every trade, tagged with stream and variant)."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena
from xf import streams, opt_at, tp_of, sl_of, em15, NO

_orig = arena._price; _MEMO = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig(D, K, side, mode)
    return _MEMO[k]


arena._price = _price


def C(**kw):
    return lambda c, i, s, z, dt: dict(kw)


def RT(r, **kw):            # target = a retrace of r x the stretch (forward points), as a premium fraction
    def f(c, i, s, z, dt):
        o = opt_at(c["D"], i, s, kw.get("dt", dt))
        return dict(kw, tp=tp_of(o, r * z)) if o and z > 0 else dict(kw)
    return f


def RS(r, **kw):            # stop = an adverse forward move of r x the stretch
    def f(c, i, s, z, dt):
        o = opt_at(c["D"], i, s, kw.get("dt", dt))
        return dict(kw, sl=sl_of(o, r * z)) if o and z > 0 else dict(kw)
    return f


def RTR(r, **kw):           # forward trail = r x the stretch
    return lambda c, i, s, z, dt: dict(kw, trail=max(5.0, r * z)) if z > 0 else dict(kw)


def VT(k, **kw):            # forward trail = k x the 15-minute one-sigma move
    return lambda c, i, s, z, dt: dict(kw, trail=max(5.0, k * em15(c["D"], i)))


NV = {"base": C()}
for h in (600, 900, 1200, 1800, 2700):
    NV[f"h{h}"] = C(hold=h)
for tp in (0.10, 0.15, 0.20, 0.30, 0.45):
    NV[f"tp{int(tp*100)}"] = C(tp=tp)
for sl in (0.10, 0.20, 0.25, 0.35):
    NV[f"sl{int(sl*100)}"] = C(sl=sl)
for tr in (15.0, 25.0, 60.0):
    NV[f"tr{int(tr)}"] = C(trail=tr)
NV["trNO"] = C(trail=NO)
NV["flpex"] = C(floor="pex"); NV["flnone"] = C(floor=None); NV["ptr"] = C(ptrail=True)
NV["st300"] = C(stall=(300, 0.05, 0.05)); NV["st600"] = C(stall=(600, 0.05, 0.05))
NV["st900"] = C(stall=(900, 0.08, 0.04)); NV["st1200"] = C(stall=(1200, 0.10, 0.06))
NV["dt65"] = C(dt=0.65)
for tp in (0.10, 0.15, 0.20, 0.30):
    for h in (900, 1800, 2700):
        NV[f"tp{int(tp*100)}_h{h}"] = C(tp=tp, hold=h)
NV["mr15"] = C(tp=0.15, sl=0.15, trail=NO, floor="ramp", hold=1200)
NV["mr20"] = C(tp=0.20, sl=0.20, trail=NO, floor=None, hold=1800)
NV["mr30"] = C(tp=0.30, sl=0.25, trail=NO, floor=None, hold=2700)
NV["pex_tp30"] = C(floor="pex", tp=0.30)
for r in (0.25, 0.40, 0.60):
    NV[f"rt{int(r*100)}"] = RT(r)
NV["rt40_h1800"] = RT(0.40, hold=1800)
NV["rs50"] = RS(0.50)
NV["rtr50"] = RTR(0.50)
NV["vt10"] = VT(1.0); NV["vt15"] = VT(1.5)

EV = {"base": C()}
for h in (300, 600, 1800):
    EV[f"h{h}"] = C(hold=h)
for tp in (0.20, 0.40):
    EV[f"tp{int(tp*100)}"] = C(tp=tp)
EV["sl10"] = C(sl=0.10); EV["sl25"] = C(sl=0.25)
EV["tr15"] = C(trail=15.0); EV["tr40"] = C(trail=40.0)
EV["flramp"] = C(floor="ramp"); EV["flnone"] = C(floor=None); EV["noptr"] = C(ptrail=False)
EV["st300"] = C(stall=(300, 0.05, 0.05)); EV["dt52"] = C(dt=0.52)
EV["norm"] = C(sl=0.15, trail=40.0, hold=5400, floor="ramp", ptrail=False, dt=0.52)
EV["rt40"] = RT(0.40)


def main(split="found", limit=None):
    t0 = time.time(); out = []
    days = arena.sessions(split)[:limit] if limit else arena.sessions(split)
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        _MEMO.clear()
        D = c["D"]
        V = EV if typ == "expiry" else NV
        dt = (arena.EXP if typ == "expiry" else arena.NORM)["dt"]
        for sn, sig in streams(D).items():
            for vn, f in V.items():
                s2 = [(i, side, tag, f(c, i, side, z, dt)) for (i, side, tag, z) in sig]
                for t in arena.run_day(c, s2):
                    t["stream"] = sn; t["var"] = vn; out.append(t)
        if n % 10 == 0:
            print(n, d, typ, round(time.time() - t0, 1), len(out), flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(os.path.join(HERE, f"grid_{split}.parquet"))
    print("done", round(time.time() - t0, 1), len(T))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found", int(sys.argv[2]) if len(sys.argv) > 2 else None)
