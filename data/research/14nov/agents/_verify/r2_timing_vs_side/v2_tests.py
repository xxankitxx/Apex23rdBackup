"""skeptic tests for gen_champ_fade60, one pass over the sessions (each context loaded once):
  idea        the generator as is (sanity: must equal the arena.evaluate trades of v1)
  d30 / d120  every signal executed 30 s / 120 s later (side decided at the original second)
  nullA_s     random entry seconds inside the idea's active hours (per day type, from v1's trades), the SAME number
              of trades each day and the same sides (the idea's own sides that day, shuffled), 5 fixed seeds
  nullB_s     the idea's own seconds (the champion's signals), a fair coin for the side, 5 fixed seeds
Pricing exactly as arena.run_day (it is called for every final trade list)."""
import os, sys, time
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_timing_vs_side\gen_champ_fade60.py"
CH = r"D:\ApexOptions\data\research\14nov\work\gen_champion.py"
SEEDS = [11, 23, 37, 51, 79]
SPLITS = ("found", "judged", "window")
g = arena.load_gen(GEN)
gch = arena.load_gen(CH)
IT = pd.read_parquet(os.path.join(HERE, "idea_trades.parquet"))
IT["sig"] = IT.i_in - 1
IT["typ"] = np.where(IT.dte == 0, "expiry", "normal")
HOURS = {t: (int(IT[IT.typ == t].sig.min()), int(IT[IT.typ == t].sig.max())) for t in ("normal", "expiry")}
print("active hours (signal seconds)", HOURS, flush=True)

# per-day price cache (arena.run_day prices each (K, side) per call; the same series every time)
_orig_price = arena._price
_PC = {}
def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]
arena._price = _cached


def one_trade(ctx, i, side):
    t = arena.run_day(ctx, [(i, side, "x")])
    return t[0] if t else None


def null_same_count(ctx, n, sides, a, b, rng, cool):
    """n non-overlapping trades at uniform random seconds in [a, b] (as run_day would take them), sides shuffled."""
    sides = list(sides); rng.shuffle(sides)
    acc = []          # (sig, i_out)
    tries = 0
    k = 0
    while k < n and tries < 4000:
        tries += 1
        s = int(rng.integers(a, b + 1))
        t = one_trade(ctx, s, sides[k])
        if t is None:
            continue
        ok = all(s >= o + cool or q >= t["i_out"] + cool for q, o in acc)
        if ok:
            acc.append((s, t["i_out"])); k += 1
    sig = [(s, sides[j], "nullA") for j, (s, _) in enumerate(acc)]
    return sig


variants = ["idea", "d30", "d120"] + [f"nullA_{s}" for s in SEEDS] + [f"nullB_{s}" for s in SEEDS]
TR = {v: [] for v in variants}
short = []
t0 = time.time()
for sp in SPLITS:
    days = arena.sessions(sp)
    for n_, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _PC.clear()
        sig = g(ctx) or []
        TR["idea"] += arena.run_day(ctx, sig)
        TR["d30"] += arena.run_day(ctx, [(int(s[0]) + 30, s[1], s[2]) for s in sig])
        TR["d120"] += arena.run_day(ctx, [(int(s[0]) + 120, s[1], s[2]) for s in sig])
        it = IT[IT.day == d]
        a, b = HOURS[typ]
        cool = int((arena.EXP if ctx["D"]["dte0"] else arena.NORM)["cool"])
        dn = int(d.replace("-", ""))
        for sd in SEEDS:
            rng = np.random.default_rng([sd, dn])
            if len(it):
                sa = null_same_count(ctx, len(it), it.side.tolist(), a, b, rng, cool)
                if len(sa) < len(it):
                    short.append((d, sd, len(it), len(sa)))
                TA = arena.run_day(ctx, sa)
                if len(TA) != len(sa):
                    short.append((d, sd, "runday", len(sa), len(TA)))
                TR[f"nullA_{sd}"] += TA
            ch = gch(ctx) or []
            rngb = np.random.default_rng([sd + 1000, dn])
            TR[f"nullB_{sd}"] += arena.run_day(ctx, [(int(s[0]), "CE" if rngb.random() < 0.5 else "PE", "coin") for s in ch])
        if n_ % 20 == 0:
            print(f"  {sp} {n_}/{len(days)} {d} {round(time.time() - t0)}s", flush=True)

rows = []
for v in variants:
    T = pd.DataFrame(TR[v])
    T.to_parquet(os.path.join(HERE, f"v2_{v}.parquet"))
    for sp in SPLITS:
        days = arena.sessions(sp)
        for typ in ("normal", "expiry"):
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = T[T.day.isin(dd)] if len(T) else T
            rows.append(dict(variant=v, split=sp, days=typ, **arena.stats(Tt, dd)))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "v2_tests.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 200):
    print(R[["variant", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t"]].to_string(index=False))
print("short null days:", len(short), short[:20])
print("done", round(time.time() - t0), flush=True)
