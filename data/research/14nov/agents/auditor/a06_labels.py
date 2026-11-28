"""auditor a06: the outcome of buying a CE and a PE at EVERY minute's decision second (60 m + 59, m = 5..344), priced
exactly as the arena prices (arena.run_day, default ladder for the day type), on every found / judged / window
session. Gives (1) the null distribution of random strategies at any trade rate (the bar a real idea must clear,
before and after multiple testing), (2) the cost of a trade by time of day and sessions to expiry, (3) a REAL-IV label
table for round 2 (the y_ labels in hist_wx/feat are MODEL-priced). Writes labels_realiv.parquet."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena
import a02_audit            # noqa: F401  (installs the per-day real-IV memo on arena.realiv_series)

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = []; t0 = time.time()
    days = [(sp, d) for sp in ("found", "judged", "window") for d in arena.sessions(sp)]
    for n, (sp, d) in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        t1 = (arena.EXP if typ == "expiry" else arena.NORM)["t1"]
        for m in range(5, 345):
            i = 60 * m + 59
            if i > t1:
                break
            for side in ("CE", "PE"):
                t = arena.run_day(ctx, [(i, side, "lab")])
                if t:
                    t = t[0]
                    out.append((sp, d, typ, int(ctx["D"]["dte"]), m, side, t["ret"], t["i_out"], t["why"], t["price"], t["K"], t["peak"]))
        if n % 25 == 0:
            print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s", flush=True)
    L = pd.DataFrame(out, columns=["split", "day", "typ", "dte", "minute", "side", "ret", "i_out", "why", "price", "K", "peak"])
    L.to_parquet(os.path.join(HERE, "labels_realiv.parquet"))
    print("done", len(L), time.time() - t0)


if __name__ == "__main__":
    main()
