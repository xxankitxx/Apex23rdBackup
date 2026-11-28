"""leakcheck: does a generator read the future? (auditor, 14 Nov)

The arena hands every generator the WHOLE day (ctx["D"] arrays, ctx["X"], all of ctx["M"]); "rows <= i only" is on
the honour system. This tool tests it: for a few sessions and cut seconds, it scrambles everything after the cut
(the per-second forward and its EMA, X rebuilt from the scrambled forward, every M row whose decision second is after
the cut) and re-runs the generator. Every signal at or before the cut must come out identical (second, side, and the
exits dict). A signal that changes or vanishes read the future.

    py -3.13 leakcheck.py path\\to\\gen.py [day ...]
"""
import os, sys, copy
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

DAYS = ["2026-06-10", "2026-08-25", "2026-09-15"]
CUTS = (75 * 60 + 59, 160 * 60 + 59, 260 * 60 + 59)


def scrambled(ctx, cut, seed=11):
    rng = np.random.default_rng(seed)
    D = FL.Day(dict(ctx["D"]))
    f = D["fwd"].copy()
    n = len(f) - cut - 1
    f[cut + 1:] = f[cut + 1:] + np.cumsum(rng.normal(0, 4, n)) + rng.choice([-250, 250])
    D["fwd"] = f; D["fs"] = FL.ema(f, 5.0)
    M = ctx["M"]
    if M is not None:
        M = M.copy()
        late = M["i"].to_numpy() > cut
        for c in M.columns:
            if c in ("day", "minute", "i") or M[c].dtype == object:
                continue
            v = M[c].to_numpy(float).copy()
            v[late] = v[late] * rng.uniform(-2, 3, late.sum()) + rng.normal(0, 10, late.sum())
            M[c] = v
    return dict(ctx, D=D, X=lab1s.feats_full(D), M=M)


def _norm(s):
    ex = s[3] if len(s) > 3 else None
    return (int(s[0]), s[1], repr(sorted(ex.items())) if isinstance(ex, dict) else repr(ex))


def check(gen, days=DAYS, cuts=CUTS):
    g = arena.load_gen(gen) if isinstance(gen, str) else gen
    bad = []; n_sig = 0
    for d in days:
        ctx = arena.context(d)
        if ctx is None:
            continue
        base = [_norm(s) for s in (g(ctx) or [])]
        for cut in cuts:
            want = sorted(s for s in base if s[0] <= cut)
            got = sorted(_norm(s) for s in (g(scrambled(ctx, cut)) or []) if s[0] <= cut)
            n_sig += len(want)
            if want != got:
                bad.append(dict(day=d, cut=FL.hm(cut), only_full=sorted(set(want) - set(got))[:5], only_scrambled=sorted(set(got) - set(want))[:5]))
    return dict(signals_checked=n_sig, leaks=bad)


if __name__ == "__main__":
    r = check(sys.argv[1], sys.argv[2:] or DAYS)
    print(f"{os.path.basename(sys.argv[1])}: {r['signals_checked']} signals at or before the cuts checked; "
          f"{'NO LEAK FOUND' if not r['leaks'] else str(len(r['leaks'])) + ' cut(s) where signals changed'}")
    for b in r["leaks"]:
        print("  ", b)
