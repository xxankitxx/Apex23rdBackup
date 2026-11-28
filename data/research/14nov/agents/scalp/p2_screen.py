"""scalp p2 (FOUND only): which short-horizon states predict the next 3-15 minutes of the future, and in which
direction? Statistic: mean of sign(signal) * forward move (in % of the day's one-sigma move em), entry one second
after the signal, day-clustered t; H1 = May-Jul, H2 = Aug-Oct halves; event edges with a 180-s gap per side."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import slib
from apex import fastlab as FL
Z = np.load(os.path.join(HERE, "cache_found.npz")); FS = Z["fs"]
info = pd.read_csv(os.path.join(HERE, "cache_found_info.csv"))
H = (180, 300, 600, 900)
TOD = [(60, 2700, "0915-1000"), (2700, 8100, "1000-1130"), (8100, 15300, "1130-1330"), (15300, 20700, "1330-1500"), (20700, 21900, "1500-1520")]
rows = []
for k, r in info.iterrows():
    fs = FS[k]; em = r.em
    F = slib.feats(fs, em)
    ema = {tau: FL.ema(fs, tau) for tau in (120, 300, 900)}
    fam = {}
    for L in (60, 120, 180, 300, 600):
        for z in (1.5, 2.0, 2.5, 3.0):
            fam[f"mv{L}_z{z}"] = (F[f"z{L}"] >= z, F[f"z{L}"] <= -z)
    for tau in (120, 300, 900):
        dev = (fs - ema[tau]) / slib.sig_of(em, tau)
        for z in (1.0, 1.5, 2.0):
            fam[f"dev{tau}_z{z}"] = (dev >= z, dev <= -z)
    for W in (300, 900, 1800):
        with np.errstate(invalid="ignore"):
            fam[f"newx{W}"] = (fs > F[f"hi{W}"], fs < F[f"lo{W}"])
    # exhaustion: strong 180-s move, but the last 30 s went against it (velocity sign flip)
    for z in (1.5, 2.0, 2.5):
        with np.errstate(invalid="ignore"):
            fam[f"exh180_z{z}"] = ((F["z180"] >= z) & (F["m30"] < 0), (F["z180"] <= -z) & (F["m30"] > 0))
            fam[f"acc300_z{z}"] = ((F["z300"] >= z) & (F["m60"] > F["m300"] / 5.0 * 1.5), (F["z300"] <= -z) & (F["m60"] < F["m300"] / 5.0 * 1.5))
    for name, (up, dn) in fam.items():
        for i, sg in slib.edges(up, dn, 180):
            if i < 300 or i > 21000:
                continue
            a = i + 1
            fw = [(fs[min(a + h, len(fs) - 1)] - fs[a]) * sg / em * 100 for h in H]
            tod = next((t[2] for t in TOD if t[0] <= i < t[1]), "late")
            rows.append((name, r.day, bool(r.dte0), tod, float(F["er1800"][i]) if F["er1800"][i] == F["er1800"][i] else np.nan, *fw))
    if k % 20 == 0:
        print(k, len(rows), flush=True)
E = pd.DataFrame(rows, columns=["fam", "day", "exp", "tod", "er", *[f"F{h}" for h in H]])
E.to_parquet(os.path.join(HERE, "p2_events.parquet"))
