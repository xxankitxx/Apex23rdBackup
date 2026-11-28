"""extra skeptic checks on gen_fade3_tp20.py: (a) side flip (same seconds, opposite side, same exits);
(b) local null: each taken trade's entry jittered uniformly +-15 min (same side, tag window clipped), exact count per
session by re-drawing (3 seeds). One context load per session; writes only into this folder."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena
arena._minute_feats = lambda day: None
_PC = {}; _orig = arena._price
def _price(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig(D, K, side, mode)
    return _PC[k]
arena._price = _price
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\exits_fade\gen_fade3_tp20.py")
SEEDS = [3, 5, 8]; J = 900
OUT = {"flip": [], **{f"loc_{s}": [] for s in SEEDS}}
FIT = []
T0 = time.time()
WIN = lambda tag, t1: {"orb": (959, 8939), "f20": (1259, t1), "f60": (3659, t1)}[tag]
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _PC.clear(); D = ctx["D"]
        sig = gen(ctx) or []
        base = arena.run_day(ctx, sig)
        fl = arena.run_day(ctx, [(s[0], "PE" if s[1] == "CE" else "CE") + tuple(s[2:]) for s in sig])
        for t in fl: t["split"] = sp
        OUT["flip"] += fl
        k = len(base); t1 = (arena.EXP if D["dte0"] else arena.NORM)["t1"]
        ex = {(s[0] + 1, s[1]): s[3] for s in sig}
        for seed in SEEDS:
            if not k: continue
            rng = np.random.default_rng([seed, int(d.replace("-", "")), 9])
            best = None
            for att in range(300):
                cand = []
                for t in base:
                    lo, hi = WIN(t["tag"], t1); c0 = t["i_in"] - 1
                    r = int(np.clip(c0 + rng.integers(-J, J + 1), lo, hi))
                    cand.append((r, t["side"], t["tag"], dict(ex[(t["i_in"], t["side"])])))
                tr = arena.run_day(ctx, cand)
                if best is None or abs(len(tr) - k) < abs(len(best) - k): best = tr
                if len(tr) == k: break
            FIT.append(dict(day=d, seed=seed, k=k, got=len(best), tries=att + 1))
            for x in best: x["split"] = sp
            OUT[f"loc_{seed}"] += best
for k_, v in OUT.items():
    pd.DataFrame(v).to_parquet(os.path.join(HERE, f"tp20b_T_{k_}.parquet"))
pd.DataFrame(FIT).to_csv(os.path.join(HERE, "tp20b_fit.csv"), index=False)
print(f"DONE {time.time() - T0:.0f}s")
