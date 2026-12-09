"""shared loader for the 7 Dec "premium held up on a revisit" study: a taped day as minute readings + per-second quotes."""
import os, sys, warnings
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np
from apex import fastlab as FL
from apex.engine import revisit as RV
OUT = os.path.join(ROOT, "research", "reprice7dec", "out")
NB = 375


def hhmm(m):
    s = 9 * 60 + 15 + m + 1
    return "%02d:%02d" % (s // 60, s % 60)


def load(day):
    D = FL.load_day(day)
    p = os.path.join(OUT, f"spot_{day}.npz")
    if not os.path.exists(p):
        return None
    spot = np.load(p)["spot"].astype(float)
    if np.isfinite(spot).mean() < 0.5:
        return None
    spot = FL._ffill0(spot)
    bid, ask = D["opt"][..., 0].astype(float), D["opt"][..., 1].astype(float)
    M = RV.minute_arrays(spot, FL._ffill0(D["fwd"].astype(float)), D["T"], bid, ask, NB)
    return D, spot, bid, ask, M
