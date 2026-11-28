"""skeptic look-ahead probe for rx20_tr60: prefix invariance. For a sample of normal sessions and cut seconds c (a
minute's last second), the forward after c is replaced by its mirror image (fwd[c] - (fwd[t] - fwd[c])), fs and X are
rebuilt causally, and the generator is re-run. A causal rule must emit the SAME signals at every second < c.
Pricing is forced to the model option (mode='model') in both runs so the harness's within-minute real-IV interpolation
cannot leak the future into the anchor exits. Read-only on shared files."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lab1s
from apex import fastlab as FL
_orig = arena._minute_feats
arena._minute_feats = lambda day: _orig(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
_rd = arena.run_day
arena.run_day = lambda ctx, sigs, mode=None: _rd(ctx, sigs, "model")          # both runs on the model option
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20_tr60.py")
t0 = time.time()
days = [d for sp in ("found", "judged") for d in arena.sessions(sp) if not arena.is_expiry(d)]
rng = np.random.default_rng(7)
pick = sorted(rng.choice(days, 14, replace=False))
bad = 0; tot = 0; cmp_n = 0
for d in pick:
    ctx = arena.context(d)
    if ctx is None:
        continue
    s0 = g(ctx) or []
    for c in (90 * 60 + 59, 160 * 60 + 59, 250 * 60 + 59):
        D2 = FL.Day(dict(ctx["D"]))
        f = np.array(ctx["D"]["fwd"], float).copy()
        fc = f[c]
        f[c + 1:] = fc - (f[c + 1:] - fc)
        D2["fwd"] = f; D2["fs"] = FL.ema(f, 5.0)
        assert np.allclose(np.nan_to_num(D2["fs"][:c + 1]), np.nan_to_num(ctx["D"]["fs"][:c + 1]))
        ctx2 = dict(ctx, D=D2, X=lab1s.feats_full(D2))
        s1 = g(ctx2) or []
        a = [(s[0], s[1]) for s in s0 if s[0] < c]
        b = [(s[0], s[1]) for s in s1 if s[0] < c]
        tot += 1; cmp_n += len(a)
        if a != b:
            bad += 1
            print("MISMATCH", d, c, "orig", a, "perturbed", b, flush=True)
    print(d, "sigs", [(s[0], s[1]) for s in s0], round(time.time() - t0), flush=True)
print("cuts", tot, "signals compared", cmp_n, "mismatching cuts", bad, "secs", round(time.time() - t0))
