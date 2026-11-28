"""Read-only price look-up on the fastlab cache (1-second grid), DISCOVERY sessions only. Sealed sessions raise."""
import os
import numpy as np
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

CACHE = os.path.join(lab.ROOT, "data", "research", "fastlab")
_T = {}


def day(d):
    if d in lab.SEALED or d not in lab.DISCOVERY:
        raise ValueError(f"{d} is sealed or not a discovery session")
    if d not in _T:
        p = os.path.join(CACHE, d + ".npz")
        if not os.path.exists(p):
            _T[d] = None
        else:
            with np.load(p, allow_pickle=False) as z:
                _T[d] = {"opt": z["opt"], "K": z["K"], "t_open": int(z["t_open"])}
    return _T[d]


def quote(d, key, when, max_back=30):
    """(bid, ask) of the contract `key` ('NIFTY|OPT|expiry|strike|CE') at epoch second `when` on day d, or None.
    The grid already carries a quote forward for up to 30 s; nothing here looks past `when`."""
    D = day(d)
    if D is None:
        return None
    parts = key.split("|")
    k, rr = int(float(parts[3])), parts[4]
    kix = np.where(D["K"] == k)[0]
    if not len(kix):
        return None
    r = int(round(when - D["t_open"]))
    if r < 0 or r >= D["opt"].shape[0]:
        return None
    q = D["opt"][r, kix[0], 0 if rr == "CE" else 1]
    b, a = float(q[0]), float(q[1])
    if not (np.isfinite(b) and np.isfinite(a) and b > 0 and a >= b):
        return None
    return b, a
