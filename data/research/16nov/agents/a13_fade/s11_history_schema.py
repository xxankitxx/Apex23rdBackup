"""s11: what the 14-15 Nov research history holds for the fades (schema only, then rows BEFORE 19 Oct 2026 only, so no
sealed session and no discovery session is read: the parquet filter is applied at read time)."""
import json
import os

import pyarrow.parquet as pq
import pandas as pd

import common as C  # noqa: F401  (stdout encoding)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
BASE = r"D:\ApexOptions\data\research\14nov\agents\_finalists"
for f in ["fixed_trades_champ_fade60_champion_fade3x_orb_late.parquet", "trades_fA_orblate.parquet", "trades_fB_fade3x.parquet"]:
    p = os.path.join(BASE, f)
    sch = pq.read_schema(p)
    print("\n", f, os.path.getsize(p), "bytes")
    print("  ", [(n, str(t)) for n, t in zip(sch.names, sch.types)])
    md = pq.ParquetFile(p).metadata
    print("   rows", md.num_rows)

print(open(os.path.join(BASE, "fixed_verdict.csv"), encoding="utf-8").read()[:3000])
x = json.load(open(r"D:\ApexOptions\data\learning\expiry_switch.json", encoding="utf-8"))
print(type(x), list(x.keys())[:10] if isinstance(x, dict) else len(x))
rows = x.get("days") if isinstance(x, dict) else x
if isinstance(rows, dict):
    ks = sorted(rows)
    print(len(ks), ks[:3], ks[-8:])
    for k in ks[-8:]:
        if k < "2026-10-19" or k in ("2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09"):
            print(k, rows[k])
elif isinstance(rows, list):
    print(len(rows), rows[:2])
    for r in rows[-8:]:
        print(r)
