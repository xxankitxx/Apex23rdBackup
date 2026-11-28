"""skeptic check of r2_fade_exits / fadebook_mr06 (one process, single-threaded, read-only on shared files).
Normal days: xf + orb_late + hmm_fadecalm + thrust on R45mr06; expiry days: hmm_fadecalm on EC3.
0. causality probes, both day types: the session's forward AND the captured minute rows (ctx["M"]) replaced after
   second i must not move any signal <= i; the MR600 exit mask with the forward replaced after the exit row must not
   move the first exit second.
1. arena.evaluate on found / judged / window (both day types), trades saved (fb_eval_trades.parquet).
2. one pass per split over the evaluate days: base (must equal evaluate), delay +30 s / +120 s, and three nulls with
   the SAME trades per day, random seconds inside the idea's active seconds (per split and day type), SAME ladder
   (R45mr06 normal, EC3 expiry):
     null   the idea's side mix that day (the spec)
     rside  random sides (diagnostic: the spec's side mix carries the day's later counter-trend side choice)
     str    side = against the 10-minute-mean stretch (diagnostic: the mean exit is always armed)
3. concentration: share of found+judged day_sum from the 5 best trades.
Pricing is memoised per session in this process only (arena._price is a pure function of day, strike, side, mode)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_fade_exits\gen_fadebook_mr06.py"
SEEDS = [11, 23, 37, 51, 73]
SEEDS_STR = [11, 23, 37]
DELAYS = (30, 120)
SPLITS = ("found", "judged", "window")
TYPES = ("normal", "expiry")
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


_orig = arena._price
_MEMO = {"day": None, "d": {}}


def _price(D, K, side, mode):
    if D["day"] != _MEMO["day"]:
        _MEMO["day"] = D["day"]; _MEMO["d"] = {}
    k = (float(K), side, mode, id(D["fwd"]))
    if k not in _MEMO["d"]:
        _MEMO["d"][k] = _orig(D, K, side, mode)
    return _MEMO["d"][k]


arena._price = _price

gen = arena.load_gen(GEN)
import r2fx, ladders as LD          # the generator's own modules (already imported by genlib)
assert r2fx.__file__.replace("\\", "/").lower().endswith("agents/r2_fade_exits/r2fx.py"), r2fx.__file__
assert LD.__file__.replace("\\", "/").lower().endswith("agents/r2_fade_exits/ladders.py"), LD.__file__
LADS = {"normal": LD.NV["R45mr06"], "expiry": LD.EV["EC3"]}
import fam
assert fam.stall.__name__ == "_dispatch", "r2fx did not route fam.stall"
log("ladders", LADS["normal"](None, 0, "CE", {}), "| expiry EC3 at 09:20 / 11:00 / 14:30 (dte0):",
    [LADS["expiry"]({"D": {"dte": 0}}, 60 * m + 59, "CE", {})["hold"] for m in (5, 105, 315)])


def day_list(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


# ── 0. causality probes ─────────────────────────────────────────────────────────────────────────────────────────────
def perturbed_ctx(ctx, cut, rng):
    """the same session with the forward after second `cut` replaced by an unrelated random walk, and every captured
    minute row whose decision second is > cut replaced by noise (cut = N-1: no change, same recomputation)."""
    D = ctx["D"]
    D2 = FL.Day(dict(D))
    fw = np.array(D["fwd"], float).copy()
    if cut < len(fw) - 1:
        base = fw[cut] if np.isfinite(fw[cut]) else np.nanmean(fw[:cut + 1])
        fw[cut + 1:] = base + np.cumsum(rng.normal(0, 3.0, len(fw) - cut - 1))
    D2["fwd"] = fw
    D2["fs"] = FL.ema(fw, 5.0)
    M = ctx.get("M")
    M2 = None
    if M is not None:
        M2 = M.copy()
        late = M2["i"].to_numpy() > cut
        if late.any():
            for c in M2.columns:
                if c in ("i", "minute", "day") or not np.issubdtype(M2[c].dtype, np.number):
                    continue
                v = M2[c].to_numpy(float)
                sd = np.nanstd(v) if np.isfinite(v).any() else 1.0
                mu = np.nanmean(v) if np.isfinite(v).any() else 0.0
                v = v.copy(); v[late] = mu + (sd if sd > 0 else 1.0) * rng.normal(0, 1.5, late.sum())
                M2[c] = v
    return dict(ctx, D=D2, X=lab1s.feats_full(D2), M=M2)


def sig_upto(s, i):
    return [(int(x[0]), x[1], x[2], json.dumps(x[3], sort_keys=True, default=str) if len(x) > 3 else "") for x in s if x[0] <= i]


probe = dict(entry_checked=0, entry_moved=0, exit_checked=0, exit_moved=0, by_tag={}, details=[])
rng0 = np.random.default_rng(99)
for typ in TYPES:
    pdays = (day_list("found", typ)[::12][:5] + day_list("judged", typ)[::12][:4])
    for d in pdays:
        ctx = arena.context(d)
        if ctx is None:
            continue
        r2fx._DAY.pop(d, None)
        c0 = perturbed_ctx(ctx, FL.N - 1, rng0)                  # same session, same recomputation path
        s0 = gen(c0) or []
        r2fx._DAY.pop(d, None)
        if not s0:
            continue
        tags = sorted({x[2] for x in s0})
        picks = []
        for tg in tags:                                           # up to 2 signals per tag
            ss = [x for x in s0 if x[2] == tg]
            picks += [ss[k] for k in sorted({0, len(ss) // 2})]
        for s in picks:
            i = int(s[0])
            c2 = perturbed_ctx(ctx, i, rng0)
            s2 = gen(c2) or []
            r2fx._DAY.pop(d, None)
            a, b = sig_upto(s0, i), sig_upto(s2, i)
            probe["entry_checked"] += 1
            probe["by_tag"][s[2]] = probe["by_tag"].get(s[2], 0) + 1
            if a != b:
                probe["entry_moved"] += 1; probe["details"].append(dict(day=d, i=i, tag=s[2], kind="entry", a=a[-3:], b=b[-3:]))
        r2fx.prep(ctx)                                            # restore the true session's cache
        if typ == "normal":
            sig = gen(ctx) or []
            T = arena.run_day(ctx, sig)
            for t in [t for t in T if t["why"] == "MR600"][:4]:
                i = t["i_in"] - 1; a_ = t["i_in"]; kx = t["hold_s"] - 1
                m1 = r2fx.mr(600, 60)
                cc = dict(D=ctx["D"], i=i, a=a_, sg=1.0 if t["side"] == "CE" else -1.0, L=min(2701, FL.N - a_))
                x1 = m1(cc); k1 = int(np.flatnonzero(x1[1])[0])
                c2 = perturbed_ctx(ctx, a_ + k1, rng0)
                r2fx._DAY.pop(d, None); r2fx.prep(c2)
                x2 = m1(dict(cc, D=c2["D"])); w2 = np.flatnonzero(x2[1]) if x2 is not None else []
                k2 = int(w2[0]) if len(w2) else -1
                r2fx._DAY.pop(d, None); r2fx.prep(ctx)
                probe["exit_checked"] += 1
                if k1 != k2 or k1 != kx:
                    probe["exit_moved"] += 1; probe["details"].append(dict(day=d, i=i, kind="exit", k_trade=kx, k1=k1, k2=k2))
    log("PROBE", typ, json.dumps({k: v for k, v in probe.items() if k != "details"}), json.dumps(probe["details"][-3:], default=str))
arena._CTX.clear(); r2fx._DAY.clear()

# ── 1. the harness itself ─────────────────────────────────────────────────────────────────────────────────────────────
R = arena.evaluate(gen, name="fadebook_mr06", splits=SPLITS, save=os.path.join(HERE, "fb_eval_trades.parquet"))
R.to_csv(os.path.join(HERE, "fb_eval.csv"), index=False)
arena.report(R)
log("evaluate done")
E = pd.read_parquet(os.path.join(HERE, "fb_eval_trades.parquet"))
E["typ"] = np.where(E.dte == 0, "expiry", "normal")
log("exit reasons", json.dumps({f"{sp}/{ty}": g.why.value_counts().to_dict() for (sp, ty), g in E.groupby(["split", "typ"])}))
log("by tag", json.dumps({f"{sp}/{tg}": [int(len(g)), round(float(g.ret.mean()), 2)] for (sp, tg), g in E.groupby(["split", "tag"])}))


def st(T, days):
    return arena.stats(T if (T is not None and len(T)) else None, days)


def null_day(ctx, idea_day, lo, hi, rng, lad, mode="null"):
    """n trades on this session at random seconds in [lo, hi], one position at a time, the idea's ladder."""
    n = len(idea_day)
    if n == 0:
        return []
    nce = int((idea_day.side == "CE").sum()); npe = n - nce
    A = r2fx.prep(ctx)
    best = []
    for att in range(80):
        m = 2 * n + 4 + att // 10 * n
        sec = np.sort(rng.integers(lo, hi + 1, size=m))
        if mode == "str":
            sides = np.where(A["fs"][sec] > A["m600"][sec], "PE", "CE")
        elif mode == "rside":
            sides = np.where(rng.random(m) < 0.5, "CE", "PE")
        else:
            kce = int(np.ceil(m * nce / n)); kpe = m - kce
            if npe and kpe < npe:
                kpe = npe; kce = m - kpe
            sides = np.array(["CE"] * kce + ["PE"] * kpe); rng.shuffle(sides)
        sigs = [(int(s), str(sd), mode, lad(ctx, int(s), str(sd), {})) for s, sd in zip(sec, sides)]
        T = arena.run_day(ctx, sigs)
        if mode == "null":
            ce = [t for t in T if t["side"] == "CE"]; pe = [t for t in T if t["side"] == "PE"]
            if len(ce) >= nce and len(pe) >= npe:
                pick = [ce[k] for k in rng.choice(len(ce), nce, replace=False)] + [pe[k] for k in rng.choice(len(pe), npe, replace=False)]
                return sorted(pick, key=lambda t: t["i_in"])
        elif len(T) >= n:
            return [T[k] for k in sorted(rng.choice(len(T), n, replace=False))]
        if len(T) > len(best):
            best = T
    return best[:n]


