"""skeptic verification of rx20_tr60 (re-entry with trail 60): one process, single-threaded, read-only on shared files.
 1. arena.evaluate on found / judged / window, normal + expiry (the official path, pooled with the champion)
 2. per normal session (the idea returns [] on expiry days): base, delay 30 / 120 s (exits kept), a uniform random-time
    null over the idea's own active seconds (same trades per day, same sides, same exits, 5 seeds), a time-of-day
    matched null (entry seconds drawn from the idea's pooled entry times +-300 s, 5 seeds), and a side flip
 3. concentration of the found + judged day_sum in the 5 best trades."""
import sys, os, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
_orig = arena._minute_feats
arena._minute_feats = lambda day: _orig(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry"
GEN = r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20_tr60.py"
EXITS = dict(trail=60.0)
OPP = {"CE": "PE", "PE": "CE"}
SPL = ("found", "judged", "window")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
t0 = time.time()

# 1. official re-run
R = arena.evaluate(GEN, name="rx20_tr60_verify", splits=SPL, day_types=("normal", "expiry"),
                   save=os.path.join(OUT, "tr60_trades_verify.parquet"))
R.to_csv(os.path.join(OUT, "tr60_repro_rows.csv"), index=False)
arena.report(R)
print("evaluate secs", round(time.time() - t0), flush=True)
V = pd.read_parquet(os.path.join(OUT, "tr60_trades_verify.parquet"))
# compare with the claimant's saved trades
try:
    A = pd.concat([pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\reentry\trades_rx20_tr60_found.parquet").assign(split="found"),
                   pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\reentry\trades_FINAL_rx20_tr60_judged_window.parquet")], ignore_index=True)
    m = A.merge(V, on=["day", "i_in", "side"], how="outer", suffixes=("_c", "_v"), indicator=True)
    print("claimant vs verify trades:", m._merge.value_counts().to_dict())
    dif = m[(m._merge == "both") & ((m.ret_c - m.ret_v).abs() > 0.01)]
    print("same trade, different ret:", len(dif))
    if len(dif):
        print(dif[["day", "i_in", "side", "price_c", "price_v", "ret_c", "ret_v", "why_c", "why_v"]].head(20).to_string())
    oo = m[m._merge != "both"]
    if len(oo):
        print(oo[["day", "i_in", "side", "_merge"]].head(30).to_string())
except Exception as e:
    print("compare failed", e)

POOLT = (V.i_in - 1).to_numpy()
LO, HI = int(POOLT.min()), int(POOLT.max())
print("active seconds", LO, HI, "minutes", LO // 60, HI // 60, flush=True)

# 2. per-session tests
SEEDS = [11, 23, 37, 41, 53]; TSEEDS = [101, 202, 303, 404, 505]; DELAYS = [30, 120]
keys = ["base", "flip"] + [f"d{x}" for x in DELAYS] + [f"null{s}" for s in SEEDS] + [f"tod{s}" for s in TSEEDS]
T = {k: [] for k in keys}
rngs = {s: np.random.default_rng(s) for s in SEEDS + TSEEDS}
short = {s: 0 for s in SEEDS + TSEEDS}


def fill(ctx, n, sides, r, draw, tag):
    best = []
    for _ in range(60):
        ii = np.sort(draw(r, n))
        sd = list(r.permutation(sides))
        tt = arena.run_day(ctx, [(int(i), sd[k], tag, EXITS) for k, i in enumerate(ii)])
        if len(tt) > len(best):
            best = tt
        if len(tt) == n:
            break
    return best


uni = lambda r, n: r.integers(LO, HI + 1, n)
tod = lambda r, n: np.clip(r.choice(POOLT, n) + r.integers(-300, 301, n), 60, 345 * 60)
G = arena.load_gen(GEN)
for sp in SPL:
    for d in arena.sessions(sp):
        if arena.is_expiry(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = G(ctx) or []
        assert all(len(s) == 4 and s[3] == EXITS for s in sig)
        base = arena.run_day(ctx, sig)
        for k, tt in [("base", base), ("flip", arena.run_day(ctx, [(s[0], OPP[s[1]], "flip", s[3]) for s in sig]))] + \
                     [(f"d{x}", arena.run_day(ctx, [(s[0] + x, s[1], s[2], s[3]) for s in sig])) for x in DELAYS]:
            for t in tt: t["split"] = sp
            T[k] += tt
        n = len(base); sides = [t["side"] for t in base]
        if n:
            for s in SEEDS:
                b = fill(ctx, n, sides, rngs[s], uni, "null"); short[s] += n - len(b)
                for t in b: t["split"] = sp
                T[f"null{s}"] += b
            for s in TSEEDS:
                b = fill(ctx, n, sides, rngs[s], tod, "tod"); short[s] += n - len(b)
                for t in b: t["split"] = sp
                T[f"tod{s}"] += b
    print(sp, "done", round(time.time() - t0), flush=True)

DAYS = {}
for sp in SPL:
    DAYS[sp] = [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
rows = []
for k, v in T.items():
    df = pd.DataFrame(v)
    df.to_parquet(os.path.join(OUT, f"tr60_{k}.parquet"))
    for sp in SPL:
        rows.append(dict(variant=k, split=sp, **arena.stats(df[df.split == sp] if len(df) else df, DAYS[sp])))
S = pd.DataFrame(rows)
S.to_csv(os.path.join(OUT, "tr60_tests_rows.csv"), index=False)
print(S.to_string(index=False))
print("null shortfall (trades a null could not place):", short)
for fam_ in ("null", "tod"):
    for sp in ("found", "judged", "window"):
        x = S[S.variant.str.startswith(fam_) & (S.split == sp)]
        print(fam_, sp, "mean per_trade", round(x.per_trade.mean(), 2), "sd", round(x.per_trade.std(), 2),
              "mean day_sum", round(x.day_sum.mean(), 1), "sd", round(x.day_sum.std(), 1), "max day_sum", x.day_sum.max())

# 3. concentration (found + judged, the base pass)
B = pd.DataFrame(T["base"]); FJ = B[B.split.isin(["found", "judged"])].copy()
dsum = lambda X: sum(arena.stats(X[X.split == sp], DAYS[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
tot = dsum(FJ)
top = FJ.nlargest(5, "ret")
rem = dsum(FJ.drop(top.index))
print("found+judged day_sum", round(tot, 1), "top5", top[["split", "day", "i_in", "side", "ret", "why"]].to_dict("records"))
print("share% (sum of top5 rets / total)", round(100 * top.ret.sum() / tot, 1), "| day_sum without top5", round(rem, 1),
      "share% (removal)", round(100 * (tot - rem) / tot, 1))
print("exit reasons base found+judged:", FJ.why.value_counts().to_dict())
print("secs", round(time.time() - t0))
