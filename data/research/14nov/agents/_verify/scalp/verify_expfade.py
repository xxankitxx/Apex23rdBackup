"""independent skeptic check of scalp finalist 3 (expiry exhaustion bounce). Read-only on shared files; writes only
into this folder. Steps: (2) arena.evaluate reproduction, (3) 30 s / 120 s delay, (4) random null x5 seeds with the
same trades per day and side mix, (5) concentration of day_sum in the 5 best trades."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena

OUT = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\scalp\gen_scalp_expfade.py"
SEEDS = [11, 23, 37, 41, 59]
t00 = time.time()

# ---- step 2: the harness's own evaluate, all three splits, both day types ----
R = arena.evaluate(GEN, name="expfade", save=os.path.join(OUT, "T_eval.parquet"))
R.to_csv(os.path.join(OUT, "eval.csv"), index=False)
arena.report(R)
print("eval done", round(time.time() - t00), "s", flush=True)

gen = arena.load_gen(GEN)
import importlib.util
spec = importlib.util.spec_from_file_location("g_expfade_x", GEN); gm = importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
EXIT = dict(gm.EXIT)
T0, T1 = max(300, arena.EXP["t0"]), arena.EXP["t1"]

rows = {k: [] for k in ["base", "lag30", "lag120"] + [f"null{s}" for s in SEEDS]}
nsig = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if not arena.is_expiry(d) or not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        nsig.append((d, sp, len(sig)))
        tb = arena.run_day(ctx, sig)
        for t in tb:
            t["split"] = sp
        rows["base"] += tb
        for lag in (30, 120):
            sl = [(i + lag, s, tg, ex) for (i, s, tg, ex) in sig]
            tl = arena.run_day(ctx, sl)
            for t in tl:
                t["split"] = sp
            rows[f"lag{lag}"] += tl
        n = len(tb)
        if n == 0:
            continue
        nce = sum(1 for t in tb if t["side"] == "CE"); npe = n - nce
        for s in SEEDS:
            rng = np.random.default_rng(s * 100003 + int(d.replace("-", "")))
            M = 10 * n + 20
            ii = np.sort(rng.integers(T0, T1 + 1, M))
            sides = rng.choice(["CE", "PE"], size=M, p=[nce / n, npe / n])
            cand = [(int(i), str(sd), "rnd", EXIT) for i, sd in zip(ii, sides)]
            tk = arena.run_day(ctx, cand)
            ce = [t for t in tk if t["side"] == "CE"]; pe = [t for t in tk if t["side"] == "PE"]
            pick = []
            if nce:
                pick += [ce[k] for k in rng.choice(len(ce), size=min(nce, len(ce)), replace=False)] if ce else []
            if npe:
                pick += [pe[k] for k in rng.choice(len(pe), size=min(npe, len(pe)), replace=False)] if pe else []
            for t in pick:
                t["split"] = sp
            rows[f"null{s}"] += pick
        print(d, sp, "sig", len(sig), "taken", n, "ce", nce, round(time.time() - t00), "s", flush=True)

TT = {k: pd.DataFrame(v) for k, v in rows.items()}
for k, v in TT.items():
    v.to_parquet(os.path.join(OUT, f"T_{k}.parquet"))
pd.DataFrame(nsig, columns=["day", "split", "signals"]).to_csv(os.path.join(OUT, "signals_per_day.csv"), index=False)


def days_of(sp):
    return [d for d in arena.sessions(sp) if d in arena.lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


S = {}
for k, v in TT.items():
    for sp in ("found", "judged", "window"):
        S[(k, sp)] = arena.stats(v[v.split == sp] if len(v) else v, days_of(sp))
tab = pd.DataFrame([dict(variant=k, split=sp, **st) for (k, sp), st in S.items()])
tab.to_csv(os.path.join(OUT, "variants.csv"), index=False)
with pd.option_context("display.width", 260, "display.max_columns", 30):
    print(tab.to_string(index=False))

# null summary
ns = {}
for sp in ("found", "judged", "window"):
    pt = [S[(f"null{s}", sp)].get("per_trade", np.nan) for s in SEEDS]
    ds = [S[(f"null{s}", sp)].get("day_sum", np.nan) for s in SEEDS]
    ns[sp] = dict(per_trade_mean=float(np.mean(pt)), per_trade_sd=float(np.std(pt, ddof=1)), day_sum_mean=float(np.mean(ds)),
                  day_sum_sd=float(np.std(ds, ddof=1)), per_trade=pt, day_sum=ds)

# concentration: share of found+judged day_sum from the 5 best trades
B = TT["base"]; FJ = B[B.split.isin(["found", "judged"])]
dfj = days_of("found") + days_of("judged")
all_ds = arena.stats(FJ, dfj)["day_sum"]
top = FJ.ret.nlargest(5).index
wo_ds = arena.stats(FJ.drop(index=top), dfj)["day_sum"]
conc = dict(day_sum_all=all_ds, day_sum_without_top5=wo_ds, share_pct=round(100 * (all_ds - wo_ds) / all_ds, 1) if all_ds else None,
            top5_rets=[round(float(x), 2) for x in FJ.ret.nlargest(5)], sum_ret=float(FJ.ret.sum()), top5_sum_ret=float(FJ.ret.nlargest(5).sum()),
            hold_median=float(B.hold_s.median()), why=B.why.value_counts().to_dict(), minute_min=int(B.minute.min()), minute_max=int(B.minute.max()))
json.dump(dict(null=ns, conc=conc, variants={f"{k}|{sp}": st for (k, sp), st in S.items()}), open(os.path.join(OUT, "verdict_numbers.json"), "w"), indent=1, default=float)
print(json.dumps(dict(null=ns, conc=conc), indent=1, default=float))
print("all done", round(time.time() - t00), "s")