OUT = {}
ALLT = []
for si, sp in enumerate(SPLITS):
    days = {ty: day_list(sp, ty) for ty in TYPES}
    act = {}
    for ty in TYPES:
        Ei = E[(E.split == sp) & E.day.isin(days[ty])]
        if len(Ei):
            act[ty] = (int((Ei.i_in - 1).min()), int((Ei.i_in - 1).max()))
            log(sp, ty, "days", len(days[ty]), "idea trades", len(Ei), "active seconds", act[ty], f"({act[ty][0] // 60}-{act[ty][1] // 60} min)")
    nullk = ([f"null{s}" for s in SEEDS] + [f"rside{s}" for s in SEEDS] + [f"str{s}" for s in SEEDS_STR]) if sp != "window" else []
    keys = ["base"] + [f"d{d}" for d in DELAYS] + nullk
    acc = {k: [] for k in keys}
    rngs = {k: np.random.default_rng([int(k.lstrip("abcdefghijklmnopqrstuvwxyz")), si, len(k)]) for k in nullk}
    alld = sorted(days["normal"] + days["expiry"])
    for k, d in enumerate(alld):
        ty = "expiry" if arena.is_expiry(d) else "normal"
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        b = arena.run_day(ctx, sig)
        acc["base"] += b
        for dl in DELAYS:
            sh = [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig]
            acc[f"d{dl}"] += arena.run_day(ctx, sh)
        if nullk and b and ty in act:
            idd = pd.DataFrame(b)
            lo, hi = act[ty]
            for key in nullk:
                mode = "".join(ch for ch in key if ch.isalpha())
                acc[key] += [dict(t) for t in null_day(ctx, idd, lo, hi, rngs[key], LADS[ty], mode)]
        if k % 20 == 0:
            log(sp, k, d, ty, "base so far", len(acc["base"]))
    res = {}
    for key, L in acc.items():
        T = pd.DataFrame(L)
        if len(T):
            T["split"] = sp; T["run"] = key
            ALLT.append(T)
        for ty in TYPES:
            res[f"{key}|{ty}"] = st(T, days[ty])
        res[f"{key}|both"] = st(T, sorted(days["normal"] + days["expiry"]))
    B = pd.DataFrame(acc["base"]); Ei = E[E.split == sp]
    same = len(B) == len(Ei) and np.allclose(B.sort_values(["day", "i_in"]).ret.to_numpy(), Ei.sort_values(["day", "i_in"]).ret.to_numpy())
    res["base_equals_evaluate"] = bool(same)
    OUT[sp] = res
    log(sp, json.dumps({k: (v if isinstance(v, bool) else {x: v[x] for x in ("trades", "per_trade", "day_sum", "t") if x in v}) for k, v in res.items()}))
    pd.concat(ALLT, ignore_index=True).to_parquet(os.path.join(HERE, "fb_runs_trades.parquet"))

