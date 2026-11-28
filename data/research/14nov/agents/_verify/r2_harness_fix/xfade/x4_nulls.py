"""Outcome-unbiased nulls for xfade. The count-matched null A of x1 re-draws until all n trades fit one-at-a-time; with
20-minute holds that selects draws whose trades ended early (stop / trail losers), so it is biased low (x1: tries mean
6.96). Here (idea days only, the idea's own per-day count and chronological sides, the idea's exits):
  nullS  spaced: n entry seconds uniform over 09:20-15:00 subject ONLY to a time gap >= hold + 63 s (exact uniform
         draw over the feasible set; rejection on times, never on outcomes), then arena.run_day (all n always fit)
  nullI  independent: n uniform entry seconds, each trade priced and exited standalone (no one-position rule)
  nullIT independent, time-of-day matched (the idea's own entry seconds pooled, +-600 s jitter)
  coin   the idea's OWN entry seconds, a fair coin for the side, standalone (does the fade direction add anything
         beyond buying an option at a break moment?)
  allsig / allflip: every raw idea signal standalone, as signalled and side-flipped
Standalone trades use exactly arena.run_day's per-signal code (strike pick, pricing, exit ladder) minus the "free" rule.
Seeds 11, 23, 37, 41, 53. Single process. Writes only into this folder."""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
_orig_mf = arena._minute_feats
arena._minute_feats = lambda day: _orig_mf(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py")
EXITS = dict(gen.__globals__["EXITS"])
SEEDS = [11, 23, 37, 41, 53]
ACT0, ACT1 = 300, 345 * 60
N = FL.N
GAP = int(EXITS["hold"]) + 63
SPLIT_OF = {d: sp for sp in ("found", "judged", "window") for d in arena.sessions(sp)}


def standalone(ctx, cache, i, side, tag):
    """arena.run_day's per-signal body without the one-position rule."""
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    if mode is None:
        return None
    base = arena.EXP if D["dte0"] else arena.NORM
    P = dict(base, **EXITS); P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
    if i < base["t0"] or i > base["t1"]:
        return None
    K = arena.pick_strike(D, i, side, P["dt"])
    if K is None:
        return None
    key = (K, side)
    if key not in cache:
        px, how = arena._price(D, K, side, mode)
        if px is None:
            cache[key] = None
        else:
            o = np.full((N, 1, 2, 2), np.nan, np.float32)
            c = 0 if side == "CE" else 1
            o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
            Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
            cache[key] = (Dm, how)
    if cache[key] is None:
        return None
    Dm, how = cache[key]
    t = FL.exit_ladder(Dm, i, side, 0, P, None)
    if t is None:
        return None
    t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60, split=SPLIT_OF.get(ctx["day"]))
    return t


def spaced(rng, n):
    span = (ACT1 - ACT0) - (n - 1) * GAP
    g = GAP
    if span < 0:
        g = (ACT1 - ACT0) // max(n, 1); span = (ACT1 - ACT0) - (n - 1) * g
    u = np.sort(rng.integers(0, span + 1, n))
    return ACT0 + u + g * np.arange(n)


def main():
    t0 = time.time()
    TI = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet")).sort_values(["day", "i_in"]).reset_index(drop=True)
    pool_secs = (TI.i_in.to_numpy() - 1).astype(int)
    ST = {k: [] for k in ["allsig", "allflip"] + [f"{f}_{s}" for f in ("nullS", "nullI", "nullIT", "coin") for s in SEEDS]}
    lost = {f"nullS_{s}": 0 for s in SEEDS}
    for nd, (d, g) in enumerate(TI.groupby("day", sort=True)):
        ctx = arena.context(d)
        cache = {}
        n = len(g); sides = list(g.side); secs = (g.i_in.to_numpy() - 1).astype(int)
        sig = gen(ctx) or []
        for s in sig:
            t = standalone(ctx, cache, int(s[0]), s[1], s[2]); ST["allsig"] += [t] if t else []
            t = standalone(ctx, cache, int(s[0]), "CE" if s[1] == "PE" else "PE", s[2]); ST["allflip"] += [t] if t else []
        dnum = int(d.replace("-", ""))
        for sd in SEEDS:
            rng = np.random.default_rng([sd, dnum, 1])
            ss = spaced(rng, n)
            tr = arena.run_day(ctx, [(int(x), y, "nullS", dict(EXITS)) for x, y in zip(ss, sides)])
            for t in tr:
                t["split"] = SPLIT_OF.get(d)
            lost[f"nullS_{sd}"] += n - len(tr)
            ST[f"nullS_{sd}"] += tr
            rng = np.random.default_rng([sd, dnum, 2])
            for x, y in zip(np.sort(rng.integers(ACT0, ACT1 + 1, n)), sides):
                t = standalone(ctx, cache, int(x), y, "nullI"); ST[f"nullI_{sd}"] += [t] if t else []
            rng = np.random.default_rng([sd, dnum, 3])
            xs = np.sort(np.clip(rng.choice(pool_secs, n) + rng.integers(-600, 601, n), ACT0, ACT1))
            for x, y in zip(xs, sides):
                t = standalone(ctx, cache, int(x), y, "nullIT"); ST[f"nullIT_{sd}"] += [t] if t else []
            rng = np.random.default_rng([sd, dnum, 4])
            for x in secs:
                y = "CE" if rng.random() < 0.5 else "PE"
                t = standalone(ctx, cache, int(x), y, "coin"); ST[f"coin_{sd}"] += [t] if t else []
        if (nd + 1) % 20 == 0:
            print("  day", nd + 1, d, round(time.time() - t0), "s", flush=True)
    rows = []
    for k, L in ST.items():
        T = pd.DataFrame(L)
        T.to_parquet(os.path.join(HERE, f"tr4_{k}.parquet"))
        for sp in ("found", "judged", "window"):
            days = [x for x in arena.sessions(sp) if not arena.is_expiry(x) and x in lab1s.meta() and (x in arena.REC or os.path.exists(arena._fut_path(x)))]
            r = dict(name=k, split=sp, **arena.stats(T[T.split == sp], days))
            rows.append(r)
    for sp in ("found", "judged", "window"):
        days = [x for x in arena.sessions(sp) if not arena.is_expiry(x) and x in lab1s.meta() and (x in arena.REC or os.path.exists(arena._fut_path(x)))]
        rows.append(dict(name="idea", split=sp, **arena.stats(TI[TI.split == sp], days)))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, "res4_nulls.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        print(R[["name", "split", "trades", "per_day", "winners", "per_trade", "day_sum", "t"]].to_string(index=False))
    print("nullS lost trades", lost, "secs", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
