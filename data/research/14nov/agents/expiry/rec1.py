import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
R = pd.read_csv(r"D:\ApexOptions\data\research\14nov\agents\expiry\scan1_found.csv")
for r in R.to_dict("records"):
    arena.record("expiry", f"tsim1:{r['fam']}:{r['params']}:{r['mode']}:{r['ex']}", pd.DataFrame([r]), "table-sim scan1, found split, expiry days")
print(len(R))
