"""pass 1 (FOUND sessions only): the timing / side feature table at every minute's decision second, and the
champion's taken entry seconds with BOTH sides' single-trade results (arena.run_day, harness pricing)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, tvs_feat
champ = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")

split = sys.argv[1] if len(sys.argv) > 1 else "found"
assert split == "found"
out, ch = [], []
t0 = time.time()
days = arena.sessions(split)
for n, d in enumerate(days):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if typ == "expiry" and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    rows = np.arange(5, 345) * 60 + 59
    Ft = tvs_feat.table(ctx, rows)
    Ft["day"] = d; Ft["typ"] = typ
    out.append(Ft)
    T = arena.run_day(ctx, champ(ctx))
    for t in T:
        s = t["i_in"] - 1
        r = tvs_feat.feats(ctx, s)
        r.update(day=d, typ=typ, champ_side=t["side"], champ_ret=t["ret"], tag=t["tag"])
        for side in ("CE", "PE"):
            u = arena.run_day(ctx, [(s, side, "x")])
            r["ret_" + side] = u[0]["ret"] if u else np.nan
        ch.append(r)
    if n % 10 == 0:
        print(n, len(days), d, round(time.time() - t0), flush=True)
pd.concat(out, ignore_index=True).to_parquet(os.path.join(HERE, f"feat_{split}.parquet"))
pd.DataFrame(ch).to_parquet(os.path.join(HERE, f"champ_{split}.parquet"))
print("done", round(time.time() - t0))
