"""Skeptic check of "orb_late (re-score)" (agents/opening/gen_orb_late.py) on the arena harness, read-only.

Pass 1: arena.evaluate itself on found / judged / window (the official numbers), with a wrapper generator that, on the
same session contexts, also runs (all through arena.run_day):
  * delay 30 s and 120 s (every signal shifted later)
  * null A "match": per day the idea's trade count and the idea's own sides (chronological), random entry seconds
    uniform in 10:15:00-13:29:59 (the idea's active hours), re-drawn up to 60 times until the count matches
  * null A "seq": the same, but sequential (entry k uniform in [free, 13:29:59]); outcome-unbiased, may lose trades
  * the idea and null A match priced with CAUSAL real IV (zero-order hold of the last completed minute's IV)
Pass 2 (days with idea trades only): null B = the idea's sides permuted across ALL its trades (same global side mix,
day-level side information destroyed), count-matched as null A.
Seeds 11, 23, 37, 41, 53. Single process, single thread. Writes only into this folder.
"""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"
SEEDS = [11, 23, 37, 41, 53]
ACT0, ACT1 = 60 * 60, 255 * 60 - 1          # 10:15:00 .. 13:29:59 (orb30 until 12:58:59, orb60 until 13:29:59)
SPL = ("found", "judged", "window")
N = FL.N

