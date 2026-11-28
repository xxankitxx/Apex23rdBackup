"""extra skeptic checks for squeeze/gen_xfade.py (one process, single-threaded, read-only on shared files):
  A. per-split concentration: each split's day_sum without its own 5 best trades.
  B. causal-IV pricing: arena.realiv_series interpolates each minute's real IV through that minute, so a second inside
     minute m is priced partly with minute m's close (known only at 60m+59). Here the IV curve is shifted 60 s later
     (every IV value used is already known), applied in this process only; base + 3 uniform-null seeds, normal days."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
EXITS = {"sl": 0.10, "trail": 25.0, "hold": 1200}
SEEDS = [11, 23, 37]
N = arena.N
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


def norm_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


# ── A. per-split concentration (from the evaluate run) ───────────────────────────────────────────────────────────────
E = pd.read_parquet(os.path.join(HERE, "sq_eval_trades.parquet"))
concA = {}
for sp in ("found", "judged", "window"):
    days = norm_days(sp)
    T = E[(E.split == sp) & E.day.isin(days)]
    full = arena.stats(T, days)["day_sum"]
    for k in (3, 5, 10):
        concA[f"{sp}_wo_top{k}"] = arena.stats(T.drop(T.nlargest(k, "ret").index), days)["day_sum"]
    concA[f"{sp}_full"] = full
    concA[f"{sp}_simple_sum"] = round(float(T.ret.sum()), 1)
log("CONC_SPLIT", json.dumps(concA))


# ── B. causal-IV pricing ─────────────────────────────────────────────────────────────────────────────────────────────
def realiv_causal(D, K, side):
    wx = arena._wx(D["day"])
    if wx is None:
        return None
    from s44_wxfeat import minute_grid
    key = f"opt:{int(K)}:{'call' if side == 'CE' else 'put'}"
    if key not in set(wx.what.unique()):
        return None
    c = minute_grid(wx, key)
    if not np.isfinite(c).any():
        return None
    fw = FL._ffill0(D["fwd"])
    call = side == "CE"
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    with np.errstate(all="ignore"):
        ivm = FL.iv_of(fw[ends], float(K), D["T"][ends], c, call)
    ivm = pd.Series(ivm).ffill().bfill().to_numpy()
    if not np.isfinite(ivm).any():
        return None
    iv = np.interp(np.arange(N), ends + 60, ivm)          # the value reached at ends[k]+60 is ivm[k], known at ends[k]
    with np.errstate(all="ignore"):
        return FL.b76(fw, float(K), D["T"], np.maximum(iv, 0.01), call)


arena.realiv_series = realiv_causal
gen = arena.load_gen(GEN)


def null_day(ctx, n, nce, draw, rng):
    if n == 0:
        return []
    npe = n - nce
    best = []
    for att in range(60):
        m = 3 * n + 6 + (att // 10) * 2 * n
        sec = np.sort(draw(m))
        kce = int(round(m * nce / n)); kce = min(max(kce, nce + (1 if nce else 0)), m - (npe + (1 if npe else 0)) if npe else m)
        sides = np.array(["CE"] * kce + ["PE"] * (m - kce)); rng.shuffle(sides)
        T = arena.run_day(ctx, [(int(s), str(sd), "null", dict(EXITS)) for s, sd in zip(sec, sides)])
        ce = [t for t in T if t["side"] == "CE"]; pe = [t for t in T if t["side"] == "PE"]
        if len(ce) >= nce and len(pe) >= npe:
            return [ce[k] for k in rng.choice(len(ce), nce, replace=False)] + [pe[k] for k in rng.choice(len(pe), npe, replace=False)]
        if len(T) > len(best):
            best = T
    return best[:n]


OUT = {}
for si, sp in enumerate(("found", "judged", "window")):
    days = norm_days(sp)
    Ei = E[(E.split == sp) & E.day.isin(days)]
    sig_s = (Ei.i_in - 1).to_numpy(); lo, hi = int(sig_s.min()), int(sig_s.max())
    acc = {"base_causal": [], "d30_causal": [], **{f"null{s}_causal": [] for s in SEEDS}}
    rngs = {s: np.random.default_rng([s, si, 99]) for s in SEEDS}
    for d in days:
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        b = arena.run_day(ctx, sig, mode="realiv")
        acc["base_causal"] += b
        acc["d30_causal"] += arena.run_day(ctx, [(int(s[0]) + 30,) + tuple(s[1:]) for s in sig], mode="realiv")
        if sp != "window":
            n = len(b); nce = sum(1 for t in b if t["side"] == "CE")
            for s in SEEDS:
                r = rngs[s]
                acc[f"null{s}_causal"] += [dict(t) for t in null_day(ctx, n, nce, lambda m, r=r: r.integers(lo, hi + 1, size=m), r)]
    res = {}
    for k, L in acc.items():
        if k.startswith("null") and sp == "window":
            continue
        st = arena.stats(pd.DataFrame(L) if L else None, days)
        res[k] = {x: st[x] for x in ("trades", "per_day", "winners", "per_trade", "day_sum", "t") if x in st}
    OUT[sp] = res
    log(sp, json.dumps(res))
json.dump(dict(conc_split=concA, causal=OUT), open(os.path.join(HERE, "sq_verify2.json"), "w"), indent=1, default=str)
log("done")
