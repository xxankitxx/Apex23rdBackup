"""Private generated check. Arguments are the earlier live.py and output json file."""
import json
import hashlib
import sys
from pathlib import Path
from multiprocessing.shared_memory import SharedMemory
from uuid import uuid4
import importlib.util

sys.path.insert(0, str(Path.cwd()))
from apex.forecast_lab import live
import numpy as np

def compare(before, current):
    name = "private_lab243_" + uuid4().hex
    assert name != current.config.SHM_TABLE
    owner = SharedMemory(name, create=True, size=current.TABLE_BYTES)
    try:
        ctrl = np.zeros(1, dtype=current.CTRL_DTYPE)
        ctrl["magic"] = current.MAGIC
        owner.buf[:ctrl.nbytes] = ctrl.tobytes()
        rows = np.zeros(current.config.MAX_ROWS, dtype=current.ROW_DTYPE)
        rows["seq"], rows["ltp"], rows["ttq"], rows["recv_ns"] = 2, 102, 930, 1000
        rows["seq"][2] = 3
        owner.buf[current.CTRL_BYTES:current.TABLE_BYTES] = rows.tobytes()
        source = bytes(owner.buf)
        evidence = {}
        for key, mod in (("baseline",before), ("updated",current)):
            (ctrl,snap), err = mod.read_table(name)
            assert err is None and source == bytes(owner.buf)
            other = np.arange(len(rows)) != 2
            assert snap[other].tobytes() == rows[other].tobytes()
            r = snap[2]
            evidence[key] = dict(sha256=hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest(),
                                 seq=int(r["seq"]), recv_ns=int(r["recv_ns"]), price=float(r["ltp"]),
                                 ttq=None if np.isnan(r["ttq"]) else int(r["ttq"]),
                                 other_rows_exact=int(other.sum()), source_unchanged=True)
        assert evidence["baseline"]["seq"] == 3 and evidence["updated"]["seq"] == 0
        assert evidence["updated"]["ttq"] is None and evidence["updated"]["recv_ns"] == 0
        return evidence
    finally:
        owner.close()
        owner.unlink()

if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("apex.forecast_lab.before",sys.argv[1])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = json.dumps(compare(module,live), indent=2, allow_nan=False)
    Path(sys.argv[2]).write_text(text+"\n",encoding="utf-8")
    print(text)
