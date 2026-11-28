"""S6: the finalists, ONCE, on found (already tuned there), judged and window, through arena.run_day (what
arena.evaluate runs) and arena.stats on evaluate's day lists; plus, for the lead finalist, +30 / +120 s delays and a
random null at the same trade count, sides and exits per day (entry seconds uniform in the day type's window, 5 seeds).
has_wx frozen at the start (the history download is still running). Every variant recorded."""
import os, sys, time, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s, rp_lib as L, sim

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
OKWX = {os.path.basename(p)[:10] for p in glob.glob(os.path.join(arena.WX, "*.parquet")) if os.path.getmtime(p) <= T0}
OKWX |= {os.path.basename(p)[:10] for p in glob.glob(os.path.join(arena.WX2, "*.parquet")) if os.path.getmtime(p) <= T0}
arena.has_wx = lambda day: day in OKWX
orig = arena._price; PC = {}


def cached(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in PC:
        PC[key] = orig(D, K, side, mode)
    return PC[key]


arena._price = cached
FIN = {n: arena.load_gen(os.path.join(HERE, f"gen_rp_{n}.py")) for n in ("spec", "w60", "switch05")}
LEAD = "switch05"
SEEDS = (11, 23, 37, 41, 53)
splits = sys.argv[1:] or ["found", "judged", "window"]
allT = []


def null(ctx, T, cand, rng):
    D = ctx["D"]; base = arena.EXP if D["dte0"] else arena.NORM
    exf = {}
    for (i, side, tag, ex, fam) in cand:
        exf.setdefault(fam, ex)
    pairs = [(r["side"], exf.get(r["tag"], {})) for r in T]
    n = len(pairs); best = []
    if not n:
        return []
    for _ in range(25):
        ts = np.sort(rng.integers(base["t0"], base["t1"], n))
        order = rng.permutation(n)
        sig = [(int(t), pairs[k][0], "null", pairs[k][1]) if pairs[k][1] else (int(t), pairs[k][0], "null") for t, k in zip(ts, order)]
        got = arena.run_day(ctx, sig)
        if len(got) > len(best):
            best = got
        if len(best) >= n:
            break
    return best


for sp in splits:
    t1 = time.time(); nd = 0
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        PC.clear(); nd += 1
        cand = L.candidates(ctx)
        res = {"champ_inpass": arena.run_day(ctx, [(i, side, "champ") for (i, side, tag, ex, fam) in cand if fam == "champ"])}
        for n, g in FIN.items():
            sig = g(ctx, cand)
            res[n] = arena.run_day(ctx, sig)
            if n == LEAD:
                for dl in (30, 120):
                    res[f"{n}_delay{dl}"] = arena.run_day(ctx, [(s[0] + dl,) + tuple(s[1:]) for s in sig])
        for sd in SEEDS:
            rng = np.random.default_rng(sd * 100003 + int(d.replace("-", "")) % 99991)
            res[f"{LEAD}_null{sd}"] = null(ctx, res[LEAD], cand, rng)
        for v, T in res.items():
            for t in T:
                allT.append(dict(t, variant=v, split=sp))
        if nd % 10 == 0:
            print(sp, nd, d, f"{time.time() - t1:.0f}s", flush=True)
    print(sp, "days", nd, f"{time.time() - t1:.0f}s", flush=True)
A = pd.DataFrame(allT)
A.to_parquet(os.path.join(HERE, "s6_trades_" + "_".join(splits) + ".parquet"))
CHC = arena.champion_trades()
CHI = A[A.variant == "champ_inpass"]
rows = []
for v, g in A.groupby("variant"):
    for sp in splits:
        days = arena.sessions(sp)
        Tv = g[g.split == sp]
        for typ in ("normal", "expiry", "both"):
            dd = [x for x in days if x in lab1s.meta() and (typ == "both" or arena.is_expiry(x) == (typ == "expiry"))
                  and (not arena.is_expiry(x) or arena.has_wx(x)) and (x in arena.REC or os.path.exists(arena._fut_path(x)))]
            CH = CHI[CHI.split == sp] if len(CHI) else CHC          # the champion priced in this same pass (same has_wx snapshot)
            s = arena.stats(Tv[Tv.day.isin(dd)], dd); cs = arena.stats(CH[CH.day.isin(dd)], dd)
            cc = arena.stats(CHC[CHC.day.isin(dd)], dd)
            rows.append(dict(idea=v, split=sp, days=typ, **s, champ_trades=cs.get("trades", 0), champ_per_day=cs.get("per_day"),
                             champ_day_sum=cs.get("day_sum", 0), champ_t=cs.get("t"), champ_winners=cs.get("winners"),
                             gain_vs_champ=round(s.get("day_sum", 0) - cs.get("day_sum", 0), 1), champ_cache_trades=cc.get("trades", 0),
                             champ_cache_day_sum=cc.get("day_sum", 0)))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "s6_res_" + "_".join(splits) + ".csv"), index=False)
for v, g in R.groupby("idea"):
    arena.record("r2_regime_pool", "FINAL " + v, g, "s6_final: run_day on evaluate's day lists, has_wx frozen at start; complete account vs champion alone")
sim.show(R.sort_values(["idea", "split", "days"]))
print("total", f"{time.time() - T0:.0f}s")
