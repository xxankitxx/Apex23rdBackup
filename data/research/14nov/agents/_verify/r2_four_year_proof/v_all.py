"""skeptic check of r2_four_year_proof orbfade (normal days, default ladder): one pass over found/judged/window,
the idea, its 30-s and 120-s delayed copies and three random nulls (5 seeds each), priced by arena.run_day exactly as
arena.evaluate does (same day filters, same stats, same champion pooling). Read-only outside this folder."""
import os, sys, json, time, zlib
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_four_year_proof\gen_orbfade.py"
CLAIM_T = r"D:\ApexOptions\data\research\14nov\agents\r2_four_year_proof\final_trades_orbfade.parquet"
SPLITS = ("found", "judged", "window")
SEEDS = [11, 23, 37, 41, 53]
T_LO, T_HI = 900, 325 * 60          # the generator's own scan range (09:30:00 .. 14:39:59)

gen = arena.load_gen(GEN)
CT = pd.read_parquet(CLAIM_T)
EMP = (CT.i_in - 1).to_numpy()      # the idea's own decision seconds (the empirical "active hours")
PCE = {sp: float((CT[CT.split == sp].side == "CE").mean()) for sp in SPLITS}
print("p_CE by split (claim file):", PCE, " signal-time pct 5/50/95:", np.percentile(EMP, [5, 50, 95]), flush=True)


def rng_for(day, seed, salt):
    return np.random.default_rng([seed, zlib.crc32((day + salt).encode())])


VARS = ["idea", "d30", "d120"] + [f"{k}_{s}" for k in ("nemp", "nsame", "nuni") for s in SEEDS]
OUT = {v: [] for v in VARS}
EXPT = []
SIGS = []
t0 = time.time()
k = 0
for sp in SPLITS:
    for d in arena.sessions(sp):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        sig = gen(ctx) or []
        if typ == "expiry":            # information only: the claim is normal days
            for t in arena.run_day(ctx, sig):
                EXPT.append(dict(t, split=sp))
            continue
        for s in sig:
            SIGS.append(dict(day=d, split=sp, i=int(s[0]), side=s[1]))
        runs = {"idea": sig,
                "d30": [(s[0] + 30, s[1], s[2]) for s in sig],
                "d120": [(s[0] + 120, s[1], s[2]) for s in sig]}
        for seed in SEEDS:
            r1, r2, r3 = rng_for(d, seed, "emp"), rng_for(d, seed, "same"), rng_for(d, seed, "uni")
            runs[f"nemp_{seed}"] = [(int(r1.choice(EMP)), "CE" if r1.random() < PCE[sp] else "PE", "nemp") for s in sig]
            runs[f"nsame_{seed}"] = [(int(r2.choice(EMP)), s[1], "nsame") for s in sig]
            runs[f"nuni_{seed}"] = [(int(r3.integers(T_LO, T_HI)), "CE" if r3.random() < PCE[sp] else "PE", "nuni") for s in sig]
        for v, sg in runs.items():
            for t in arena.run_day(ctx, sg):
                OUT[v].append(dict(t, split=sp))
        k += 1
        if k % 20 == 0:
            print(f"{k} normal sessions  {time.time() - t0:.0f}s", flush=True)

print(f"pass done: {k} normal sessions, {time.time() - t0:.0f}s", flush=True)
for v in VARS:
    pd.DataFrame(OUT[v]).to_parquet(os.path.join(HERE, f"t_{v}.parquet"))
pd.DataFrame(SIGS).to_parquet(os.path.join(HERE, "signals.parquet"))
pd.DataFrame(EXPT).to_parquet(os.path.join(HERE, "t_idea_expiry.parquet"))

# ── stats exactly as arena.evaluate ────────────────────────────────────────────────────────────────────────────────
C = arena.champion_trades()


def ddays(sp, typ="normal"):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


rows = []
for v in VARS:
    T = pd.DataFrame(OUT[v])
    for sp in SPLITS:
        dd = ddays(sp)
        Tt = T[(T.split == sp) & T.day.isin(dd)] if len(T) else T
        r = dict(var=v, split=sp, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "v_stats.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 200):
    print(R[["var", "split", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]].to_string(index=False))
if len(EXPT):
    E = pd.DataFrame(EXPT)
    for sp in SPLITS:
        dd = ddays(sp, "expiry")
        print("expiry (info only)", sp, arena.stats(E[(E.split == sp) & E.day.isin(dd)], dd), flush=True)
print("done", flush=True)
