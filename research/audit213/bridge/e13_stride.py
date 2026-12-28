"""Audit 213 / bridge. F3 fix tried in this process only: STRIDE 512 KiB -> 1 MiB (module constants set at run time,
the files are not touched). First frame after a restart with the REAL closed trades of 22 and 24 Dec."""
import json, os, sys, time
from multiprocessing import shared_memory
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
for stride in (512 * 1024, 1024 * 1024):
    B.STRIDE = stride; B.SIZE = B.HEADER + B.SLOTS * B.STRIDE
    for day in ("2026-12-22", "2026-12-24"):
        d = json.loads(Path(f"D:/ApexOptions/data/paper/{day}.json").read_bytes()); books = d.get("books", d)
        e = observation(); probe = B.Capture(); probe.encode(e)
        n = 0
        for name, b, _ in probe.tracked:
            tr = (books.get(name) or {}).get("trades") or []
            b.trades.extend(tr); n += len(tr)
        w = time.perf_counter()
        block = shared_memory.SharedMemory(create=True, size=B.SIZE)
        try:
            B.initialize(block.buf); made = 1e3 * (time.perf_counter() - w)
            p = B.Producer(block.buf); p.send(e)
            got = B.read_one(block.buf) if p.seq else None
            back = sum(len(u[2]) for u in got[1]["updates"].values()) if got else None
            print(f"slot {stride // 1024} KiB, mapping {B.SIZE / 2**20:.0f} MiB made in {made:.1f} ms | {day}: {n} trades -> sent={bool(p.seq)} "
                  f"paused={p.paused} detail={p.detail!r} | read back {back} trades, restored flag {got[1].get('restored') if got else None}")
            del p, got
        finally:
            block.close(); block.unlink()
