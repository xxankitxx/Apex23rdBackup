import sys, time; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\expiry')
import xlab
ex = {k: v for k, v in xlab.EXITS.items() if k != "E52"}
days = xlab.expiry_days("found")
print(len(days), days, flush=True)
T, F = xlab.table(days, exits=ex)
T.to_parquet(xlab.OUT + r"\table_found.parquet"); F.to_parquet(xlab.OUT + r"\feats_found.parquet")
print("done", len(T))
