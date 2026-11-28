"""skeptic re-check of failed_brk/gen_fb_or15slow.py (expiry days only).
Part A: arena.evaluate on found / judged / window (expiry day type, pooled with the champion), as the claim.
Part B: one pass per expiry session: base, 30 / 120 s delay, random-entry nulls (5 seeds) through arena.run_day;
        stats through arena.stats (the function arena.evaluate uses).
Nulls (every base trade replaced by one random-second trade, run alone through run_day, so counts match):
  act   random second in the idea's possible active hours [1320, EXP t1]; the trade's own side kept
  near  random second within +-1800 s of the idea's own signal second (keeps its time-of-day); side kept
  side  random second in [1320, EXP t1]; side drawn with the idea's overall CE share
Writes only into this folder. The generator never reads ctx["M"], so _minute_feats is stubbed (no shared files built)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

arena._minute_feats = lambda day: None

_PC = {}
_orig_price = arena._price


def _price(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


GEN = r"D:\ApexOptions\data\research\14nov\agents\failed_brk\gen_fb_or15slow.py"
SEEDS = [11, 23, 37, 41, 53]
LAGS = (30, 120)
SPL = ("found", "judged", "window")
LO = 900 + 420                      # OR closes at 900 s, the failure comes >= 420 s after the break
HI = arena.EXP["t1"]


def exp_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def part_a(log):
    t0 = time.time()
    R = arena.evaluate(GEN, name="fb_or15slow", splits=SPL, day_types=("expiry",), pooled=True,
                       save=os.path.join(HERE, "A_trades.parquet"))
    R.to_csv(os.path.join(HERE, "A_evaluate.csv"), index=False)
    print(f"PART A done {time.time() - t0:.0f}s", file=log, flush=True)
    arena.report(R)
    return R


def part_b(log, pce):
    arena._price = _price
    gen = arena.load_gen(GEN)
    keys = ["base"] + [f"lag{l}" for l in LAGS] + [f"null_{m}_{s}" for m in ("act", "near", "side") for s in SEEDS]
    out = {k: [] for k in keys}
    t0 = time.time()
    for sp in SPL:
        for d in exp_days(sp):
            ctx = arena.context(d)
            if ctx is None:
                continue
            _PC.clear()
            sig = gen(ctx) or []
            base = arena.run_day(ctx, sig)
            for t in base:
                t["split"] = sp
            out["base"] += base
            for l in LAGS:
                tl = arena.run_day(ctx, [(s[0] + l,) + tuple(s[1:]) for s in sig])
                for t in tl:
                    t["split"] = sp
                out[f"lag{l}"] += tl
            for mode in ("act", "near", "side"):
                for seed in SEEDS:
                    rng = np.random.default_rng([seed, int(d.replace("-", "")), {"act": 1, "near": 2, "side": 3}[mode]])
                    for t in base:
                        si = t["i_in"] - 1
                        if mode == "near":
                            r = int(rng.integers(max(arena.EXP["t0"], si - 1800), min(HI, si + 1800) + 1))
                        else:
                            r = int(rng.integers(LO, HI + 1))
                        side = t["side"] if mode != "side" else ("CE" if rng.random() < pce else "PE")
                        tr = arena.run_day(ctx, [(r, side, "null")])
                        for x in tr:
                            x["split"] = sp; x["seed"] = seed
                        out[f"null_{mode}_{seed}"] += tr
            print(f"{sp} {d} sig={len(sig)} base={len(base)} {time.time() - t0:.0f}s", file=log, flush=True)
    for k, v in out.items():
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"T_{k}.parquet"))
    print(f"PART B done {time.time() - t0:.0f}s", file=log, flush=True)


if __name__ == "__main__":
    log = open(os.path.join(HERE, "verify.log"), "a", encoding="utf-8")
    which = sys.argv[1] if len(sys.argv) > 1 else "ab"
    if "a" in which:
        part_a(log)
    if "b" in which:
        # the idea's CE share, from its own claimed found + judged trades (side mix only)
        T = pd.concat([pd.read_parquet(rf"D:\ApexOptions\data\research\14nov\agents\failed_brk\trades_fb_or15slow_{s}.parquet") for s in ("found", "judged")])
        part_b(log, float((T.side == "CE").mean()))
