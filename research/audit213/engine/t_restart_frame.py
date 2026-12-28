"""An engine restart during the day: the first frame carries EVERY earlier trade of the tracked books in one 512 KiB slot
(live_bridge.py 178 sends b.trades[count:], count = 0 on the first frame; 233 refuses a frame over the slot).
How many earlier trades fit? Fixture of research/audits/doc210 (benchmark_handoff), port 9481, data inside my folder."""
import os, sys, tempfile, shutil
from pathlib import Path
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
tmp = tempfile.mkdtemp(prefix="rf_", dir=ROOT + "/research/audit213/engine")
data = Path(tmp) / "doc210" / "measurement"
os.environ.update(APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"), APEX_PORT="9481",
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
from research.audits.doc210 import live_bridge as ring
from research.audits.doc210.rules import PROFILES
from research.audits.doc210.test_live_session import observation

def trade(i):
    t = {k: 101.25 + i for k in ring.ORDER}          # every field the sender copies, plain numbers
    t.update(key="NIFTY|OPT|2026-12-29|25000|CE", src="apex_edge", rr="CE", time_in="10:15:02", time_out="10:31:40",
             reason="premium stop", fill_in="book", fill_out="book", fill_in_why="", fill_out_why="", why="pullback to the level",
             exit_basis="price", expiry="2026-12-29", dir=1, strike=25000, qty=975, lots=15, true_fill=True,
             unresolved=False, unpriced=False, stale_exit=False, late_source_exit=False, ep_type="trend", adjustment=None)
    return t

one = len(ring.dumps(trade(0)))
print("one closed trade on the wire:", one, "bytes; room in a slot beside the quote table:", ring.STRIDE - 204800 - ring.FRAME.size, "bytes")
names = list(PROFILES)
for total in (100, 200, 250, 300, 350, 400):
    e = observation()
    for i in range(total):
        e.books[names[i % len(names)]].trades.append(trade(i))
    w = ring.Producer(bytearray(ring.HEADER + ring.STRIDE))
    w.send(e)
    print(f"{total} earlier trades at the restart ->", "comparison refused: " + w.detail if w.paused else "accepted")
shutil.rmtree(tmp, ignore_errors=True)
