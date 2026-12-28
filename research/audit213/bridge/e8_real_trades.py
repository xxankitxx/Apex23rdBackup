"""Audit 213 / bridge. Real closed trades of the 46 tracked books on the last live days (read only):
how big would the first frame be if the engine restarted at the end of that day? Limit 524,264 bytes."""
import json, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e7"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
e = observation(); cap = B.Capture(); cap.encode(e)
names = [n for n, _, _ in cap.tracked]
for day in ("2026-12-22", "2026-12-23", "2026-12-24"):
    d = json.loads(Path(f"D:/ApexOptions/data/paper/{day}.json").read_bytes())
    books = d.get("books", d)
    total = 0; size = 0; have = 0; most = (0, "")
    for n in names:
        b = books.get(n)
        if not isinstance(b, dict): continue
        have += 1
        tr = b.get("trades") or []
        total += len(tr); most = max(most, (len(tr), n))
        size += len(B.dumps([B._fields(t, B.ORDER) for t in tr]))
    print(f"{day}: {have} of {len(names)} tracked books in the day file, {total} closed trades (most: {most[1]} {most[0]}), "
          f"their part of the first frame {size} bytes + 204800 table + ~27000 start = {size + 204800 + 27000} of {B.STRIDE - B.FRAME.size}"
          + ("  -> OVERSIZE, comparison cannot start after a restart" if size + 204800 + 27000 > B.STRIDE - B.FRAME.size else ""))
