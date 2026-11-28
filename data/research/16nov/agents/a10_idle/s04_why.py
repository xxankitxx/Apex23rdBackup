"""s04: what the `why` strings look like per family, so entry types can be told apart. Prints samples only."""
import os
import sys

import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 200)
df = lab.trades()
df = df[~df.family.isin(["account", "raw"])]
for fam in sorted(df.family.unique()):
    x = df[df.family == fam]
    print(f"\n== {fam}: {x.book.nunique()} books, {len(x)} trades")
    s = x["why"].astype(str).str.slice(0, 150)
    seen = set()
    for b, w, e in zip(x.book, s, x.ep_type.astype(str)):
        k = (w[:14], e)
        if k in seen:
            continue
        seen.add(k)
        print(f"   [{b}] ep={e} | {w}")
        if len(seen) >= 8:
            break
print("\ncolumns (non-photo):", [c for c in df.columns if not c.startswith("w_")])
