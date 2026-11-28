"""skeptic verification of F1 S4_P_hAp (r2_signal_handover). One pass over found, judged, window: arena.evaluate on the
generator itself (wrapped only to record per-day side products), the arena.pool baseline on the same family signals
(genlib.make with no rules), 30 s / 120 s delayed copies of the generator's signals, and a 5-seed random-entry null
(same trades per day, same side + exit mix, random seconds inside the idea's active hours, non-overlapping)."""
import os, sys, json, time, pickle
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\r2_signal_handover"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_signal_handover\gen_F1_S4_hAp.py"
g = arena.load_gen(GEN)
import hand as H, genlib
FAMS = ["champ", "calm", "orb", "xfade"]
_fs = H.family_signals
_memo = {}


def fs_memo(ctx, H1s=()):
    k = ctx["day"]
    if k not in _memo:
        _memo.clear()
        _memo[k] = _fs(ctx, H1s=())
    return _memo[k]


H.family_signals = fs_memo           # same output, computed once per day for the idea and the pool baseline
poolgen = genlib.make(FAMS, {})
WIN = {"normal": (300, 20700), "expiry": (150, 19500)}
SEEDS = [11, 23, 37, 41, 53]
DELAYS = (30, 120)
STORE = {}
LOG = open(os.path.join(OUT, "verify_f1.log"), "a", encoding="utf-8")
T0 = time.time()


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def null_sigs(ctx, pr, pairs, typ, rng):
    lo, hi = WIN[typ]
    lo = max(lo, pr.base["t0"]); hi = min(hi, pr.base["t1"])
    chosen = []; out = []
    order = list(pairs); rng.shuffle(order)
    for side, ex in order:
        for _ in range(600):
            s = int(rng.integers(lo, hi + 1))
            t = pr.trade(s, side, ex)
            if t is None:
                continue
            io = t["i_out"]
            if all((s >= cio - 1) or (cs >= io - 1) for cs, cio in chosen):
                chosen.append((s, io)); out.append((s, side, "null", dict(ex)))
                break
    return sorted(out, key=lambda x: x[0])


def wrapped(ctx):
    day = ctx["day"]
    sig = g(ctx) or []
    typ = "expiry" if ctx["D"]["dte0"] else "normal"
    rec = dict(typ=typ, n_sig=len(sig))
    T = arena.run_day(ctx, sig)
    rec["idea"] = T
    rec["pool"] = arena.run_day(ctx, poolgen(ctx) or [])
    for d in DELAYS:
        rec[f"d{d}"] = arena.run_day(ctx, [(int(s[0]) + d, s[1], s[2], dict(s[3]) if len(s) > 3 and s[3] else {}) for s in sig])
    # null: one (side, family exits) pair per idea trade
    S = _memo.get(day, {})
    exs = {}
    for f, L in S.items():
        for (i, side, tag, ex) in L:
            exs[(f, int(i), side)] = ex
    bysig = {int(s[0]) + 1: s for s in sig}
    pairs = []
    for t in T:
        s = bysig.get(int(t["i_in"]))
        fam = s[2].split(":")[0]
        ex = dict(exs.get((fam, int(s[0]), s[1]), {}))
        ex["cool"] = -1
        pairs.append((t["side"], ex))
    pr = H.Pricer(ctx)
    rec["null"] = {}
    rec["null_short"] = 0
    if pr.mode is not None and pairs:
        for sd in SEEDS:
            rng = np.random.default_rng(sd * 100003 + int(day.replace("-", "")) % 99991)
            ns = null_sigs(ctx, pr, pairs, typ, rng)
            NT = arena.run_day(ctx, ns)
            rec["null"][sd] = NT
            rec["null_short"] += len(pairs) - len(NT)
    STORE[day] = rec
    if len(STORE) % 10 == 1:
        log(f"  {len(STORE)} {day} {typ} sig {len(sig)} trades {len(T)} null_short {rec['null_short']} {time.time() - T0:.0f}s")
    return sig


if __name__ == "__main__":
    log("start", time.ctime())
    R = arena.evaluate(wrapped, name="F1_S4_hAp_verify", splits=("found", "judged", "window"), pooled=False,
                       save=os.path.join(OUT, "eval_trades.parquet"))
    arena.report(R)
    R.to_csv(os.path.join(OUT, "eval_rows.csv"), index=False)
    pickle.dump(STORE, open(os.path.join(OUT, "store.pkl"), "wb"))
    log("done", f"{time.time() - T0:.0f}s")
