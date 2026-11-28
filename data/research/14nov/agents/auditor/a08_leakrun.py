"""auditor a08: run leakcheck over other agents' generator files (read-only: a write guard blocks any file write outside
this folder; a generator that tries to write is reported, not run). Time-boxed. Writes leakrun.csv here."""
import os, sys, time, glob, builtins, io
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, leakcheck

AG = r"D:\ApexOptions\data\research\14nov\agents"
_open = builtins.open
_HERE = os.path.normcase(os.path.abspath(HERE))


class Blocked(Exception):
    pass


def guarded_open(file, mode="r", *a, **k):
    if isinstance(file, (str, bytes, os.PathLike)) and any(c in mode for c in "wax+"):
        p = os.path.normcase(os.path.abspath(os.fsdecode(file)))
        if not p.startswith(_HERE):
            raise Blocked(f"write to {file}")
    return _open(file, mode, *a, **k)


def _block(*a, **k):
    raise Blocked("write call")


builtins.open = guarded_open; io.open = guarded_open
pd.DataFrame.to_parquet = _block; pd.DataFrame.to_csv = _block; np.save = _block; np.savez = _block
os.replace = _block; os.rename = _block; os.remove = _block; os.unlink = _block

DAYS = ["2026-06-10", "2026-07-22", "2026-09-15"]
files = sorted(glob.glob(os.path.join(AG, "*", "gen_*.py")), key=os.path.getmtime, reverse=True)
files = [f for f in files if os.sep + "auditor" + os.sep not in f and os.sep + "_" not in f and not f.endswith("gen_lib.py")]
LIMIT_S = float(os.environ.get("AUD_LIMIT_S", 720))
t_all = time.time(); rows = []
for f in files:
    if time.time() - t_all > LIMIT_S:
        rows.append(dict(gen=os.path.relpath(f, AG), status="not run (time box)")); continue
    t0 = time.time()
    try:
        g = arena.load_gen(f)
        r = leakcheck.check(g, DAYS)
        st = "LEAK" if r["leaks"] else "ok"
        rows.append(dict(gen=os.path.relpath(f, AG), status=st, signals=r["signals_checked"], detail=str(r["leaks"])[:400], secs=round(time.time() - t0, 1)))
    except Blocked as e:
        rows.append(dict(gen=os.path.relpath(f, AG), status="not run (writes files)", detail=str(e)[:200]))
    except Exception as e:
        rows.append(dict(gen=os.path.relpath(f, AG), status="error", detail=f"{type(e).__name__}: {e}"[:200]))
    print(rows[-1]["gen"], rows[-1]["status"], rows[-1].get("signals"), rows[-1].get("secs"), flush=True)
builtins.open = _open; io.open = _open
R = pd.DataFrame(rows)
import json
with _open(os.path.join(HERE, "leakrun.json"), "w", encoding="utf-8") as fh:
    json.dump(rows, fh, indent=1, default=str)
print(R.status.value_counts().to_string())
