"""s04: per-second arrays of the contract the champion's picker (fastlab.pick) would buy, each side, every second of
every discovery fastlab session: strike index, bid, ask, IV, |delta|, gamma, |theta| per trading minute. Causal: row i
is built from row i's quotes and forward only. Saved as opt_<day>.npz in this folder (read by twin.Ctx.opt_all).

    py -3.13 -B s04_optcache.py 0 6
"""
import sys
import time

import numpy as np

import common as C
from common import FL


def picks_all(D):
    N = FL.N
    K = D["K"].astype(float)
    F = D["fwd"].astype(float)
    T = D["T"]
    dt = D["P"]["dt"]
    rows = np.flatnonzero(np.isfinite(F))
    out = {}
    Fr = F[rows]
    j0 = np.argmin(np.abs(K[None, :] - Fr[:, None]), axis=1)
    off = np.arange(-5, 6)
    idx = j0[:, None] + off[None, :]
    inb = (idx >= 0) & (idx < len(K))
    idc = np.clip(idx, 0, len(K) - 1)
    Ks = K[idc]
    for c, side in ((0, "CE"), (1, "PE")):
        q = D["opt"][rows[:, None], idc, c].astype(float)          # (rows, 11, bid/ask)
        bid, ask = q[:, :, 0], q[:, :, 1]
        mid = 0.5 * (bid + ask)
        ok = np.isfinite(mid) & (bid > 0) & (ask >= bid) & inb
        iv = FL.iv_of(Fr[:, None], Ks, T[rows][:, None], mid, c == 0)
        dl, gm, th = FL.greeks(Fr[:, None], Ks, T[rows][:, None], np.where(np.isfinite(iv), iv, 0.15), c == 0)
        ad = np.abs(dl)
        itm = (Ks < Fr[:, None]) if c == 0 else (Ks > Fr[:, None])
        ad = np.where(np.isfinite(iv), ad, np.where(itm, 0.99, 0.0))
        good = ok & (ad >= 0.52)
        score = np.where(good, np.abs(ad - dt), 9.0)
        k = np.argmin(score, axis=1)
        r = np.arange(len(rows))
        has = good[r, k] & np.isfinite(iv[r, k])
        o = {}
        for name, a in (("j", idc[r, k].astype(float)), ("bid", bid[r, k]), ("ask", ask[r, k]), ("iv", 100.0 * iv[r, k]),
                        ("delta", ad[r, k]), ("gamma", gm[r, k]), ("theta", np.abs(th[r, k]))):
            full = np.full(N, np.nan, np.float32)
            full[rows] = np.where(has, a, np.nan)
            o[name] = full
        out[side] = o
    return out


if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    for day in C.DAYS[a:b]:
        t1 = time.time()
        D = C.load(day)
        o = picks_all(D)
        np.savez_compressed(C.os.path.join(C.HERE, f"opt_{day}.npz"), **{f"{s}_{k}": v for s, d in o.items() for k, v in d.items()})
        # check against fastlab.pick on 40 random rows
        rnd = np.random.default_rng(1)
        rows = rnd.choice(np.flatnonzero(np.isfinite(D["fwd"]) & (np.arange(FL.N) > 300) & (np.arange(FL.N) < 20000)), 40, replace=False)
        same = n = 0
        for i in rows:
            for side in ("CE", "PE"):
                j = FL.pick(D, int(i), side)
                jj = o[side]["j"][i]
                n += 1
                same += (j is None and not np.isfinite(jj)) or (j is not None and np.isfinite(jj) and int(jj) == j)
        print(f"{day}: picks {int(np.isfinite(o['CE']['j']).sum())} CE rows, {int(np.isfinite(o['PE']['j']).sum())} PE rows; same as fastlab.pick {same}/{n}  [{time.time() - t1:.1f} s]", flush=True)
    print(f"done {time.time() - t0:.0f} s")
