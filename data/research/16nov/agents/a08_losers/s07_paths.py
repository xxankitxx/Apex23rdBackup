"""s07: the per-second bid / ask path of the contract each pool-book trade held, from fastlab's 1-second day arrays
(discovery sessions only; 16 Nov is not in fastlab). Entry and exit stay the ENGINE's recorded ones; the path is only
used to ask what an exit that sells EARLIER would have got. Saved to paths.pkl in this folder.

    py -3.13 -B s07_paths.py 0 6      (days 0..5 of the fastlab discovery list)   then   6 12
"""
import os
import pickle
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "paths.pkl")
BOOKS = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "st15_c20_9y", "tp_c20_9y"]
TAIL = 1800      # seconds after the engine's exit kept for reference (never used by a rule)

a, b = int(sys.argv[1]), int(sys.argv[2])
from apex import fastlab as FL
days = lab.fast_days()[a:b]
for d in days:
    assert d in lab.DISCOVERY and d not in lab.SEALED
store = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {}
df = lab.trades()
df = df[df.book.isin(BOOKS)]
t0 = time.time()
for day in days:
    D = FL.load_day(day)
    if D is None:
        print(day, "no fastlab day")
        continue
    K = [int(k) for k in D["K"]]
    n_ok = n_bad = 0
    for _, r in df[df.day == day].iterrows():
        parts = r.key.split("|")
        exp, strike, side = parts[2], int(float(parts[3])), parts[4]
        if exp != D["expiry"] or strike not in K:
            n_bad += 1
            continue
        j, s = K.index(strike), (0 if side == "CE" else 1)
        i_in, i_out = int(round(r.t_in - D["t_open"])), int(round(r.t_out - D["t_open"]))
        i1 = min(FL.N - 1, i_out + TAIL)
        bid = np.asarray(D["opt"][i_in:i1 + 1, j, s, 0], dtype=np.float32)
        ask = np.asarray(D["opt"][i_in:i1 + 1, j, s, 1], dtype=np.float32)
        store[(r.book, day, r.key, int(round(r.t_in)))] = {"bid": bid, "ask": ask, "n_held": i_out - i_in, "entry": float(r.entry), "exit": float(r.exit),
                                                          "ret_pct": float(r.ret_pct), "t_in": float(r.t_in), "t_out": float(r.t_out),
                                                          "reason": r.reason, "expiry_day": bool(r.expiry_day), "fwd": np.asarray(D["fwd"][i_in:i1 + 1], dtype=np.float32)}
        n_ok += 1
    print(day, "paths", n_ok, "skipped", n_bad, f"{time.time() - t0:.0f} s", flush=True)
with open(OUT, "wb") as fh:
    pickle.dump(store, fh, protocol=4)
print("stored", len(store))
