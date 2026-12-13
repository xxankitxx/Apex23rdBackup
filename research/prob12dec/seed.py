"""12 Dec: the first stored rows for apex/engine/winchance.py: every entry of the account's books on the 36 counted days
(26 replayed, 10 live), built with the nightly's own row builder. Writes data/learning/win_chance_rows.json and the table."""
import json, os, pickle, sys
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "conductor"))
from apex import fastlab as FL
from apex.engine import winchance as WC
import win_chance as N
A = pickle.load(open(os.path.join(ROOT, "research", "losses12dec", "out", "acct.pkl"), "rb"))
rows = []
for d in sorted(A["books"]):
    rows += N.day_rows(d, A["kind"][d], A["books"][d], FL.load_day(d), FL.N)
store = {"days": sorted(A["books"]), "rows": rows}
N._write(WC.ROWS, store)
tbl = WC.fit(rows); N._write(WC.PATH, tbl)
print(len(rows), "rows;", os.path.getsize(WC.ROWS), "bytes")
print(json.dumps({k: v for k, v in tbl.items() if k not in ("proof", "model")}, indent=1)[:1500])
print(json.dumps(tbl["proof"], indent=1)[:5000])