# read-only guard: never let arena build a missing minute-feature file (the generator does not read ctx["M"])
_orig_mf = arena._minute_feats
def _mf_ro(day):
    return _orig_mf(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
arena._minute_feats = _mf_ro

SPLIT_OF = {d: sp for sp in SPL for d in arena.sessions(sp)}
gen = arena.load_gen(GEN)


# ── causal real-IV pricing (zero-order hold of the last COMPLETED minute's implied vol) ─────────────────────────────
def realiv_zoh(D, K, side):
    wx = arena._wx(D["day"])
    if wx is None:
        return None
    from s44_wxfeat import minute_grid
    key = f"opt:{int(K)}:{'call' if side == 'CE' else 'put'}"
    if key not in set(wx.what.unique()):
        return None
    c = minute_grid(wx, key)
    if not np.isfinite(c).any():
        return None
    fw = FL._ffill0(D["fwd"])
    call = side == "CE"
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    with np.errstate(all="ignore"):
        ivm = FL.iv_of(fw[ends], float(K), D["T"][ends], c, call)
    ivm = pd.Series(ivm).ffill().bfill().to_numpy()
    if not np.isfinite(ivm).any():
        return None
    idx = np.clip((np.arange(N) - 59) // 60, 0, 374)
    iv = ivm[idx]
    with np.errstate(all="ignore"):
        return FL.b76(fw, float(K), D["T"], np.maximum(iv, 0.01), call)


def _price_zoh(D, K, side, mode):
    if mode == "realiv":
        s = realiv_zoh(D, K, side)
        return (s, "realiv_zoh") if s is not None else (None, None)
    return arena.model_series(D, K, side), "model"


def run_zoh(ctx, sig):
    old = arena._price
    arena._price = _price_zoh
    try:
        return arena.run_day(ctx, sig)
    finally:
        arena._price = old


def dayseed(seed, day):
    return np.random.default_rng([seed, int(day.replace("-", ""))])


def null_match(ctx, sides, seed, runner=arena.run_day, tries=60):
    n = len(sides)
    if not n:
        return [], 0
    rng = dayseed(seed, ctx["day"])
    best = []
    for att in range(tries):
        secs = np.sort(rng.integers(ACT0, ACT1 + 1, n))
        tr = runner(ctx, [(int(s), sd, "null") for s, sd in zip(secs, sides)])
        if len(tr) > len(best):
            best = tr
        if len(tr) == n:
            return tr, att + 1
    return best, tries


def null_seq(ctx, sides, seed):
    rng = dayseed(seed + 1000, ctx["day"])
    out = []; free = ACT0
    for sd in sides:
        if free > ACT1:
            break
        s = int(rng.integers(free, ACT1 + 1))
        tr = arena.run_day(ctx, [(s, sd, "null")])
        if tr:
            out += tr
            free = tr[0]["i_out"] + 60
    return out


ST = {"d30": [], "d120": [], "zoh_idea": []}
for s in SEEDS:
    ST[f"nullA_{s}"] = []; ST[f"nullAseq_{s}"] = []; ST[f"zoh_nullA_{s}"] = []
INFO = dict(signals=0, sig_days=0, idea_days=0, tries=[])


def wrapped(ctx):
    sig = gen(ctx) or []
    d = ctx["day"]; sp = SPLIT_OF.get(d)
    if not sig:
        return sig
    INFO["signals"] += len(sig); INFO["sig_days"] += 1
    tr = arena.run_day(ctx, sig)
    def put(k, L):
        for t in L:
            t["split"] = sp
        ST[k] += L
    put("d30", arena.run_day(ctx, [(int(x[0]) + 30,) + tuple(x[1:]) for x in sig]))
    put("d120", arena.run_day(ctx, [(int(x[0]) + 120,) + tuple(x[1:]) for x in sig]))
    put("zoh_idea", run_zoh(ctx, sig))
    if tr:
        INFO["idea_days"] += 1
        sides = [t["side"] for t in sorted(tr, key=lambda t: t["i_in"])]
        for s in SEEDS:
            L, k = null_match(ctx, sides, s); INFO["tries"].append(k); put(f"nullA_{s}", L)
            put(f"nullAseq_{s}", null_seq(ctx, sides, s))
            L, _ = null_match(ctx, sides, s, runner=run_zoh); put(f"zoh_nullA_{s}", L)
    return sig


C = arena.champion_trades()


def rows_of(T, name):
    """the rows arena.evaluate builds, from already-collected trades (normal and expiry days)."""
    rows = []
    if not len(T):
        T = pd.DataFrame(columns=["split", "day", "ret", "i_in", "i_out"])
    for sp in SPL:
        days = arena.sessions(sp)
        Ts = T[T.split == sp] if len(T) else T
        for typ in ("normal", "expiry"):
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = Ts[Ts.day.isin(dd)] if len(Ts) else Ts
            r = dict(idea=name, split=sp, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            rows.append(r)
    return rows


def main():
    t0 = time.time()
    R = arena.evaluate(wrapped, name="orb_late", splits=SPL, save=os.path.join(HERE, "tr_idea.parquet"))
    R.to_csv(os.path.join(HERE, "res_evaluate.csv"), index=False)
    arena.report(R)
    print("pass 1", round(time.time() - t0), "s", {k: v for k, v in INFO.items() if k != "tries"},
          "count-match tries: mean", round(float(np.mean(INFO["tries"])), 2), "max", int(np.max(INFO["tries"])), flush=True)
    TI = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet"))
    # pass 2: null B (global side permutation), days with idea trades only
    t1 = time.time()
    TI = TI.sort_values(["day", "i_in"]).reset_index(drop=True)
    for s in SEEDS:
        ST[f"nullB_{s}"] = []
    perm = {s: np.random.default_rng(s).permutation(TI.side.to_numpy()) for s in SEEDS}
    for d, g in TI.groupby("day", sort=True):
        ctx = arena.context(d)
        for s in SEEDS:
            sides = list(perm[s][g.index.to_numpy()])
            L, _ = null_match(ctx, sides, s + 5000)
            for t in L:
                t["split"] = SPLIT_OF[d]
            ST[f"nullB_{s}"] += L
    print("pass 2", round(time.time() - t1), "s", flush=True)
    allrows = rows_of(TI, "idea")
    for k, L in ST.items():
        T = pd.DataFrame(L)
        T.to_parquet(os.path.join(HERE, f"tr_{k}.parquet")) if len(T) else None
        allrows += rows_of(T, k)
    RR = pd.DataFrame(allrows)
    RR.to_csv(os.path.join(HERE, "res_all.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 500):
        print(RR[RR.days == "normal"][["idea", "split", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]].to_string(index=False))
    json.dump(dict(secs=round(time.time() - t0), info={k: v for k, v in INFO.items() if k != "tries"},
                   tries_mean=float(np.mean(INFO["tries"])), tries_max=int(np.max(INFO["tries"]))),
              open(os.path.join(HERE, "v1_info.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
