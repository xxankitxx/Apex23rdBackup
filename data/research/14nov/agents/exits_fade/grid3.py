"""exits_fade grid 3 (FOUND, normal days only): is the stretch-scaled target (a retrace of r x the stretch) a plateau
or a spike; the edge of the fixed-target grid (tp 0.10); a stall exit inside the reversion ladder."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pandas as pd
import grid as G
from grid import C, RT, arena, streams
from xf import NO

core = dict(sl=0.25, trail=NO, floor=None)
NV = {}
for r in (0.40, 0.60, 0.75, 1.00):
    for h in (2700, 3600):
        NV[f"rt{int(r*100)}_sl25_h{h}"] = RT(r, hold=h, **core)
NV["rt50_sl25_h3600"] = RT(0.50, hold=3600, **core)
NV["rt50_sl35_h2700"] = RT(0.50, hold=2700, sl=0.35, trail=NO, floor=None)
for h in (2700, 3600):
    NV[f"m_tp10_sl25_h{h}"] = C(tp=0.10, hold=h, **core)
NV["m_tp20_sl25_h2700_st1200"] = C(tp=0.20, hold=2700, stall=(1200, 0.05, 0.05), **core)
NV["m_tp20_sl25_h2700_st1800"] = C(tp=0.20, hold=2700, stall=(1800, 0.05, 0.05), **core)


def main(split="found"):
    t0 = time.time(); out = []
    for n, d in enumerate(arena.sessions(split)):
        if arena.is_expiry(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        G._MEMO.clear()
        for sn, sig in streams(c["D"]).items():
            for vn, f in NV.items():
                s2 = [(i, side, tag, f(c, i, side, z, arena.NORM["dt"])) for (i, side, tag, z) in sig]
                for t in arena.run_day(c, s2):
                    t["stream"] = sn; t["var"] = vn; out.append(t)
        if n % 20 == 0:
            print(n, d, round(time.time() - t0, 1), len(out), flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(os.path.join(HERE, f"grid3_{split}.parquet"))
    print("done", round(time.time() - t0, 1), len(T))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
