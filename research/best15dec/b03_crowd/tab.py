import json, sys, numpy as np
import crowd as CR
rows = CR.collect()
json.dump(rows, open("rows.json", "w"), default=float)
print(len(rows), sum(r["ret"] <= 0 for r in rows), sum(r["ret"] >= 20 for r in rows))
import collections
print(collections.Counter((r["fam"], "L" if r["ret"] <= 0 else ("B" if r["ret"] >= 20 else "w")) for r in rows))
