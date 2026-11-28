"""does the corrected card separate losers from winners? mean result per class of the production card (not a rule: a look)."""
import pickle, numpy as np
from an11 import card_pb, reg
B = [t for t in pickle.load(open("out/trades_B0.pkl", "rb")) if reg(t)]
for s_ in ("H1", "H2", "R"):
    rows = [(card_pb(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["v"])["cls"], t) for t in B if reg(t) == s_]
    print(s_, "  ".join("%s n %d mean %+.2f %% losers %d of 100" % (k, sum(c == k for c, _ in rows), np.mean([t["ret"] for c, t in rows if c == k]), 100 * np.mean([t["ret"] < 0 for c, t in rows if c == k])) for k in ("SLOW MARKET", "NORMAL MARKET", "FAST MARKET")))
