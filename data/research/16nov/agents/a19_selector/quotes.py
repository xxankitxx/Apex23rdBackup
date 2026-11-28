"""quotes.py: the held option's bid at a given second, from fastlab's cached per-second session arrays.
DISCOVERY sessions only; the npz is opened read-only (no rebuild, nothing written). Used to price a take-over:
a main-family trigger sells the filler's trade at the bid one second after the trigger (docs/65)."""
import os
import sys

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

CACHE = os.path.join(lab.ROOT, "data", "research", "fastlab")
_Q = {}


def quotes(day):
    if day in lab.SEALED or day not in lab.DISCOVERY:
        raise ValueError(f"{day} is sealed or not a discovery session")
    if day not in _Q:
        p = os.path.join(CACHE, day + ".npz")
        if not os.path.exists(p):
            _Q[day] = None
        else:
            with np.load(p, allow_pickle=False) as z:
                _Q[day] = {"opt_bid": z["opt"][:, :, :, 0].astype("float32"), "K": [int(k) for k in z["K"]], "t_open": int(z["t_open"])}
    return _Q[day]


def bid_at(day, t, when):
    """the bid of trade t's contract at epoch second `when` (the last live bid within 3 s), or None."""
    D = quotes(day)
    if D is None:
        return None
    i = int(when - D["t_open"])
    if i < 0 or i >= D["opt_bid"].shape[0]:
        return None
    try:
        j = D["K"].index(int(float(t["strike"])))
    except (ValueError, TypeError):
        return None
    c = 0 if t["rr"] == "CE" else 1
    for back in range(4):
        b = D["opt_bid"][max(i - back, 0), j, c]
        if np.isfinite(b) and b > 0:
            return float(b)
    return None


if __name__ == "__main__":
    for d in lab.DISCOVERY:
        q = quotes(d)
        print(d, None if q is None else (q["opt_bid"].shape, q["K"][0], q["K"][-1], q["t_open"]))
