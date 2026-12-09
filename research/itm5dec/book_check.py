"""5 Dec: the itm_vw book's own class stepped through the recorded sessions (fastlab), with each option's last price
and exchange VWAP from research/itm5dec/out/opt_<day>.npz and the future's VWAP from feat_<day>.npz. A wiring check on
the few recorded expiry days, not evidence.      py -3.13 research/itm5dec/book_check.py"""
import os, sys
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
OUT = os.path.join(ROOT, "research", "itm5dec", "out")


def one(day):
    D = FL.load_day(day)
    po, pf = os.path.join(OUT, f"opt_{day}.npz"), os.path.join(OUT, f"feat_{day}.npz")
    if D is None or not (os.path.exists(po) and os.path.exists(pf)):
        return day, None, None
    L = FL.live_day(D)
    z = np.load(po); K = z["K"]
    ff = lambda a: pd.DataFrame(a).ffill().to_numpy()
    L.avg = np.full(L.ltp.shape, np.nan, dtype=np.float32)
    for j, k in enumerate(K):
        for s, rr in ((0, "CE"), (1, "PE")):
            q = L.col.get((int(k), rr))
            if q is not None:
                L.ltp[:, q] = ff(z["ltp"][:, j, s])[:, 0]; L.avg[:, q] = ff(np.where(z["avg"][:, j, s] > 0, z["avg"][:, j, s], np.nan))[:, 0]
    L.fvw = np.load(pf)["vw"]
    tr = FL.play(D, L, "itm_vw")
    return day, bool(D["dte0"]), [dict(t_in=t["t_in"], side=t["side"], K=int(t["K"]), ret=float(t["ret"]), why=t.get("why")) for t in tr]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=5) as ex:
        R = list(ex.map(one, FL.days()))
    tot = 0.0
    for day, x, tr in R:
        if tr is None:
            continue
        c = 1.0
        for t in tr:
            c *= 1 + t["ret"] / 100
        if x or tr:
            print(f"{day} {'EXPIRY' if x else 'normal'} {len(tr):3d} trades, {sum(t['ret'] <= 0 for t in tr):2d} losing, day {100 * (c - 1):+7.1f} %   " + " ".join(f"{t['side']}{t['ret']:+.0f}" for t in tr))
        tot += 100 * (c - 1)
    print("normal days with trades (must be none):", sum(1 for d, x, tr in R if tr and not x), "| sum of expiry days", round(tot, 1))
