"""skeptic check of squeeze/gen_xfade.py re-scored on real-IV (one process, single-threaded, read-only on shared files).
1. arena.evaluate on found / judged / window (both day types; the generator trades normal days only), trades saved.
2. one pass per split over normal days: base (must equal evaluate), delay +30 s / +120 s (every signal shifted later),
   flip (same seconds, the other side), random null x 5 seeds (same trades per day and side mix, uniform random
   seconds inside the idea's active hours, the idea's own exit ladder), and a time-of-day matched null x 5 seeds
   (seconds drawn from the idea's own entry-second distribution in that split, +-120 s jitter).
3. concentration: share of found+judged day_sum from the 5 best trades.
4. price source of every trade (realiv / model)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
SEEDS = [11, 23, 37, 51, 73]
DELAYS = (30, 120)
EXITS = {"sl": 0.10, "trail": 25.0, "hold": 1200}
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


gen = arena.load_gen(GEN)

# ── 1. the harness itself ─────────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(gen, name="sq_xfade", splits=("found", "judged", "window"), save=os.path.join(HERE, "sq_eval_trades.parquet"))
R.to_csv(os.path.join(HERE, "sq_eval.csv"), index=False)
arena.report(R)
log("evaluate done")
E = pd.read_parquet(os.path.join(HERE, "sq_eval_trades.parquet"))
log("price sources", E.groupby(["split", "price"]).size().to_dict())


def norm_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def st(T, days):
    return arena.stats(T if (T is not None and len(T)) else None, days)


def null_day(ctx, n, nce, draw, rng):
    """exactly n trades (nce calls) at random seconds from draw(m), the idea's exit ladder."""
    if n == 0:
        return []
    npe = n - nce
    best = []
    for att in range(60):
        m = 3 * n + 6 + (att // 10) * 2 * n
        sec = np.sort(draw(m))
        kce = int(round(m * nce / n)); kce = min(max(kce, nce + (1 if nce else 0)), m - (npe + (1 if npe else 0)) if npe else m)
        sides = np.array(["CE"] * kce + ["PE"] * (m - kce)); rng.shuffle(sides)
        sigs = [(int(s), str(sd), "null", dict(EXITS)) for s, sd in zip(sec, sides)]
        T = arena.run_day(ctx, sigs)
        ce = [t for t in T if t["side"] == "CE"]; pe = [t for t in T if t["side"] == "PE"]
        if len(ce) >= nce and len(pe) >= npe:
            return [ce[k] for k in rng.choice(len(ce), nce, replace=False)] + [pe[k] for k in rng.choice(len(pe), npe, replace=False)]
        if len(T) > len(best):
            best = T
    return best[:n]


OUT = {}
ALLT = {}
for si, sp in enumerate(("found", "judged", "window")):
    days = norm_days(sp)
    Ei = E[(E.split == sp) & E.day.isin(days)]
    sig_s = (Ei.i_in - 1).to_numpy()
    lo, hi = int(sig_s.min()), int(sig_s.max())
    log(sp, "normal days", len(days), "idea trades", len(Ei), "active seconds", lo, hi, f"({lo // 60}-{hi // 60} min)",
        "entry-minute quartiles", np.percentile(sig_s // 60, [10, 25, 50, 75, 90]).tolist())
    keys = ["base", "flip"] + [f"d{d}" for d in DELAYS] + [f"null{s}" for s in SEEDS] + [f"tod{s}" for s in SEEDS]
    acc = {k: [] for k in keys}
    rngs = {s: np.random.default_rng([s, si]) for s in SEEDS}
    rngt = {s: np.random.default_rng([s, si, 7]) for s in SEEDS}
    for k, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        b = arena.run_day(ctx, sig)
        acc["base"] += b
        fl = [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) + tuple(s[3:]) for s in sig]
        acc["flip"] += arena.run_day(ctx, fl)
        for dl in DELAYS:
            acc[f"d{dl}"] += arena.run_day(ctx, [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig])
        if sp != "window":
            n = len(b); nce = sum(1 for t in b if t["side"] == "CE")
            for s in SEEDS:
                r = rngs[s]
                acc[f"null{s}"] += [dict(t) for t in null_day(ctx, n, nce, lambda m, r=r: r.integers(lo, hi + 1, size=m), r)]
                r2 = rngt[s]
                acc[f"tod{s}"] += [dict(t) for t in null_day(
                    ctx, n, nce, lambda m, r2=r2: np.clip(r2.choice(sig_s, m) + r2.integers(-120, 121, size=m), lo, hi), r2)]
        if k % 15 == 0:
            log(sp, k, d, "base so far", len(acc["base"]))
    res = {}
    for key, L in acc.items():
        if (key.startswith("null") or key.startswith("tod")) and sp == "window":
            continue
        T = pd.DataFrame(L)
        if len(T):
            T["split"] = sp; T["run"] = key
            ALLT[(sp, key)] = T
        res[key] = st(T, days)
    B = pd.DataFrame(acc["base"])
    same = len(B) == len(Ei) and np.allclose(B.sort_values(["day", "i_in"]).ret.to_numpy(), Ei.sort_values(["day", "i_in"]).ret.to_numpy())
    res["base_equals_evaluate"] = bool(same)
    OUT[sp] = res
    log(sp, json.dumps({k: (v if isinstance(v, bool) else {x: v[x] for x in ("trades", "per_day", "winners", "per_trade", "day_sum", "t") if x in v})
                        for k, v in res.items()}))

pd.concat(ALLT.values(), ignore_index=True).to_parquet(os.path.join(HERE, "sq_runs_trades.parquet"))

# ── null summaries ───────────────────────────────────────────────────────────────────────────────────────────────────
summ = {}
for sp in ("found", "judged"):
    r = OUT[sp]
    summ[sp] = dict(idea_per_trade=r["base"]["per_trade"], idea_day_sum=r["base"]["day_sum"], idea_trades=r["base"]["trades"])
    for pre in ("null", "tod"):
        pt = [r[f"{pre}{s}"].get("per_trade", np.nan) for s in SEEDS]; ds = [r[f"{pre}{s}"].get("day_sum", 0) for s in SEEDS]
        nt = [r[f"{pre}{s}"].get("trades", 0) for s in SEEDS]
        summ[sp][pre] = dict(per_trade_mean=float(np.mean(pt)), per_trade_sd=float(np.std(pt, ddof=1)), per_trade=pt,
                             day_sum_mean=float(np.mean(ds)), day_sum_sd=float(np.std(ds, ddof=1)), day_sum=ds, trades=nt)

# ── concentration ────────────────────────────────────────────────────────────────────────────────────────────────────
dsum = lambda T, days: st(T, days).get("day_sum", 0.0)
dF, dJ = norm_days("found"), norm_days("judged")
FJn = E[((E.split == "found") & E.day.isin(dF)) | ((E.split == "judged") & E.day.isin(dJ))].copy()
tot = dsum(FJn[FJn.split == "found"], dF) + dsum(FJn[FJn.split == "judged"], dJ)
top = FJn.nlargest(5, "ret")
rest = FJn.drop(top.index)
tot_wo = dsum(rest[rest.split == "found"], dF) + dsum(rest[rest.split == "judged"], dJ)
conc = dict(total_day_sum=tot, without_top5=tot_wo, share_removal=100 * (tot - tot_wo) / tot if tot else np.nan,
            share_simple=100 * top.ret.sum() / tot if tot else np.nan, top5=top[["day", "i_in", "side", "ret", "split", "tag"]].to_dict("records"))

# per box size (tag) and per hour, found + judged
FJn["hour"] = (FJn.i_in // 3600)
by_tag = FJn.groupby(["split", "tag"]).ret.agg(["count", "mean", "sum"]).round(2).reset_index().to_dict("records")
by_hour = FJn.groupby(["split", "hour"]).ret.agg(["count", "mean", "sum"]).round(2).reset_index().to_dict("records")

json.dump(dict(runs=OUT, null=summ, conc=conc, by_tag=by_tag, by_hour=by_hour,
               price=E.groupby(["split", "price"]).size().reset_index().to_dict("records")),
          open(os.path.join(HERE, "sq_verify.json"), "w"), indent=1, default=str)
log("NULL", json.dumps(summ, default=str))
log("CONC", json.dumps(conc, default=str))
log("done")
