"""Exploration pass 3 (FOUND only): the same fresh session-extreme events as x2, priced as FOLLOW (buy the break's
side) on normal days, and as fade AND follow on expiry days (expiry ladder). arena.run_day, base exits."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import numpy as np, pandas as pd
import arena
import x2_dayx as X2
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
rows = []; t0 = time.time()
days = arena.sessions("found")
for n, d in enumerate(days):
    exp = arena.is_expiry(d)
    if exp and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    for e in X2.events(ctx):
        if e["k"] < 30:
            continue
        for rule in (("fade", "follow") if exp else ("follow",)):
            side = ("PE" if e["dirn"] == 1 else "CE") if rule == "fade" else ("CE" if e["dirn"] == 1 else "PE")
            tr = arena.run_day(ctx, [(e["i"], side, "dx")])
            if tr:
                t = tr[0]
                rows.append(dict(day=d, typ="expiry" if exp else "normal", dte=ctx["D"]["dte"], rule=rule, side=side, ret=t["ret"], why=t["why"], **e))
    if n % 20 == 0:
        print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s rows {len(rows)}", flush=True)
T = pd.DataFrame(rows); T.to_parquet(os.path.join(OUT, "x3_follow.parquet"))
print("done", len(T), f"{time.time() - t0:.0f}s", flush=True)
