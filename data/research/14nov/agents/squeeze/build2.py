"""the FADE side of every brk / ext event: the same events as build.py, priced on the opposite side (buy against the
break), so the squeeze-break fade can be replayed exactly. usage: py -3.13 build2.py found"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import arena
import build as B

def run(split):
    days = arena.sessions(split)
    out = []; t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        ev = [r for r in B.day_events(ctx) if r["kind"] in ("brk", "ext")]
        EX = B.EX_E if typ == "expiry" else B.EX_N
        memo = {}
        for r in ev:
            r["side"] = "PE" if r["side"] == "CE" else "CE"
            r["kind"] = "f" + r["kind"]          # fbrk / fext: fade of the break / of the expansion
            key = (r["i"], r["side"])
            if key not in memo:
                res = {}
                for ek, ex in EX.items():
                    T = arena.run_day(ctx, [(r["i"], r["side"], "t", ex)])
                    if T:
                        t = T[0]; res[ek] = (t["ret"], t["i_out"], t["why"], t["peak"], t["price"])
                memo[key] = res
            for ek in EX:
                if ek in memo[key]:
                    r[f"ret_{ek}"], r[f"out_{ek}"], r[f"why_{ek}"], r[f"pk_{ek}"], r["price"] = memo[key][ek]
            out.append(r)
        B._pc.clear()
        print(" ", n, d, typ, len(ev), len(out), round(time.time() - t0), flush=True)
    E = pd.DataFrame(out)
    E.to_parquet(os.path.join(B.OUT, f"events_fade_{split}.parquet"))
    print("done", len(E), round(time.time() - t0))

if __name__ == "__main__":
    run(sys.argv[1])
