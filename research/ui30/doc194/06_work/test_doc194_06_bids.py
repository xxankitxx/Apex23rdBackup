import importlib.util, sys, json, pathlib, numpy as np
ROOT = pathlib.Path("D:/ApexOptions"); sys.path.insert(0, str(ROOT))
import apex.engine
from apex.table import ROW_DTYPE
def load(p):
    sp = importlib.util.spec_from_file_location("apex.engine._doc194", p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def run(p):
    now = 1_797_827_425; snap = np.zeros(2, dtype=ROW_DTYPE)
    for c in ("recv_ns", "depth_ns"): snap[c] = now * 10**9 - 10**8
    snap["ltt"] = now - 1; snap["ltp"] = 100; snap["bid"] = 100; snap["ask"] = 101; snap["bqty"] = 65; snap["aqty"] = 65
    snap["bpx"][1][:5] = [100, 99.9, 99.8, 0, np.nan]; snap["bq"][1][:5] = [65, 130, 650, 0, 5]
    st = {"heroes": [{"id": 0, "key": "A"}, {"id": 1, "key": "B"}], "eq": [], "pos": {"key": "B"}}
    load(p).attach_quotes(st, snap, now, None, None, None); json.dumps(st, allow_nan=False); return st
new = run(ROOT / "research/ui30/doc194/06_work/fix/apex/engine/dashboard_evidence.py")
assert "bids" not in new["heroes"][0] and new["heroes"][1]["bids"] == [[100., 65], [99.9, 130], [99.8, 650]]
old = run(ROOT / "apex/engine/dashboard_evidence.py"); assert "bids" not in old["heroes"][1]
print("ok: held row only, plain numbers, present code publishes none")
