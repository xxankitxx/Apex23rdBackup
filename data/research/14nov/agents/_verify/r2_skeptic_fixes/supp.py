"""supplement: (1) 40-seed nulls (U and T) on the judged split for an empirical p-value; (2) the top-5 trades priced
on real IV vs constant model IV, the future's move, and the IV path (a pricing-artifact check)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, zlib, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location("vp", os.path.join(HERE, "verify_pushfade.py"))
t0 = time.time()
LO, HI = 60 * 5 + 59 + 10, 60 * 343 + 59 + 10
base = pd.read_parquet(os.path.join(HERE, "trades_base.parquet"))
pool_sec = (base[base.split.isin(["found", "judged"])].i_in.to_numpy() - 1).astype(int)
_pc = {}; _orig = arena._price
def _pm(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]
arena._price = _pm


def null_day(ctx, sides, rng, how):
    if not sides:
        return []
    def draw(n):
        if how == "U":
            return rng.integers(LO, HI + 1, n)
        return np.clip(rng.choice(pool_sec, n) + rng.integers(-600, 601, n), LO, HI)
    want = {s: sides.count(s) for s in ("CE", "PE")}
    sig = [(int(t), s, "null") for t, s in zip(draw(len(sides)), rng.permutation(sides))]
    tr = arena.run_day(ctx, sig)
    for _ in range(40):
        have = {s: sum(1 for t in tr if t["side"] == s) for s in ("CE", "PE")}
        miss = [s for s in ("CE", "PE") for _k in range(max(0, want[s] - have[s]))]
        if len(tr) >= len(sides) or not miss:
            break
        sig += [(int(t), s, "null") for t, s in zip(draw(len(miss)), miss)]
        tr = arena.run_day(ctx, sig)
    return sorted(tr, key=lambda t: t["i_in"])[:len(sides)]


SEEDS = list(range(101, 141))
days = [d for d in arena.sessions("judged") if d in lab1s.meta() and not arena.is_expiry(d)
        and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
rows = {f"{h}{s}": [] for h in "UT" for s in SEEDS}
for n, d in enumerate(days):
    ctx = arena.context(d)
    _pc.clear()
    sides = list(base[(base.day == d)].sort_values("i_in").side)
    for h in "UT":
        for s in SEEDS:
            rng = np.random.default_rng(s * 1_000_003 + zlib.crc32(d.encode()) + (7 if h == "T" else 0))
            rows[f"{h}{s}"] += null_day(ctx, sides, rng, h)
    if n % 15 == 0:
        print(f"[{time.time() - t0:5.0f}s] judged {n}/{len(days)}", flush=True)
idea = arena.stats(base[base.split == "judged"], days)
out = {}
for h in "UT":
    pt = np.array([arena.stats(pd.DataFrame(rows[f"{h}{s}"]), days)["per_trade"] for s in SEEDS])
    ds = np.array([arena.stats(pd.DataFrame(rows[f"{h}{s}"]), days)["day_sum"] for s in SEEDS])
    out[h] = dict(per_trade_mean=round(pt.mean(), 2), per_trade_sd=round(pt.std(ddof=1), 2), day_sum_mean=round(ds.mean(), 1), day_sum_sd=round(ds.std(ddof=1), 1),
                  p_per_trade=float((pt >= idea["per_trade"]).mean()), p_day_sum=float((ds >= idea["day_sum"]).mean()),
                  seeds_pt_ge=int((pt >= idea["per_trade"]).sum()), seeds_ds_ge=int((ds >= idea["day_sum"]).sum()))
    print(h, out[h], flush=True)
print("idea judged", {k: idea[k] for k in ("trades", "per_trade", "day_sum")})
json.dump(out, open(os.path.join(HERE, "supp_null40_judged.json"), "w"), indent=1)

# (2) top-5 trades: real-IV vs model-IV return, future move, IV path
fj = base[base.split.isin(["found", "judged"])]
top = fj.sort_values("ret", ascending=False).head(5)
for r in top.itertuples():
    ctx = arena.context(r.day); D = ctx["D"]
    fw = FL._ffill0(D["fwd"])
    a, b = int(r.i_in), int(r.i_out)
    pr = arena.realiv_series(D, float(r.K), r.side)
    pm = arena.model_series(D, float(r.K), r.side)
    ends = np.minimum(np.arange(375) * 60 + 59, FL.N - 1)
    wx = arena._wx(r.day)
    from s44_wxfeat import minute_grid
    c = minute_grid(wx, f"opt:{int(r.K)}:{'call' if r.side == 'CE' else 'put'}")
    ivm = FL.iv_of(fw[ends], float(r.K), D["T"][ends], c, r.side == "CE")
    ma, mb = a // 60, b // 60
    print(f"\n{r.day} {r.side} K={r.K} in {a} (minute {a // 60}) out {b} hold {b - a}s ret {r.ret:.1f} why {r.why}")
    print(f"  future {fw[a]:.1f} -> {fw[b]:.1f} ({fw[b] - fw[a]:+.1f} pts)  real-IV px {pr[a]:.2f} -> {pr[b]:.2f} ({100 * (pr[b] / pr[a] - 1):+.1f}%)  model-IV px {pm[a]:.2f} -> {pm[b]:.2f} ({100 * (pm[b] / pm[a] - 1):+.1f}%)")
    print(f"  minute closes at entry/exit minute: {c[ma]:.2f} / {c[mb]:.2f}   IV at entry/exit minute {ivm[ma]:.3f} / {ivm[mb]:.3f}   model iv {D['iv']:.3f}")
    print("  IV path (every 5 min over the hold):", np.round(ivm[ma:mb + 1:5], 3).tolist())
