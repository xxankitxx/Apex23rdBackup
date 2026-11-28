"""exit grid for the day-extreme fade events (fbrk / fext with xday) of a split, from the fade table's own rows.
usage: py -3.13 build3.py found"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import arena
import build as B
GN = {"Q": {"sl": 0.10, "trail": 25.0, "hold": 1200}, "Qh6": {"sl": 0.10, "trail": 25.0, "hold": 600},
      "Qh18": {"sl": 0.10, "trail": 25.0, "hold": 1800}, "Qs07": {"sl": 0.07, "trail": 25.0, "hold": 1200},
      "Qs15": {"sl": 0.15, "trail": 25.0, "hold": 1200}, "Qt15": {"sl": 0.10, "trail": 15.0, "hold": 1200},
      "Qt40": {"sl": 0.10, "trail": 40.0, "hold": 1200}, "Qtp": {"sl": 0.10, "trail": 25.0, "hold": 1200, "tp": 0.20},
      "Qnf": {"sl": 0.10, "trail": 25.0, "hold": 1200, "floor": None}, "Qd65": {"sl": 0.10, "trail": 25.0, "hold": 1200, "dt": 0.65}}
GE = {"E": {}, "EQ": {"sl": 0.10, "hold": 600}, "EQ12": {"sl": 0.10, "trail": 25.0, "hold": 1200}, "E52": {"dt": 0.52},
      "Es10": {"sl": 0.10}, "Eh6": {"hold": 600}, "Eh18": {"hold": 1800}, "Et15": {"trail": 15.0}, "Et40": {"trail": 40.0}}

def run(split):
    F = pd.read_parquet(os.path.join(B.OUT, f"events_fade_{split}.parquet"))
    F["xday"] = np.where(F.bside == "CE", F.dayhi, F.daylo)
    F = F[F.xday].drop_duplicates(["day", "i", "side", "kind", "W"]).reset_index(drop=True)
    out = []; t0 = time.time()
    for n, (d, g) in enumerate(F.groupby("day")):
        ctx = arena.context(d)
        EX = GE if arena.is_expiry(d) else GN
        memo = {}
        for r in g.to_dict("records"):
            key = (r["i"], r["side"])
            if key not in memo:
                res = {}
                for ek, ex in EX.items():
                    T = arena.run_day(ctx, [(r["i"], r["side"], "t", ex)])
                    if T:
                        t = T[0]; res[ek] = (t["ret"], t["i_out"], t["why"])
                memo[key] = res
            for ek in EX:
                if ek in memo[key]:
                    r[f"ret_{ek}"], r[f"out_{ek}"], r[f"why_{ek}"] = memo[key][ek]
            out.append(r)
        B._pc.clear()
        if n % 10 == 0:
            print(" ", n, d, len(out), round(time.time() - t0), flush=True)
    E = pd.DataFrame(out)
    E.to_parquet(os.path.join(B.OUT, f"events_xgrid_{split}.parquet"))
    print("done", len(E), round(time.time() - t0))

if __name__ == "__main__":
    run(sys.argv[1])