summ = {}
for sp in ("found", "judged"):
    r = OUT[sp]
    for ty in TYPES + ("both",):
        for pre, ss in (("null", SEEDS), ("rside", SEEDS), ("str", SEEDS_STR)):
            pt = [r[f"{pre}{s}|{ty}"].get("per_trade", np.nan) for s in ss]; ds = [r[f"{pre}{s}|{ty}"].get("day_sum", 0) for s in ss]
            nt = [r[f"{pre}{s}|{ty}"].get("trades", 0) for s in ss]
            bb = r[f"base|{ty}"]
            summ[f"{sp}|{ty}|{pre}"] = dict(idea_per_trade=bb.get("per_trade"), idea_day_sum=bb.get("day_sum"), idea_trades=bb.get("trades"),
                                            per_trade_mean=float(np.nanmean(pt)), per_trade_sd=float(np.nanstd(pt, ddof=1)), per_trade=pt,
                                            day_sum_mean=float(np.mean(ds)), day_sum_sd=float(np.std(ds, ddof=1)), day_sum=ds, trades=nt)

dsum = lambda T, days: st(T, days).get("day_sum", 0.0)
FJ = E[E.split.isin(["found", "judged"])].copy()
parts = [(sp, ty, day_list(sp, ty)) for sp in ("found", "judged") for ty in TYPES]
tot = sum(dsum(FJ[FJ.split == sp], dd) for sp, ty, dd in parts)
top = FJ.nlargest(5, "ret")
rest = FJ.drop(top.index)
tot_wo = sum(dsum(rest[rest.split == sp], dd) for sp, ty, dd in parts)
conc = dict(total_day_sum=tot, without_top5=tot_wo, share_removal=100 * (tot - tot_wo) / tot if tot else np.nan,
            share_simple=100 * top.ret.sum() / tot if tot else np.nan,
            top5=top[["day", "i_in", "side", "tag", "ret", "why", "split", "typ"]].to_dict("records"))
for ty in TYPES:
    FJt = FJ[FJ.typ == ty]; pt_ = [(sp, dd) for sp, t_, dd in parts if t_ == ty]
    tt = sum(dsum(FJt[FJt.split == sp], dd) for sp, dd in pt_)
    tp = FJt.nlargest(5, "ret"); rr = FJt.drop(tp.index)
    tw = sum(dsum(rr[rr.split == sp], dd) for sp, dd in pt_)
    conc[f"{ty}_total"] = tt; conc[f"{ty}_without_top5"] = tw; conc[f"{ty}_share_removal"] = 100 * (tt - tw) / tt if tt else np.nan

json.dump(dict(probe=probe, runs=OUT, null=summ, conc=conc), open(os.path.join(HERE, "fb_verify.json"), "w"), indent=1, default=str)
log("NULL", json.dumps(summ, default=str))
log("CONC", json.dumps(conc, default=str))
log("done")
