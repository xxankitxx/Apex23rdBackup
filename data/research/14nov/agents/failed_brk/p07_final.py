"""failed_brk 07: the three finalists, fixed on FOUND, scored ONCE on found (strict-machine check of the cache),
judged and window in one pass over the sessions through the arena's own context / run_day / stats / pool (pricing
memoised per day across the three), every finalist recorded with arena.record. Never the holdout."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

SPL = ("found", "judged", "window")
G = {n: arena.load_gen(os.path.join(HERE, f"gen_{n}.py")) for n in ("fb_book", "fb_or15slow", "fb_more")}
_orig = arena._price; _pc = {}


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached
TR = {(n, s): [] for n in G for s in SPL}
t0 = time.time()
for s in SPL:
    for j, d in enumerate(arena.sessions(s)):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _pc.clear()
        for n, g in G.items():
            TR[(n, s)] += arena.run_day(ctx, g(ctx) or [])
        if j % 25 == 0:
            print(s, j, d, f"{time.time() - t0:.0f} s", flush=True)
C = arena.champion_trades()
out = []
for n in G:
    R = []
    for s in SPL:
        T = pd.DataFrame(TR[(n, s)])
        if len(T):
            T.assign(split=s).to_parquet(os.path.join(HERE, f"trades_{n}_{s}.parquet"))
        days = arena.sessions(s)
        for typ in ("normal", "expiry"):
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=n, split=s, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            R.append(r)
    R = pd.DataFrame(R)
    arena.record("failed_brk", "FINAL_" + n, R, note="finalist, fixed on found; found/judged/window once")
    out.append(R)
A = pd.concat(out, ignore_index=True)
A.to_csv(os.path.join(HERE, "final.csv"), index=False)
arena.report(A)
print(f"{time.time() - t0:.0f} s")
