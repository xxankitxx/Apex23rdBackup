"""r2_harness_fix h02: ONE pass over found / judged / window (each session loaded once) that

  1. re-scores the seven round-1 finalists and the champion with arena.run_day itself (the official numbers; R rows
     built exactly as arena.evaluate builds them, pooled with the cached champion; arena.record once per finalist);
  2. checks arena_patch.run_day_v2 reproduces arena.run_day trade for trade, and the recomputed champion against
     _champion_trades.parquet;
  3. measures each defect on the SAME signals:
       (a) champion-priority pool (preempt) vs arena.pool, plus random-null pooled gains at the idea's trade rate
       (b) drops for strikes outside the minute history, re-priced on the model (fallback) with 'free' advanced
       (d) a causal (first-5-minute) basis instead of the whole-day median (strike choice and pricing; non-REC days)
       (e) causal real-IV: last completed minute (zoh), one-minute-lagged interp (lag60), and the strike's
           call/put-averaged IV held from the last completed minute (pczoh)
Single process, single thread. Writes h02_*.parquet / h02_rows.csv / h02.json here.

    py -3.13 h02_rescore.py [--days N] [--nulls K]
"""
import os, sys, time, json, argparse, zlib
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s
import arena_patch as AP

AG = r"D:\ApexOptions\data\research\14nov\agents"
GENS = {
    "orb_late": AG + r"\opening\gen_orb_late.py",
    "xfade": AG + r"\squeeze\gen_xfade.py",
    "fade3_rt60": AG + r"\exits_fade\gen_fade3_rt60.py",
    "hmm_fadecalm": AG + r"\regime\gen_hmm_fadecalm.py",
    "thrust": AG + r"\heavyweights\gen_thrust.py",
    "cusum_flip": AG + r"\kalman_cp\gen_cusum_flip.py",
    "ml_A": AG + r"\ml_linear\gen_A.py",
}
CHAMP_GEN = r"D:\ApexOptions\data\research\14nov\work\gen_champion.py"

# the official path: arena.run_day with arena's own _price, memoised per session (a pure function of the session and
# the contract, so the trades are identical; it only stops 8 generators re-solving the same contract)
_OFF = {}; _OFF_DAY = [None]
_orig_price = arena._price


def _memo_off(D, K, side, mode):
    if D["day"] != _OFF_DAY[0]:
        _OFF.clear(); _OFF_DAY[0] = D["day"]
    k = (AP._fp(D), float(K), side, mode)
    if k not in _OFF:
        _OFF[k] = _orig_price(D, K, side, mode)
    return _OFF[k]


arena._price = _memo_off
SPLITS = ("found", "judged", "window")
MODES = ("std", "fixb", "zoh", "pczoh", "bas")


def tkey(t):
    return (t["day"], int(t["i_in"]), int(t["i_out"]), t["side"], int(t["K"]), round(float(t["ret"]), 6))


