"""skeptic check of r2_xfade_two_sided / xfade_gauge (one process, single-threaded, read-only on shared files).
1. arena.evaluate on found / judged / window (both day types), saved trades.
2. one pass per split over normal days: base (must equal evaluate), delay +30 s / +120 s, random null x 5 seeds
   (same trades per day and side mix, random seconds inside the idea's active hours, same XE ladder).
3. concentration: share of found+judged day_sum from the 5 best trades."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_xfade_two_sided\gen_xfade_gauge.py"
SEEDS = [11, 23, 37, 51, 73]
DELAYS = (30, 120)
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


gen = arena.load_gen(GEN)
import xlib as XL          # the generator's own library (already imported by gen_lib); its XE ladder for the null
assert XL.__file__.replace("\\", "/").lower().endswith("r2_xfade_two_sided/xlib.py"), XL.__file__
XE = dict(XL.XE)

# ── 1. the harness itself ─────────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(gen, name="xfade_gauge", splits=("found", "judged", "window"), save=os.path.join(HERE, "eval_trades.parquet"))
R.to_csv(os.path.join(HERE, "eval.csv"), index=False)
arena.report(R)
log("evaluate done")
E = pd.read_parquet(os.path.join(HERE, "eval_trades.parquet"))


def norm_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def st(T, days):
    return arena.stats(T if (T is not None and len(T)) else None, days)


def null_day(ctx, idea_day, lo, hi, rng):
    n = len(idea_day)
    if n == 0:
        return []
    nce = int((idea_day.side == "CE").sum()); npe = n - nce
    best = []
    for att in range(80):
        m = 2 * n + 4 + att // 10 * n
        sec = np.sort(rng.integers(lo, hi + 1, size=m))
        kce = int(np.ceil(m * nce / n)); kpe = m - kce
        if npe and kpe < npe:
            kpe = npe; kce = m - kpe
        sides = np.array(["CE"] * kce + ["PE"] * kpe); rng.shuffle(sides)
        sigs = [(int(s), str(sd), "null", dict(XE)) for s, sd in zip(sec, sides)]
        T = arena.run_day(ctx, sigs)
        ce = [t for t in T if t["side"] == "CE"]; pe = [t for t in T if t["side"] == "PE"]
        if len(ce) >= nce and len(pe) >= npe:
            pick = [ce[k] for k in rng.choice(len(ce), nce, replace=False)] + [pe[k] for k in rng.choice(len(pe), npe, replace=False)]
            return pick
        if len(T) > len(best):
            best = T
    return best[:n]


OUT = {}
ALLT = {}
for si, sp in enumerate(("found", "judged", "window")):
    days = norm_days(sp)
    Ei = E[(E.split == sp) & E.day.isin(days)]
    sig_s = Ei.i_in - 1
    lo, hi = int(sig_s.min()), int(sig_s.max())
    log(sp, "normal days", len(days), "idea trades", len(Ei), "active seconds", lo, hi, f"({lo // 60}-{hi // 60} min)")
    acc = {"base": [], **{f"d{d}": [] for d in DELAYS}, **{f"null{s}": [] for s in SEEDS}}
    rngs = {s: np.random.default_rng([s, si]) for s in SEEDS}
    for k, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        b = arena.run_day(ctx, sig)
        for t in b:
            t.update(day=d)
        acc["base"] += b
        for dl in DELAYS:
            sh = [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig]
            T = arena.run_day(ctx, sh)
            for t in T:
                t.update(day=d)
            acc[f"d{dl}"] += T
        if sp != "window":
            idd = pd.DataFrame(b) if b else pd.DataFrame(columns=["side"])
            for s in SEEDS:
                T = null_day(ctx, idd, lo, hi, rngs[s])
                for t in T:
                    t.update(day=d)
                acc[f"null{s}"] += [dict(t) for t in T]
        if k % 15 == 0:
            log(sp, k, d, "base so far", len(acc["base"]))
    res = {}
    for key, L in acc.items():
        if key.startswith("null") and sp == "window":
            continue
        T = pd.DataFrame(L)
        if len(T):
            T["split"] = sp; T["run"] = key
            ALLT[(sp, key)] = T
        res[key] = st(T, days)
    OUT[sp] = res
    # base must equal evaluate's own trades
    B = pd.DataFrame(acc["base"])
    same = len(B) == len(Ei) and np.allclose(B.sort_values(["day", "i_in"]).ret.to_numpy(), Ei.sort_values(["day", "i_in"]).ret.to_numpy())
    res["base_equals_evaluate"] = bool(same)
    log(sp, json.dumps({k: (v if isinstance(v, bool) else {x: v[x] for x in ("trades", "per_day", "winners", "per_trade", "day_sum", "t") if x in v}) for k, v in res.items()}))

pd.concat(ALLT.values(), ignore_index=True).to_parquet(os.path.join(HERE, "runs_trades.parquet"))

# ── null summary ─────────────────────────────────────────────────────────────────────────────────────────────────────
summ = {}
for sp in ("found", "judged"):
    r = OUT[sp]
    pt = [r[f"null{s}"].get("per_trade", np.nan) for s in SEEDS]; ds = [r[f"null{s}"].get("day_sum", 0) for s in SEEDS]
    nt = [r[f"null{s}"].get("trades", 0) for s in SEEDS]
    summ[sp] = dict(idea_per_trade=r["base"]["per_trade"], idea_day_sum=r["base"]["day_sum"], idea_trades=r["base"]["trades"],
                    null_per_trade_mean=float(np.mean(pt)), null_per_trade_sd=float(np.std(pt, ddof=1)), null_per_trade=pt,
                    null_day_sum_mean=float(np.mean(ds)), null_day_sum_sd=float(np.std(ds, ddof=1)), null_day_sum=ds, null_trades=nt)

# ── concentration ────────────────────────────────────────────────────────────────────────────────────────────────────
dsum = lambda T, days: st(T, days).get("day_sum", 0.0)
dF, dJ = norm_days("found"), norm_days("judged")
FJn = E[((E.split == "found") & E.day.isin(dF)) | ((E.split == "judged") & E.day.isin(dJ))].copy()
tot = dsum(FJn[FJn.split == "found"], dF) + dsum(FJn[FJn.split == "judged"], dJ)
top = FJn.nlargest(5, "ret")
rest = FJn.drop(top.index)
tot_wo = dsum(rest[rest.split == "found"], dF) + dsum(rest[rest.split == "judged"], dJ)
conc = dict(total_day_sum=tot, without_top5=tot_wo, share_removal=100 * (tot - tot_wo) / tot if tot else np.nan,
            share_simple=100 * top.ret.sum() / tot if tot else np.nan, top5=top[["day", "i_in", "side", "ret", "split"]].to_dict("records"))

json.dump(dict(runs=OUT, null=summ, conc=conc), open(os.path.join(HERE, "verify.json"), "w"), indent=1, default=str)
log("NULL", json.dumps(summ, default=str))
log("CONC", json.dumps(conc, default=str))
log("done")
