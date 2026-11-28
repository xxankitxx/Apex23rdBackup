"""r2_harness_fix h08: what defect (c) does to the one finalist that reads the raw levels (ml_A: 'gap' drives its 10:00-
11:30 block, vs_ph / vs_pl its 11:30-13:30 block). Re-runs ml_A only on the sessions whose raw gap is off by more than
0.1 day-sigma, with ctx['meta'] (pc / ph / pl / gap) and M c_gap in spot coordinates (arena_patch.meta_spot), and
compares signals and trades with the h02 official run. Single process.

    py -3.13 h08_meta_fix.py     -> h08.json
"""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import arena_patch as AP

G = r"D:\ApexOptions\data\research\14nov\agents\ml_linear\gen_A.py"
B = pd.read_csv(os.path.join(HERE, "h04_basis.csv")).set_index("day")
days = [d for d in B.index if abs(B.gap_err_em.get(d, 0) or 0) > 0.1 and not arena.is_expiry(d)]
H = pd.read_parquet(os.path.join(HERE, "h02_trades.parquet"))
H = H[(H.gen == "ml_A") & (H["mode"] == "std")]
g = arena.load_gen(G)
rows = []; new = []; nsig = [0, 0, 0]
for d in days:
    ctx = arena.context(d)
    if ctx is None:
        continue
    s0 = {(int(s[0]), s[1]) for s in g(ctx) or []}
    ms = AP.meta_spot(d)
    M = ctx["M"]
    if M is not None and ms.get("gap") is not None and ms.get("em"):
        M = M.assign(c_gap=ms["gap"] / ms["em"])
    c2 = dict(ctx, meta=dict(ctx["meta"], pc=ms.get("pc"), ph=ms.get("ph"), pl=ms.get("pl"), gap=ms.get("gap")), M=M)
    sig = g(c2) or []
    s1 = {(int(s[0]), s[1]) for s in sig}
    nsig[0] += len(s0); nsig[1] += len(s1); nsig[2] += len(s0 ^ s1)
    tr = arena.run_day(ctx, sig)
    for t in tr:
        t["split"] = next((k for k, (a, b) in arena.SPLITS.items() if a <= d <= b), "none")
    new += tr
N = pd.DataFrame(new)
out = dict(days=len(days), signals_raw=nsig[0], signals_spot=nsig[1], signals_changed=nsig[2])
for sp in ("found", "judged", "window"):
    dd = [d for d in days if arena.SPLITS[sp][0] <= d <= arena.SPLITS[sp][1]]
    a = arena.stats(H[H.day.isin(dd)], dd); b = arena.stats(N[N.day.isin(dd)] if len(N) else N, dd)
    out[sp] = dict(days=len(dd), raw_trades=a.get("trades", 0), raw_day_sum=a.get("day_sum", 0), spot_trades=b.get("trades", 0), spot_day_sum=b.get("day_sum", 0))
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, "h08.json"), "w"), indent=1)
