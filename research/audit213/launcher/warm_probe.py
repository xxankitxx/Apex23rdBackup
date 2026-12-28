"""Audit 213 (launcher): the engine's warm-restart file is a pickle. Can each Python read what the other wrote?
step 'read': read the real file of 24 Dec (written by the system Python), re-write it into this folder.
step 'back': read the copy the OTHER interpreter re-wrote. Read-only on data/."""
import os, pickle, sys, warnings
sys.path.insert(0, r"D:\ApexOptions")
HERE = os.path.dirname(os.path.abspath(__file__))
step, src, dst = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
import numpy as np
objs = []
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    with open(src, "rb") as f:
        while True:
            try:
                objs.append(pickle.load(f))
            except EOFError:
                break
def shape(o, d=0):
    if isinstance(o, dict):
        return {str(k): shape(v, d + 1) for k, v in list(o.items())[:400]} if d < 2 else f"dict({len(o)})"
    if isinstance(o, np.ndarray):
        return f"ndarray{o.shape}{o.dtype}:{float(np.nansum(o.astype(float))) if o.dtype.kind in 'fiub' else 'obj'}"
    if isinstance(o, (list, tuple)):
        return f"{type(o).__name__}({len(o)})"
    return type(o).__name__ if not isinstance(o, (int, float, str, bool, type(None))) else repr(o)[:40]
import json
sig = json.dumps([shape(o) for o in objs], sort_keys=True, default=str)
import hashlib
print(step, sys.executable.split(os.sep)[-3] if ".venv" in sys.executable else "system", "numpy", np.__version__,
      "| pickles read", len(objs), "| warnings", len(w), "| content signature", hashlib.sha1(sig.encode()).hexdigest()[:12])
if dst:
    with open(os.path.join(HERE, dst), "wb") as f:
        for o in objs:
            pickle.dump(o, f, protocol=5)
