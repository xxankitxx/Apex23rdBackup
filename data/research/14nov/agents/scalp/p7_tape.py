"""scalp p7: PRICING CHECK on the recorded sessions (the tape = real per-second option bid / ask).
(a) the stopping-rule control: RANDOM entries (no signal) every 300 s, CE and PE, exits tp 4 % / sl 15 % / hold 300 s,
    and a pure 120-s time exit, priced on the tape and on the arena's real-IV series, same strike, same seconds;
(b) the two finalists' own trades (window split, normal days) re-priced on the tape.
No tuning: nothing here feeds back into a rule."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena
sys.path.insert(0, HERE)
import simlib   # memoises arena._price per contract (same prices, priced once)
EXITS = {"tp4sl15h300": dict(tp=0.04, sl=0.15, hold=300, floor=None, trail=9999.0, ptrail=False),
         "time120": dict(tp=None, sl=0.99, hold=120, floor=None, trail=9999.0, ptrail=False)}
rows = []
fin = {g: pd.read_parquet(os.path.join(HERE, "trades_final", g + ".parquet")) for g in ("gen_scalp_accel", "gen_scalp_burst")
       if os.path.exists(os.path.join(HERE, "trades_final", g + ".parquet"))}
frows = []
for day in FL.days():
    if not arena.has_wx(day):
        continue
    F = FL.load_day(day)
    ctx = arena.context(day)
    if F is None or ctx is None:
        continue
    simlib._MEMO.clear()
    D = ctx["D"]; base = arena.EXP if D["dte0"] else arena.NORM
    t1 = base["t1"]
    for side in ("CE", "PE"):
        for en, ex in EXITS.items():
            for i in range(600, t1 - 300, 300):
                a = arena.run_day(ctx, [(i, side, "rnd", dict(ex, cool=0))], mode="realiv")
                if not a:
                    continue
                K = a[0]["K"]
                js = np.flatnonzero(F["K"] == K)
                if not len(js):
                    continue
                P = dict(base, **ex)
                t = FL.exit_ladder(F, i, side, int(js[0]), P)
                if t is None:
                    continue
                rows.append(dict(day=day, exp=bool(D["dte0"]), side=side, exit=en, i=i, K=K, realiv=a[0]["ret"], tape=t["ret"],
                                 why_r=a[0]["why"], why_t=t["why"], hold_r=a[0]["hold_s"], hold_t=t["hold_s"]))
    for g, T in fin.items():
        for r in T[(T.day == day)].itertuples():
            js = np.flatnonzero(F["K"] == r.K)
            if not len(js):
                continue
            P = dict(base, tp=None, sl=0.99, hold=180, floor=None, trail=9999.0, ptrail=False)
            t = FL.exit_ladder(F, r.i_in - 1, r.side, int(js[0]), P)
            if t is not None:
                frows.append(dict(gen=g, day=day, split=r.split, realiv=r.ret, tape=t["ret"]))
    print(day, len(rows), flush=True)
R = pd.DataFrame(rows); R.to_parquet(os.path.join(HERE, "p7_tape.parquet"))
pd.set_option("display.width", 220)
print("\n(a) random entries, same strike and seconds: mean trade result (%), winners %, n")
print(R.groupby(["exp", "exit", "side"]).agg(n=("tape", "size"), realiv=("realiv", "mean"), tape=("tape", "mean"),
                                              win_realiv=("realiv", lambda x: 100 * (x > 0).mean()), win_tape=("tape", lambda x: 100 * (x > 0).mean()),
                                              corr=("tape", lambda x: np.corrcoef(x, R.loc[x.index, "realiv"])[0, 1])).round(2).to_string())
if frows:
    Fr = pd.DataFrame(frows); Fr.to_parquet(os.path.join(HERE, "p7_final_tape.parquet"))
    print("\n(b) finalists' trades on the recorded days, real-IV vs tape")
    print(Fr.groupby("gen").agg(n=("tape", "size"), realiv=("realiv", "mean"), tape=("tape", "mean"),
                                corr=("tape", lambda x: np.corrcoef(x, Fr.loc[x.index, "realiv"])[0, 1])).round(2).to_string())
