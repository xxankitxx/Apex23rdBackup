"""exits_fade grid 2 (FOUND only): the reversion ladder that grid 1 pointed to (no forward trail, no profit floor, a fixed
premium target, a wider stop, a clock), mapped as a surface tp x sl x hold so a plateau can be told from a spike; the
pure-clock 'reversion curve' (no exits but the clock); and on expiry days the clock x ladder for the fades."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import grid as G                      # memoised pricing, ladder builders
from grid import C, RT, arena, streams
from xf import NO

NV = {}
for tp in (0.15, 0.20, 0.30, 0.40, None):
    for sl in (0.15, 0.25, 0.35):
        for h in (1200, 1800, 2700, 3600):
            NV[f"m_tp{int(tp*100) if tp else 0}_sl{int(sl*100)}_h{h}"] = C(tp=tp, sl=sl, hold=h, trail=NO, floor=None)
for h in (600, 1200, 1800, 2700, 3600, 5400):
    NV[f"clock{h}"] = C(sl=0.99, trail=NO, floor=None, hold=h)
ctr = dict(tp=0.30, sl=0.25, hold=2700, trail=NO, floor=None)
NV["c_ramp"] = C(**dict(ctr, floor="ramp")); NV["c_pex"] = C(**dict(ctr, floor="pex"))
NV["c_tr60"] = C(**dict(ctr, trail=60.0)); NV["c_tr90"] = C(**dict(ctr, trail=90.0)); NV["c_dt65"] = C(**dict(ctr, dt=0.65))
NV["c_rt30"] = RT(0.30, **{k: v for k, v in ctr.items() if k != "tp"}); NV["c_rt50"] = RT(0.50, **{k: v for k, v in ctr.items() if k != "tp"})

EV = {}
for h in (600, 900, 1200, 1800, 2700, 3600):
    EV[f"e_base_h{h}"] = C(hold=h)
    EV[f"e_flnone_h{h}"] = C(hold=h, floor=None)
    EV[f"e_sl25_h{h}"] = C(hold=h, sl=0.25)
    EV[f"e_mr_h{h}"] = C(hold=h, tp=0.30, sl=0.25, trail=NO, floor=None, ptrail=False)
for h in (900, 1800, 3600):
    EV[f"clock{h}"] = C(sl=0.99, trail=NO, floor=None, ptrail=False, hold=h)


def main(split="found"):
    t0 = time.time(); out = []
    for n, d in enumerate(arena.sessions(split)):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        G._MEMO.clear()
        D = c["D"]
        V = EV if typ == "expiry" else NV
        dt = (arena.EXP if typ == "expiry" else arena.NORM)["dt"]
        for sn, sig in streams(D).items():
            for vn, f in V.items():
                s2 = [(i, side, tag, f(c, i, side, z, dt)) for (i, side, tag, z) in sig]
                for t in arena.run_day(c, s2):
                    t["stream"] = sn; t["var"] = vn; out.append(t)
        if n % 20 == 0:
            print(n, d, typ, round(time.time() - t0, 1), len(out), flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(os.path.join(HERE, f"grid2_{split}.parquet"))
    print("done", round(time.time() - t0, 1), len(T))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
