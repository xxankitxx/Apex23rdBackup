"""r2_skeptic_fixes: ONE chronological pass over judged -> found -> window (never the holdout).
Per session: the arena context; the per-minute label table (CE and PE result of a single trade at every minute end,
priced by the arena's own functions via ml_linear/build_labels.day_labels; found reused from ml_linear) which serves
as (a) the causal training data of the ml refit and (b) the bank from which time-matched random nulls are drawn
later (analyze.py); every idea's signals and its trades through arena.run_day at delays 0, +30 s and +120 s;
signal counts of the CUSUM detectors (firing-rate check of the feed invariance fix).
Usage: py -3.13 run_pass.py [ndays_for_smoke_test]"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time, json, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
ML = r"D:\ApexOptions\data\research\14nov\agents\ml_linear"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE); sys.path.insert(0, ML)
import numpy as np, pandas as pd
import arena, lab1s
arena._minute_feats = lambda day: None          # price-only ideas; never build shared feature files
_orig_price = arena._price
_PC = {}


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price_memo
import build_labels
import cvote
import kcp
import gen_mlA_causal as MLC

SMOKE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
SUF = "_smoke" if SMOKE else ""
LCOLS = MLC.LCOLS
STORE = {}
T = pd.read_parquet(os.path.join(ML, "labels_found.parquet"))
T = T[LCOLS]
for d, g in T.groupby("day"):
    STORE[d] = g.reset_index(drop=True)
FOUND_LABELLED = set(STORE)
del T

GENS = {
    "cv_white": lambda ctx: cvote.vote(ctx, series="white"),
    "cv_s60": lambda ctx: cvote.vote(ctx, series="s60"),
    "s10_zunion": arena.load_gen(os.path.join(HERE, "gen_s10_zunion.py")),
    "mlA_causal": lambda ctx: MLC.signals(ctx, store=STORE),
    "pushfade_k27_d10": arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\micro_1s\gen_pushfade_k27_d10.py"),
    "rx30": arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx30.py"),
}
DELAYS = (0, 30, 120)

days = [(sp, d) for sp in ("judged", "found", "window") for d in arena.sessions(sp)]
if SMOKE:
    pick = [x for x in days if x[0] == "judged"][:SMOKE] + [x for x in days if x[0] == "window"][:1]
    days = pick
rows = []; newlab = []; counts = []; errs = []
t0 = time.time()


def save():
    pd.DataFrame(rows).to_parquet(os.path.join(HERE, f"pass_trades{SUF}.parquet"))
    pd.DataFrame(counts).to_parquet(os.path.join(HERE, f"pass_counts{SUF}.parquet"))
    if newlab:
        L = pd.concat(newlab, ignore_index=True)
        L["split"] = L.day.map(dict((d, sp) for sp, d in days))
        for sp, g in L.groupby("split"):
            g.drop(columns="split").to_parquet(os.path.join(HERE, f"labels_{sp}{SUF}.parquet"))
    json.dump(errs, open(os.path.join(HERE, f"pass_errs{SUF}.json"), "w"))


for n, (sp, d) in enumerate(days):
    if d not in lab1s.meta():
        continue
    ex = arena.is_expiry(d)
    if ex and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    if d not in STORE:
        F = build_labels.day_labels(ctx)
        if F is not None:
            newlab.append(F)
            STORE[d] = F[LCOLS].reset_index(drop=True)
    c = dict(day=d, split=sp, expiry=ex)
    try:
        c["f1_raw15_h6"] = len(kcp.sig_cusum(ctx, s=15, k=0.25, h=6.0, mode="flip"))
    except Exception as e:
        c["f1_raw15_h6"] = np.nan
    for name, g in GENS.items():
        try:
            sig = g(ctx) or []
        except Exception as e:
            errs.append(dict(day=d, gen=name, err=f"{type(e).__name__}: {e}", tb=traceback.format_exc()[-800:]))
            continue
        c[name] = len(sig)
        for dl in DELAYS:
            ss = [(int(s[0]) + dl,) + tuple(s[1:]) for s in sig] if dl else sig
            for t in arena.run_day(ctx, ss):
                t.update(variant=name, delay=dl, split=sp)
                rows.append(t)
    counts.append(c)
    _PC.clear()
    if n % 10 == 0:
        print(n, sp, d, round(time.time() - t0), len(rows), flush=True)
    if n % 25 == 0:
        save()
save()
print("done", round(time.time() - t0), len(rows), "errs", len(errs), flush=True)
