"""Skeptic re-run of F2 S4_P_hApB (r2_signal_handover).
pass 1: arena.evaluate on found / judged / window (official numbers), caching the generator's output signals and the
        families' raw signals per day.
pass 2: per day, from the caches: delay tests (output shift and family-signal shift, 30 s and 120 s), the arena.pool
        baseline (the account with no rules), and two random nulls (uniform in active hours; time-of-day matched),
        5 seeds each, every null trade priced by arena's own pricing / exit ladder.
Read-only on everything except this folder."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
GD = r"D:\ApexOptions\data\research\14nov\agents\r2_signal_handover"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, GD)
import numpy as np, pandas as pd
import arena, lab1s
import hand as H
import genlib
from apex import fastlab as FL

GEN = os.path.join(GD, "gen_F2_S4_hApB.py")
FAMS = ["champ", "calm", "orb", "xfade"]
RULES = {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02}
SPLITS = ("found", "judged", "window")
SEEDS = [11, 23, 37, 51, 73]
DELAYS = (30, 120)
t00 = time.time()


def log(*a):
    print(f"[{time.time() - t00:7.0f}s]", *a, flush=True)


# ── pass 1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
FAMC, OUTC = {}, {}
_fs = H.family_signals


def fam_cached(ctx, H1s=(300, 120)):
    S = _fs(ctx, H1s=H1s)
    FAMC[ctx["day"]] = {f: S.get(f, []) for f in FAMS}
    return S


H.family_signals = fam_cached
inner = arena.load_gen(GEN)


def wrapped(ctx):
    s = inner(ctx)
    OUTC[ctx["day"]] = list(s or [])
    return s


P1 = os.path.join(HERE, "pass1.pkl")
if os.path.exists(P1):
    R, FAMC, OUTC = pickle.load(open(P1, "rb"))
    log("pass1 loaded")
else:
    log("pass1 start")
    R = arena.evaluate(wrapped, name="F2_S4_hApB", splits=SPLITS, save=os.path.join(HERE, "trades_official.parquet"))
    pickle.dump((R, FAMC, OUTC), open(P1, "wb"))
    R.to_csv(os.path.join(HERE, "official.csv"), index=False)
    log("pass1 done")
arena.report(R)
H.family_signals = _fs

T0 = pd.read_parquet(os.path.join(HERE, "trades_official.parquet"))
T0["typ"] = T0.day.map(lambda d: "expiry" if arena.is_expiry(d) else "normal")
T0["isig"] = T0.i_in.astype(int) - 1

DL = {sp: H.day_lists(sp) for sp in SPLITS}
dayset = sorted({d for sp in SPLITS for typ in ("normal", "expiry") for d in DL[sp][typ]})

# active hours per day type (all splits)
ACT = {}
for typ in ("normal", "expiry"):
    x = T0[T0.typ == typ].isig
    base = arena.EXP if typ == "expiry" else arena.NORM
    ACT[typ] = (int(max(x.min(), base["t0"])), int(min(x.max(), base["t1"]))) if len(x) else None
    log("active", typ, ACT[typ], "minutes", [v // 60 for v in ACT[typ]] if ACT[typ] else None)
POOLSEC = {typ: T0[T0.typ == typ].isig.to_numpy() for typ in ("normal", "expiry")}


def single_trades(ctx, sigs, mode=None):
    """arena.run_day's pricing and ladder for each signal ALONE (no one-position constraint)."""
    D = ctx["D"]
    mode = mode or ("realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None))
    if mode is None:
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    out = []; cache = {}
    for s in sigs:
        i, side, tag = int(s[0]), s[1], s[2]
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        P = dict(base, **{k: v for k, v in ex.items() if k in ("sl", "trail", "hold", "floor", "ptrail", "tp", "dt", "cool")})
        P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
        if i < base["t0"] or i > base["t1"]:
            continue
        K = arena.pick_strike(D, i, side, P["dt"])
        if K is None:
            continue
        key = (K, side)
        if key not in cache:
            px, how = arena._price(D, K, side, mode)
            if px is None:
                cache[key] = None
            else:
                o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                c = 0 if side == "CE" else 1
                o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                cache[key] = (Dm, how)
        if cache[key] is None:
            continue
        Dm, how = cache[key]
        t = FL.exit_ladder(Dm, i, side, 0, P, None)
        if t is None:
            continue
        t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60)
        out.append(t)
    return out


def shift(sigs, d):
    out = []
    for s in sigs:
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        out.append((int(s[0]) + d, s[1], s[2], ex))
    return out


def fam_account(ctx, SS, rules):
    pr = H.Pricer(ctx)
    if pr.mode is None:
        return []
    SS = {f: genlib.elig(L, H.isolated(pr, L)) for f, L in SS.items()}
    return H.as_signals(H.account(pr, SS, rules), SS)


VARS = {}


def add(name, L):
    VARS.setdefault(name, []).extend(L)


