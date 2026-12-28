"""Monday's page path on a recorded session: the REAL gateway, the REAL recorder and observer worker, the real shared
table and state blob, on my own port. Only the engine and the feed are replaced, by a player of the rig's recorded
publications at real speed. argv: TREE TAPE START_HHMMSS MINUTES [second TREE to restart the gateway from, AFTER_MIN]"""
import gzip, json, os, pathlib, subprocess, sys, time
from datetime import datetime
TREE, TAPE, AT, MINUTES = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
SILENT = float(os.environ.get("K6_SILENT", 0))          # seconds at the start in which no engine and no feed exists yet
TREE2, AFTER = (sys.argv[5], float(sys.argv[6])) if len(sys.argv) > 6 else (None, None)
K6 = pathlib.Path(__file__).resolve().parent
RIG = pathlib.Path(os.environ.get("K6_RIG") or K6.parents[1] / "rig")
W = pathlib.Path(os.environ["K6_RUN"]); W.mkdir(parents=True, exist_ok=True)
PORT = 9466
os.environ.update(APEX_PORT=str(PORT), APEX_DATA=str(W / "data"), APEX_LAUNCH_MODE="live", PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
sys.path.insert(0, TREE)
from apex import config
config.SHM_TABLE, config.SHM_STATE = 'k6_reh_table', 'k6_reh_state'
from apex.table import StateBlob, Table
head = json.load(open(RIG / "tape" / TAPE / "head.json", encoding="utf-8"))
day = head["day"]
T0 = datetime.fromisoformat(f"{day}T{AT[:2]}:{AT[2:4]}:{AT[4:]}").replace(tzinfo=config.IST).timestamp()
OFF = time.time() - T0
now = lambda: time.time() - OFF
def patch(old, d):
    if d[0] == 0: return d[1]
    if d[0] == 1:
        o = {k: v for k, v in (old or {}).items() if k not in d[2]}
        for k, v in d[1].items(): o[k] = patch(o.get(k), v)
        return o
    a = list(old)
    for i, v in d[1].items(): a[int(i)] = patch(a[int(i)], v)
    return a
def rows():
    s, f = None, {}
    for start, name in head["minutes"]:
        for line in gzip.open(RIG / "tape" / TAPE / (name + ".gz"), "rt", encoding="utf-8").read().split("\n"):
            if not line: continue
            r = json.loads(line)
            if r.get("s"): s = patch(s, r["s"])
            if r.get("f"):
                f = dict(f)
                for k, v in r["f"].items(): f[k] = patch(f.get(k), v)
            yield r["t"], s, f
json.dump(dict(version=1, items=head["items"]["items"]), open(config.INSTRUMENTS_JSON, "w", encoding="utf-8"))
shim = W / "clock_shift.cjs"
shim.write_text(f"'use strict';const R=Date,O={OFF*1000};global.Date=class extends R{{constructor(...a){{a.length?super(...a):super(R.now()-O);}}static now(){{return Math.floor(R.now()-O);}}}};\n", "utf-8")
json.dump(dict(offset_ms=OFF * 1000, day=day), open(W / "offset.json", "w"))
tab, blob = Table(create=True), StateBlob(create=True)
tab.set("reg_version", 1); tab.set("feed_state", 2)
def start_gateway(tree):
    log = open(W / "gateway_out.log", "a", encoding="utf-8")
    print(f"{time.strftime('%H:%M:%S')} gateway from {tree}", flush=True)
    return subprocess.Popen([sys.executable, "-B", str(K6 / "gw_shift.py"), str(OFF), str(shim)], cwd=tree, env=dict(os.environ, K6_OBS_NORMAL="1"), stdout=log, stderr=log)
gw = start_gateway(TREE)
key = {it["key"]: it["id"] for it in head["items"]["items"]}
def put(i, ltp, bid, ask, bq=0, aq=0, ttq=0):
    if i is None or not ltp: return
    c = tab.col
    tab.begin(i)
    for k, v in (("ltp", ltp), ("bid", bid or ltp), ("ask", ask or ltp), ("bqty", bq or 0), ("aqty", aq or 0), ("ttq", ttq or 0)): c[k][i] = v
    tab.end(i, int(now() * 1e9))
end, n, wrote, restarted, late = time.time() + MINUTES * 60, 0, {}, False, 0.0
live = lambda tree: pathlib.Path(tree) / "apex/static/live"
cur = TREE
try:
    for t, s, f in rows():
        if t < T0 - 1 + SILENT: continue
        while now() < t:
            if n or not SILENT: tab.set("engine_hb_ns", int(now() * 1e9)); tab.set("feed_hb_ns", int(now() * 1e9))
            if gw.poll() is not None:
                print(f"{time.strftime('%H:%M:%S')} gateway ended with code {gw.returncode}: starting it again", flush=True); gw = start_gateway(cur)
            time.sleep(min(0.1, max(0.0, t - now())))
        late = max(late, now() - t)
        if time.time() > end: break
        if TREE2 and not restarted and time.time() > end - MINUTES * 60 + AFTER * 60:
            restarted, cur = True, TREE2
            gw.terminate(); gw.wait(20); time.sleep(2); gw = start_gateway(cur); wrote = {}
        blob.write_state(s)
        tab.set("engine_hb_ns", int(now() * 1e9)); tab.set("feed_hb_ns", int(now() * 1e9))
        for h in s.get("heroes") or []:
            put(h.get("id"), h.get("ltp") or h.get("bid"), h.get("bid"), h.get("ask"), h.get("bqty"), h.get("aqty"), h.get("ttq"))
        for e in s.get("eq") or []: put(e.get("id"), e.get("ltp"), None, None)
        put(key.get("NIFTY|FUT"), s.get("fut_ltp"), s.get("fut_bid"), s.get("fut_ask")); put(key.get("NIFTY|SPOT"), s.get("spot"), None, None)
        for k, v in f.items():
            if wrote.get(k) is not v:
                wrote[k] = v; p = live(cur) / f"{k}_{PORT}.json"; tmp = p.with_suffix(".tmp")
                tmp.write_text(json.dumps(v), "utf-8")
                for _ in range(20):
                    try: os.replace(tmp, p); break
                    except OSError: time.sleep(0.01)
        n += 1
        if n % 240 == 0: print(f"{time.strftime('%H:%M:%S')} session {datetime.fromtimestamp(now(), config.IST).strftime('%H:%M:%S')} publications {n} pos {(s.get('pos') or {}).get('src')} latest behind {late:.2f} s", flush=True); late = 0.0
finally:
    gw.terminate()
    try: gw.wait(20)
    except Exception: gw.kill()
    for x in (tab, blob): x.close(); x.unlink()
    print(f"{time.strftime('%H:%M:%S')} ended, {n} publications", flush=True)
