"""16 Dec: per-second facts of NEXT week's contracts on the recorded expiry days (the tape already holds them: the feed
subscribes next week's at-the-money +- 4 strikes every day). Out: research/itm5dec/out/optnext_<day>.npz. Reads tapes only.
From 16 Dec evening the nightly research/conductor/fall_levels.py does this for each new expiry day."""
import os, sys, numpy as np
ROOT = r"D:\ApexOptions"; sys.path.insert(0, os.path.join(ROOT, "research", "itm5dec")); import extract as X
for f in sorted(os.listdir(X.OUT)):
    if not f.startswith("opt_"): continue
    day = f[4:14]; out = os.path.join(X.OUT, f"optnext_{day}.npz")
    if str(np.load(os.path.join(X.OUT, f), allow_pickle=True)["expiry"]) != day or os.path.exists(out): continue
    print(day, "packets", X.one(day, 1, out), flush=True)