P2 = os.path.join(HERE, "pass2.pkl")
if os.path.exists(P2):
    VARS = pickle.load(open(P2, "rb"))
    log("pass2 loaded")
else:
    log("pass2 start", len(dayset), "days")
    for n, d in enumerate(dayset):
        ctx = arena.context(d)
        if ctx is None or d not in OUTC:
            continue
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        sigs = OUTC[d]
        exmap = {(int(s[0]), s[1]): (dict(s[3]) if len(s) > 3 and s[3] else {}) for s in sigs}
        # check: the cached signals reproduce the official trades
        rep = arena.run_day(ctx, sigs)
        off = T0[T0.day == d]
        if [(int(r["i_in"]), round(r["ret"], 6)) for r in rep] != [(int(a), round(b, 6)) for a, b in zip(off.i_in, off.ret)]:
            log("REPLAY MISMATCH", d)
        # delay A: the account's output shifted
        for dl in DELAYS:
            add(f"outshift{dl}", arena.run_day(ctx, shift(sigs, dl)))
        # delay B: every family's raw signal shifted, account re-run on the delayed signals
        SS = FAMC.get(d, {f: [] for f in FAMS})
        for dl in DELAYS:
            add(f"famshift{dl}", arena.run_day(ctx, fam_account(ctx, {f: shift(L, dl) for f, L in SS.items()}, RULES)))
        # the arena.pool baseline on the same signals (the account with no rules IS arena.pool)
        add("apool", arena.run_day(ctx, fam_account(ctx, dict(SS), {})))
        # nulls: the same trades (side, exits) at random seconds, each priced alone
        rows = [(int(a), s) for a, s in zip(off.isig, off.side)]
        if rows and ACT[typ]:
            lo, hi = ACT[typ]
            for sd in SEEDS:
                rng = np.random.default_rng(sd * 100003 + n)
                u = rng.integers(lo, hi + 1, size=len(rows))
                nul = [(int(u[k]), s, "null", {kk: vv for kk, vv in exmap.get((i, s), {}).items() if kk != "cool"}) for k, (i, s) in enumerate(rows)]
                add(f"nullU{sd}", single_trades(ctx, nul))
                pick = rng.choice(POOLSEC[typ], size=len(rows)) + rng.integers(-900, 901, size=len(rows))
                pick = np.clip(pick, lo, hi)
                nul = [(int(pick[k]), s, "nullT", {kk: vv for kk, vv in exmap.get((i, s), {}).items() if kk != "cool"}) for k, (i, s) in enumerate(rows)]
                add(f"nullT{sd}", single_trades(ctx, nul))
            # the idea's own trades priced alone the same way (so the null comparison is like for like)
            add("selfalone", single_trades(ctx, [(i, s, "self", {kk: vv for kk, vv in exmap.get((i, s), {}).items() if kk != "cool"}) for (i, s) in rows]))
        if n % 10 == 0:
            log(f"  {n + 1}/{len(dayset)} {d}")
    pickle.dump(VARS, open(P2, "wb"))
    log("pass2 done")


def S(T, sp, typ):
    days = DL[sp][typ]
    if isinstance(T, list):
        T = pd.DataFrame(T)
    return arena.stats(T, days)


res = []
for name, L in [("official", T0)] + sorted(VARS.items()):
    Tv = L if isinstance(L, pd.DataFrame) else pd.DataFrame(L)
    for sp in SPLITS:
        for typ in ("normal", "expiry"):
            st = S(Tv, sp, typ)
            res.append(dict(var=name, split=sp, typ=typ, **{k: st.get(k) for k in ("trades", "per_day", "winners", "per_trade", "day_sum", "t")}))
RES = pd.DataFrame(res)
RES.to_csv(os.path.join(HERE, "all_results.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_rows", 500):
    print(RES.to_string(index=False))

# null summaries
for kind in ("nullU", "nullT"):
    sub = RES[RES["var"].str.startswith(kind)]
    g = sub.groupby(["split", "typ"])[["trades", "per_trade", "day_sum"]].agg(["mean", "std"]).round(2)
    print(kind); print(g.to_string())

# concentration
for typ in ("normal", "expiry"):
    X = T0[(T0.typ == typ) & (T0.split.isin(["found", "judged"]))]
    tot = sum(S(T0, sp, typ).get("day_sum", 0) for sp in ("found", "judged"))
    top = X.sort_values("ret", ascending=False).head(5)
    drop = T0.drop(top.index)
    tot2 = sum(S(drop, sp, typ).get("day_sum", 0) for sp in ("found", "judged"))
    print(typ, "found+judged day_sum", round(tot, 1), "top5 rets", top.ret.round(1).tolist(), "sum", round(top.ret.sum(), 1),
          "share %", round(100 * top.ret.sum() / tot, 1) if tot else None, "| without top5 day_sum", round(tot2, 1),
          "removal share %", round(100 * (tot - tot2) / tot, 1) if tot else None)
log("all done")
