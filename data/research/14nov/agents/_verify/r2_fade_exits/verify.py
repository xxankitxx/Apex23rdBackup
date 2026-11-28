"""skeptic check of r2_fade_exits / xf_mr06 (one process, single-threaded, read-only on shared files).
0. causality probes: (a) entry stream with the session's forward replaced after second i (signals <= i must not move);
   (b) the MR600 exit mask with the forward replaced after the exit row (the first exit second must not move).
1. arena.evaluate on found / judged / window (both day types), trades saved.
2. one pass per split over normal days: base (must equal evaluate), delay +30 s / +120 s, random null x 5 seeds
   (same trades per day and side mix, random seconds inside the idea's active seconds, SAME R45mr06 ladder), and a
   diagnostic 'stretch null' (random seconds, side = against the 10-minute-mean stretch, so the MR exit is always armed).
3. concentration: share of found+judged day_sum from the 5 best trades."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_fade_exits\gen_xf_mr06.py"
SEEDS = [11, 23, 37, 51, 73]
DELAYS = (30, 120)
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


gen = arena.load_gen(GEN)
import r2fx, ladders as LD          # the generator's own modules (already imported by genlib)
assert r2fx.__file__.replace("\\", "/").lower().endswith("agents/r2_fade_exits/r2fx.py"), r2fx.__file__
assert LD.__file__.replace("\\", "/").lower().endswith("agents/r2_fade_exits/ladders.py"), LD.__file__
LAD = LD.NV["R45mr06"]
XE = LAD(None, 0, "CE", {})
log("ladder", XE)
import fam
assert fam.stall.__name__ == "_dispatch", "r2fx did not route fam.stall"


def norm_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


# ── 0. causality probes ─────────────────────────────────────────────────────────────────────────────────────────────
def perturbed_ctx(ctx, cut, rng):
    """the same session with the forward after second `cut` replaced by an unrelated random walk."""
    D = ctx["D"]
    D2 = FL.Day(dict(D))
    fw = np.array(D["fwd"], float).copy()
    base = fw[cut] if np.isfinite(fw[cut]) else np.nanmean(fw[:cut + 1])
    fw[cut + 1:] = base + np.cumsum(rng.normal(0, 3.0, len(fw) - cut - 1))
    D2["fwd"] = fw
    D2["fs"] = FL.ema(fw, 5.0)
    return dict(ctx, D=D2, X=lab1s.feats_full(D2))


probe = dict(entry_checked=0, entry_moved=0, exit_checked=0, exit_moved=0, details=[])
rng0 = np.random.default_rng(99)
pdays = norm_days("found")[::15][:6]
for d in pdays:
    ctx = arena.context(d)
    if ctx is None:
        continue
    sig = gen(ctx) or []
    for s in sig[:: max(1, len(sig) // 4)][:4]:
        i = int(s[0])
        r2fx._DAY.pop(d, None)
        c2 = perturbed_ctx(ctx, i, rng0)
        s2 = gen(c2) or []
        r2fx._DAY.pop(d, None); r2fx.prep(ctx)                 # restore the true session's cache
        a = [(x[0], x[1]) for x in sig if x[0] <= i]; b = [(x[0], x[1]) for x in s2 if x[0] <= i]
        probe["entry_checked"] += 1
        if a != b:
            probe["entry_moved"] += 1; probe["details"].append(dict(day=d, i=i, kind="entry", a=a[-3:], b=b[-3:]))
    # exit mask probe on the day's actual trades
    T = arena.run_day(ctx, sig)
    for t in T[:4]:
        if t["why"] != "MR600":
            continue
        i = t["i_in"] - 1; a_ = t["i_in"]; kx = t["hold_s"] - 1; L = 2701
        m1 = r2fx.mr(600, 60)
        cc = dict(D=ctx["D"], i=i, a=a_, sg=1.0 if t["side"] == "CE" else -1.0, L=min(L, FL.N - a_))
        x1 = m1(cc); k1 = int(np.flatnonzero(x1[1])[0])
        cut = a_ + k1
        c2 = perturbed_ctx(ctx, cut, rng0)
        r2fx._DAY.pop(d, None); r2fx.prep(c2)
        cc2 = dict(cc, D=c2["D"])
        x2 = m1(cc2); w2 = np.flatnonzero(x2[1]) if x2 is not None else []
        k2 = int(w2[0]) if len(w2) else -1
        r2fx._DAY.pop(d, None); r2fx.prep(ctx)
        probe["exit_checked"] += 1
        if k1 != k2 or k1 != kx:
            probe["exit_moved"] += 1; probe["details"].append(dict(day=d, i=i, kind="exit", k_trade=kx, k1=k1, k2=k2))
log("PROBE", json.dumps(probe, default=str))

# ── 1. the harness itself ─────────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(gen, name="xf_mr06", splits=("found", "judged", "window"), save=os.path.join(HERE, "eval_trades.parquet"))
R.to_csv(os.path.join(HERE, "eval.csv"), index=False)
arena.report(R)
log("evaluate done")
E = pd.read_parquet(os.path.join(HERE, "eval_trades.parquet"))
log("exit reasons by split", json.dumps({sp: E[E.split == sp].why.value_counts().to_dict() for sp in E.split.unique()}))


def st(T, days):
    return arena.stats(T if (T is not None and len(T)) else None, days)


def null_day(ctx, idea_day, lo, hi, rng, stretch=False):
    n = len(idea_day)
    if n == 0:
        return []
    nce = int((idea_day.side == "CE").sum()); npe = n - nce
    A = r2fx.prep(ctx)
    best = []
    for att in range(80):
        m = 2 * n + 4 + att // 10 * n
        sec = np.sort(rng.integers(lo, hi + 1, size=m))
        if stretch:
            sides = np.where(A["fs"][sec] > A["m600"][sec], "PE", "CE")
        else:
            kce = int(np.ceil(m * nce / n)); kpe = m - kce
            if npe and kpe < npe:
                kpe = npe; kce = m - kpe
            sides = np.array(["CE"] * kce + ["PE"] * kpe); rng.shuffle(sides)
        sigs = [(int(s), str(sd), "null", LAD(ctx, int(s), str(sd), {})) for s, sd in zip(sec, sides)]
        T = arena.run_day(ctx, sigs)
        if stretch:
            if len(T) >= n:
                return [T[k] for k in sorted(rng.choice(len(T), n, replace=False))]
        else:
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
    sig_s = Ei.i_in - 1
    lo, hi = int(sig_s.min()), int(sig_s.max())
    log(sp, "normal days", len(days), "idea trades", len(Ei), "active seconds", lo, hi, f"({lo // 60}-{hi // 60} min)")
    keys = ["base"] + [f"d{d}" for d in DELAYS] + ([f"null{s}" for s in SEEDS] + [f"str{s}" for s in SEEDS] if sp != "window" else [])
    acc = {k: [] for k in keys}
    rngs = {s: np.random.default_rng([s, si]) for s in SEEDS}
    rngs2 = {s: np.random.default_rng([s, si, 7]) for s in SEEDS}
    for k, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        b = arena.run_day(ctx, sig)
        acc["base"] += b
        for dl in DELAYS:
            sh = [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig]
            acc[f"d{dl}"] += arena.run_day(ctx, sh)
        if sp != "window":
            idd = pd.DataFrame(b) if b else pd.DataFrame(columns=["side"])
            for s in SEEDS:
                acc[f"null{s}"] += [dict(t) for t in null_day(ctx, idd, lo, hi, rngs[s])]
                acc[f"str{s}"] += [dict(t) for t in null_day(ctx, idd, lo, hi, rngs2[s], stretch=True)]
        if k % 15 == 0:
            log(sp, k, d, "base so far", len(acc["base"]))
    res = {}
    for key, L in acc.items():
        T = pd.DataFrame(L)
        if len(T):
            T["split"] = sp; T["run"] = key
            ALLT[(sp, key)] = T
        res[key] = st(T, days)
    B = pd.DataFrame(acc["base"])
    same = len(B) == len(Ei) and np.allclose(B.sort_values(["day", "i_in"]).ret.to_numpy(), Ei.sort_values(["day", "i_in"]).ret.to_numpy())
    res["base_equals_evaluate"] = bool(same)
    OUT[sp] = res
    log(sp, json.dumps({k: (v if isinstance(v, bool) else {x: v[x] for x in ("trades", "per_day", "winners", "per_trade", "day_sum", "t") if x in v}) for k, v in res.items()}))

pd.concat(ALLT.values(), ignore_index=True).to_parquet(os.path.join(HERE, "runs_trades.parquet"))

summ = {}
for sp in ("found", "judged"):
    r = OUT[sp]
    for pre in ("null", "str"):
        pt = [r[f"{pre}{s}"].get("per_trade", np.nan) for s in SEEDS]; ds = [r[f"{pre}{s}"].get("day_sum", 0) for s in SEEDS]
        nt = [r[f"{pre}{s}"].get("trades", 0) for s in SEEDS]
        summ[f"{sp}_{pre}"] = dict(idea_per_trade=r["base"]["per_trade"], idea_day_sum=r["base"]["day_sum"], idea_trades=r["base"]["trades"],
                                   per_trade_mean=float(np.mean(pt)), per_trade_sd=float(np.std(pt, ddof=1)), per_trade=pt,
                                   day_sum_mean=float(np.mean(ds)), day_sum_sd=float(np.std(ds, ddof=1)), day_sum=ds, trades=nt)

dsum = lambda T, days: st(T, days).get("day_sum", 0.0)
dF, dJ = norm_days("found"), norm_days("judged")
FJn = E[((E.split == "found") & E.day.isin(dF)) | ((E.split == "judged") & E.day.isin(dJ))].copy()
tot = dsum(FJn[FJn.split == "found"], dF) + dsum(FJn[FJn.split == "judged"], dJ)
top = FJn.nlargest(5, "ret")
rest = FJn.drop(top.index)
tot_wo = dsum(rest[rest.split == "found"], dF) + dsum(rest[rest.split == "judged"], dJ)
conc = dict(total_day_sum=tot, without_top5=tot_wo, share_removal=100 * (tot - tot_wo) / tot if tot else np.nan,
            share_simple=100 * top.ret.sum() / tot if tot else np.nan, top5=top[["day", "i_in", "side", "ret", "why", "split"]].to_dict("records"))

json.dump(dict(probe=probe, runs=OUT, null=summ, conc=conc), open(os.path.join(HERE, "verify.json"), "w"), indent=1, default=str)
log("NULL", json.dumps(summ, default=str))
log("CONC", json.dumps(conc, default=str))
log("done")
