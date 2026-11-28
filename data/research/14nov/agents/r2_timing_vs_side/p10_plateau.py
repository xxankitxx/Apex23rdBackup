"""pass 10 (FOUND labels only): plateau of the er20 threshold for the ivgap_atm_rel side (and fade20)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import p6_simgrid as P
rows = []
for typ in ("normal", "expiry"):
    for thr in (0.15, 0.2, 0.225, 0.25, 0.275, 0.3):
        for k in ("ivgap_atm_rel", "fade20"):
            T = P.run(lambda d, thr=thr: d.er20 >= thr, P.SIDE[k], typ)
            rows.append(dict(typ=typ, thr=thr, side=k, **P.score(T, typ)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "p10_plateau_found.csv"), index=False)
print(R.drop(columns=["champ"]).to_string(index=False))