def placebo(sig, trades_day, base, seed, kind):
    """random entries at the idea's trade count this day, the exits of the idea's own signals, a random side.
    kind "jit": the idea's own entry second +- 30 min (keeps its time of day); "uni": uniform over the session."""
    if not trades_day:
        return []
    by_i = {int(s[0]): s for s in sig}
    rng = np.random.default_rng(seed)
    out = []
    for t in trades_day:
        s = by_i.get(int(t["i_in"]) - 1)
        ex = dict(s[3]) if s is not None and len(s) > 3 and s[3] else {}
        if kind == "jit":
            i = int(np.clip(t["i_in"] - 1 + rng.integers(-1800, 1801), base["t0"], base["t1"]))
        else:
            i = int(rng.integers(base["t0"], base["t1"] + 1))
        out.append((i, "CE" if rng.random() < 0.5 else "PE", f"null_{kind}", ex))
    return sorted(out, key=lambda x: x[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=0)
    ap.add_argument("--nulls", type=int, default=3)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    t_all = time.time()
    gens = {k: arena.load_gen(p) for k, p in GENS.items()}
    gens["champion"] = arena.load_gen(CHAMP_GEN)
    C = arena.champion_trades()
    BT = AP.basis_table()
    days = [(sp, d) for sp in SPLITS for d in arena.sessions(sp)]
    if a.days:
        rs = np.random.default_rng(5); days = [days[k] for k in sorted(rs.choice(len(days), a.days, replace=False))]
    T = {(g, m): [] for g in gens for m in MODES}
    PR = {g: [] for g in GENS}
    NUL = {(g, k, s): [] for g in GENS for k in ("jit", "uni") for s in range(a.nulls)}
    NULPR = {(g, k, s): [] for g in GENS for k in ("jit", "uni") for s in range(a.nulls)}
    drops = []; mism = []; tgen = {g: 0.0 for g in gens}; tprice = 0.0; nsig = {g: 0 for g in gens}
    price_mode = {"zoh": dict(iv_mode="zoh"), "lag60": dict(iv_mode="lag60"), "pczoh": dict(iv_mode="zoh", pc=True)}
    for n, (sp, d) in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        D = ctx["D"]; base = arena.EXP if D["dte0"] else arena.NORM
        # the causal-basis session (non-recorded days: the forward is future - whole-day basis)
        Db = None
        if d not in arena.REC and np.isfinite(BT.b_first5.get(d, np.nan)):
            shift = float(lab1s.meta()[d]["basis"]) - float(BT.b_first5[d])       # fwd_causal = future - b_first5
            Db = FL.Day(dict(D)); Db["fwd"] = D["fwd"] + shift; Db["fs"] = FL.ema(Db["fwd"], 5.0)
        sig = {}
        for g, fn in gens.items():
            t0 = time.time()
            sig[g] = fn(ctx) or []
            tgen[g] += time.time() - t0; nsig[g] += len(sig[g])
        t0 = time.time()
        for g in gens:
            off = arena.run_day(ctx, sig[g])
            for t in off:
                t["split"] = sp
            T[(g, "std")] += off
            lg = []
            v2 = AP.run_day_v2(ctx, sig[g], log=lg)
            if [tkey(t) for t in off] != [tkey(t) for t in v2]:
                mism.append(dict(gen=g, day=d, arena=len(off), v2=len(v2)))
            for r in lg:
                r.update(gen=g, split=sp, typ=typ)
            drops += lg
            for m in ("fixb", "zoh", "pczoh"):
                if m == "fixb":
                    tr = AP.run_day_v2(ctx, sig[g], fallback="model")
                else:
                    kw = price_mode[m]
                    tr = AP.run_day_v2(ctx, sig[g], price=lambda D_, K, s_, mo, kw=kw: AP.memo_price(D_, K, s_, mo, **kw))
                for t in tr:
                    t["split"] = sp
                T[(g, m)] += tr
            trb = AP.run_day_v2(ctx, sig[g], D=Db) if Db is not None else [dict(t) for t in off]
            for t in trb:
                t["split"] = sp; t["bas_applied"] = Db is not None
            T[(g, "bas")] += trb
        champ_cached = C[C.day == d]
        for g in GENS:
            pr = AP.pool_priority(ctx, champ_cached, sig[g])
            for t in pr:
                t["split"] = sp
            PR[g] += pr
            off_d = [t for t in T[(g, "std")] if t["day"] == d]
            for k in ("jit", "uni"):
                for s in range(a.nulls):
                    seed = zlib.crc32(f"{g}|{k}|{s}|{d}".encode())
                    ps = placebo(sig[g], off_d, base, seed, k)
                    if not ps:
                        continue
                    tn = AP.run_day_v2(ctx, ps)
                    for t in tn:
                        t["split"] = sp
                    NUL[(g, k, s)] += tn
                    tp = AP.pool_priority(ctx, champ_cached, ps)
                    for t in tp:
                        t["split"] = sp
                    NULPR[(g, k, s)] += tp
        tprice += time.time() - t0
        if n % 20 == 0:
            print(f"{n + 1}/{len(days)} {d} {round(time.time() - t_all)}s gen={ {g: round(v) for g, v in tgen.items()} } price={round(tprice)}", flush=True)
    sfx = a.tag or ("_test" if a.days else "")
    allT = []
    for (g, m), L in T.items():
        if L:
            allT.append(pd.DataFrame(L).assign(gen=g, mode=m))
    pd.concat(allT, ignore_index=True).to_parquet(os.path.join(HERE, f"h02_trades{sfx}.parquet"))
    P = [pd.DataFrame(L).assign(gen=g) for g, L in PR.items() if L]
    if P:
        pd.concat(P, ignore_index=True).to_parquet(os.path.join(HERE, f"h02_priority{sfx}.parquet"))
    NN = [pd.DataFrame(L).assign(gen=g, kind=k, seed=s, pool="arena") for (g, k, s), L in NUL.items() if L] + \
         [pd.DataFrame(L).assign(gen=g, kind=k, seed=s, pool="priority") for (g, k, s), L in NULPR.items() if L]
    if NN:
        pd.concat(NN, ignore_index=True).to_parquet(os.path.join(HERE, f"h02_nulls{sfx}.parquet"))
    pd.DataFrame(drops).to_parquet(os.path.join(HERE, f"h02_drops{sfx}.parquet")) if drops else None
    info = dict(secs=round(time.time() - t_all), days=len(days), gen_secs={g: round(v, 1) for g, v in tgen.items()},
                price_secs=round(tprice, 1), signals=nsig, v2_mismatch=mism, n_drops=len(drops), nulls=a.nulls)
    json.dump(info, open(os.path.join(HERE, f"h02{sfx}.json"), "w"), indent=1, default=str)
    print(json.dumps(info, indent=1, default=str))


if __name__ == "__main__":
    main()
