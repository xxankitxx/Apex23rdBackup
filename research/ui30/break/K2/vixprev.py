# K2-19: does the engine's table hold yesterday's close of the VIX? Private table, temporary data folder, the recorded packets of 24 December; no engine, nothing written.
import gzip, json, os, shutil, sys, tempfile, datetime as dt
TMP = tempfile.mkdtemp(prefix="k2vix_"); os.environ["APEX_DATA"] = TMP; os.environ["APEX_PORT"] = "8862"; sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
from apex import feed_core
from apex.table import Table
tab = Table(create=True, name=f"k2_vix_{os.getpid()}"); IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
def vix_prev(items, snap):                       # the proposed line of Engine.publish()
    return next((round(float(snap["close"][it["id"]]), 2) for it in items if it["kind"] == "vix" and snap["close"][it["id"]] > 0), None)
try:
    for part, stops in (("2026-12-24.jsonl.gz", ["08:46", "09:14", "09:16", "10:14"]), ("2026-12-24.p2.jsonl.gz", ["12:51"])):
        by = items = None
        with gzip.open("D:/ApexOptions/data/ticks/" + part, "rb") as fh:
            for l in fh:
                if l.startswith(b'{"k":"reg"'): items = json.loads(l)["d"]; by = feed_core.Registry.tokens_from_items(items); continue
                if by is None or not l.startswith(b'{"k":"p"'): continue
                i = l.index(b'"t":') + 4; ns = int(l[i:l.index(b",", i)]); hm = dt.datetime.fromtimestamp(ns / 1e9, IST).strftime("%H:%M")
                if b"INDIA VIX" in l[:70] or b"NIFTY 50\"" in l[:70]: feed_core.apply_packet(tab, by, json.loads(l)["d"], ns)
                if stops and hm >= stops[0]:
                    s = tab.snapshot(); v = next(it["id"] for it in items if it["kind"] == "vix"); print(hm, "VIX", round(float(s["ltp"][v]), 2), "vix_prev with the line:", vix_prev(items, s)); stops.pop(0)
                    if not stops: break
finally:
    try: tab.close()
    except Exception as e: print("close:", type(e).__name__, e)
    try: tab.unlink()
    except Exception: pass
    shutil.rmtree(TMP, ignore_errors=True)
