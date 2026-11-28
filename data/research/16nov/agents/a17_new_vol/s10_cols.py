"""s10_cols: which photograph items exist for a required-move / cheap-option check on the pool's real trades."""
import common as C
from common import lab
df = lab.trades()
cols = [c for c in df.columns if c.startswith("w_")]
import re
pat = re.compile(r"rng|range|mv\d|fmv|rv|iv|theta|gamma|delta|premium|spread|strad|vega|gear|extr|money|dte|hi\d|lo\d|er\d|speed")
sel = [c for c in cols if pat.search(c)]
c20 = df[df.book == "c20_9y"]
print(len(cols), "photograph columns;", len(c20), "c20_9y trades")
for c in sel:
    s = c20[c]
    try:
        print(f"{c:<26s} have {int(s.notna().sum()):3d}  med {s.median():10.3f}  min {s.min():10.3f}  max {s.max():10.3f}")
    except Exception:
        print(f"{c:<26s} have {int(s.notna().sum()):3d}  values {list(s.dropna().unique())[:6]}")
