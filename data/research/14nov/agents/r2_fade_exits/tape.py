"""r2_fade_exits PRICING CHECK on the recorded sessions (the window split; the tape = real per-second option bid / ask):
every finalist trade of the final pass on a recorded day, re-priced on the tape with the SAME strike, the same entry
second and the same exit second (a pure time exit to the harness's exit row). Nothing here feeds back into a rule."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena

T = pd.read_parquet(os.path.join(HERE, "final_window.parquet"))
rows = []
for day, g in T.groupby("day"):
    if day not in arena.REC:
        continue
    F = FL.load_day(day)
    if F is None:
        continue
    base = arena.EXP if arena.is_expiry(day) else arena.NORM
    for r in g.itertuples():
        js = np.flatnonzero(F["K"] == r.K)
        if not len(js):
            continue
        P = dict(base, sl=0.99, trail=9999.0, floor=None, ptrail=False, tp=None, hold=int(r.hold_s) - 1)
        t = FL.exit_ladder(F, int(r.i_in) - 1, r.side, int(js[0]), P)
        if t is None:
            continue
        rows.append(dict(g=r.g, day=day, exp=arena.is_expiry(day), realiv=r.ret, tape=t["ret"], same_exit=int(t["i_out"]) == int(r.i_out),
                         hold=r.hold_s))
R = pd.DataFrame(rows)
R.to_parquet(os.path.join(HERE, "tape_window.parquet"))
pd.set_option("display.width", 220)
print(R.groupby(["g", "exp"]).agg(n=("tape", "size"), realiv=("realiv", "mean"), tape=("tape", "mean"),
                                   win_realiv=("realiv", lambda x: 100 * (x > 0).mean()), win_tape=("tape", lambda x: 100 * (x > 0).mean()),
                                   same_exit=("same_exit", "mean"),
                                   corr=("tape", lambda x: np.corrcoef(x, R.loc[x.index, "realiv"])[0, 1] if len(x) > 2 else np.nan)).round(2).to_string())
