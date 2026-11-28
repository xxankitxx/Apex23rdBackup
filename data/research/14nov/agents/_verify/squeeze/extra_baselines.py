"""extra skeptic baselines (normal days, same exits as xfade, same harness run_day):
  B1 dayx_fade : fade EVERY first poke 2 points through the day's high (low) so far, one per side per 5 minutes,
                 no box at all (does the box machinery add anything over 'fade new day extremes'?)
  B2 xfade_with: the idea's own signals with the side flipped (buy WITH the break)
Writes only into this folder."""
import sys, os, pickle, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\squeeze"
GEN = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
arena._minute_feats = lambda day: None
g = arena.load_gen(GEN)
EX = {"sl": 0.10, "trail": 25.0, "hold": 1200}


def dayx(ctx):
    fs = ctx["D"]["fs"]
    dhi = pd.Series(fs).cummax().shift(1).to_numpy(); dlo = pd.Series(fs).cummin().shift(1).to_numpy()
    out = []
    for sg, side in ((1, "PE"), (-1, "CE")):
        ref = dhi if sg > 0 else dlo
        last = -10 ** 9; armed = True
        for i in range(300, len(fs)):
            f = fs[i]; r = ref[i]
            if f != f or r != r:
                continue
            x = sg * (f - r)
            if x >= 2.0 and armed and i - last >= 300:
                out.append((i, side, "dx", dict(EX))); last = i; armed = False
            elif x < 0:
                armed = True
    return sorted(out)


def dd_normal(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


T = {"B1": [], "B2": []}
t0 = time.time()
DD = {sp: dd_normal(sp) for sp in ("found", "judged", "window")}
for sp in ("found", "judged", "window"):
    for d in DD[sp]:
        ctx = arena.context(d)
        if ctx is None or ctx["D"]["dte0"]:
            continue
        T["B1"] += arena.run_day(ctx, dayx(ctx))
        s = g(ctx) or []
        T["B2"] += arena.run_day(ctx, [(x[0], "CE" if x[1] == "PE" else "PE", x[2], x[3]) for x in s])
    print(sp, "done", round(time.time() - t0), flush=True)
rows = []
for k, v in T.items():
    for sp in ("found", "judged", "window"):
        s = arena.stats(pd.DataFrame(v), DD[sp])
        rows.append(dict(base=k, split=sp, **{c: s.get(c) for c in ("trades", "per_day", "winners", "per_trade", "day_sum", "t")}))
R = pd.DataFrame(rows); print(R.to_string(index=False))
R.to_csv(os.path.join(OUT, "extra_baselines.csv"), index=False)
pickle.dump(T, open(os.path.join(OUT, "extra_baselines.pkl"), "wb"))
