"""s11: the chase check on the shadow books. If a shadow book is admitted to the live account BEHIND the five c20
books, does "refuse its entry when with_vol_share300 > 0.69" help?  Done for EVERY non-c20 book with at least 20 trades
on at least 5 days, so that no single book is picked: the question is whether the condition helps across the board.

Per book X: its own trades (n, sum), the trades the condition flags (n, winners, sum, days, shuffle p); the account
LIVE + X (X last in priority) against the live account; the same with the condition on X's entries only.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import fsim

pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 500)
t0 = time.time()
CUT = 0.69
bt = lab.books_table()
Bd = lab.books_by_day()
fam = {}
for day in lab.DISCOVERY:
    for b, v in Bd[day].items():
        fam[b] = v.get("family")
live = fsim.Pool()
base = live.base
print(f"live account {base.sum():.1f}; check {live.check():.4f}  [{time.time() - t0:.0f}s]")
rows = []
for X in sorted(fam):
    if fam[X] in ("c20", "c20_twin", "account", "raw", "control", "straddle", "apex") or X in F.LIVE:
        continue
    RX = F.rows(X)
    if len(RX) < 20 or len({r[0] for r in RX}) < 5:
        continue
    FX = F.frame(RX)
    mk = F.mask(lambda w, t: w["with_vol_share300"] > CUT, RX)
    st = F.veto_stats(FX, mk, n_perm=2000)
    PL = fsim.Pool(F.LIVE + [X])
    if X in ("t28_core", "t28_gap", "spot_dc12_t12", "lvl_trail_re", "n02_ctl_mr"):
        print(f"   simulator copy against lab.account for LIVE + {X}: largest day difference {PL.check():.4f}", flush=True)
    isx = np.array([p["book"] == X for p in PL.P])
    r0, tk0 = PL.sim(np.zeros(PL.n, bool), detail=True)
    bx = isx & PL.mask(lambda w, t: w["with_vol_share300"] > CUT)
    r1, tk1 = PL.sim(bx, detail=True)
    d0, d1 = r0 - base, r1 - base
    x1 = [i for i, _ in tk1 if isx[i]]
    rows.append({"book": X, "fam": fam[X], "n": len(RX), "own_sum": round(FX.ret_pct.sum(), 0), "flag": st["blk"], "flag_W": st["blk_w"], "flag_sum": st["blk_sum"],
                 "flag_days": st["days"], "p": st["p"],
                 "admit": round(d0.sum(), 1), "adm_b": int((d0 > 1e-9).sum()), "adm_w": int((d0 < -1e-9).sum()),
                 "admit_chk": round(d1.sum(), 1), "chk_b": int((d1 > 1e-9).sum()), "chk_w": int((d1 < -1e-9).sum()),
                 "chk_wo_best": round(d1.sum() - d1.max(), 1), "x_taken": len(x1), "x_days": len({PL.P[i]["day"] for i in x1}),
                 "x_taken_sum": round(sum(PL.P[i]["ret"] for i in x1), 1), "last6": round(d1[7:].sum(), 1),
                 "x_delta_refused": int((isx & PL.dblock).sum())})
T = pd.DataFrame(rows)
T["helps"] = T.admit_chk - T.admit
T.to_csv("s11_admit_chase.csv", index=False)
print(f"[{time.time() - t0:.0f}s] books: {len(T)}")
print(T.sort_values(["fam", "admit_chk"], ascending=[True, False]).to_string(index=False))
print("\nby family: books; own flagged trades (sum over books); median account change from admitting the book blind; with the chase check; "
      "books where the check helps; books whose admission then clears the admission bar (>= 10 taken on >= 5 days, sum up, better >= worse, gain without best day > 0)")
T["bar"] = (T.x_taken >= 10) & (T.x_days >= 5) & (T.admit_chk > 0) & (T.chk_b >= T.chk_w) & (T.chk_wo_best > 0)
T["bar0"] = (T.admit > 0) & (T.adm_b >= T.adm_w)
g = T.groupby("fam").agg(books=("book", "size"), flag=("flag", "sum"), flag_W=("flag_W", "sum"), flag_sum=("flag_sum", "sum"),
                         admit_med=("admit", "median"), admit_chk_med=("admit_chk", "median"), helps=("helps", lambda s: int((s > 0).sum())),
                         hurts=("helps", lambda s: int((s < 0).sum())), blind_ok=("bar0", "sum"), bar=("bar", "sum"))
print(g.to_string())
print(f"\nall {len(T)} books: the check helps on {int((T.helps > 0).sum())}, hurts on {int((T.helps < 0).sum())}, no change on {int((T.helps == 0).sum())}; "
      f"median change from the check {T.helps.median():+.1f}; admitted blind the account is above live for {int((T.admit > 0).sum())} books, with the check for {int((T.admit_chk > 0).sum())}")
print(f"own trades: flagged {int(T.flag.sum())} (winners {int(T.flag_W.sum())} = {T.flag_W.sum() / T.flag.sum():.0%}), flagged sum {T.flag_sum.sum():+.0f} %; "
      f"books with a negative flagged sum {int((T.flag_sum < 0).sum())} of {int((T.flag > 0).sum())}; with shuffle p <= 0.05: {int((T.p <= 0.05).sum())}")
