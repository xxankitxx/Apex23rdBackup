"""Audit 213 / bridge. Does a frame made from a REAL Engine.step() context pass the capture?
ChatGPT ran zero engine steps. Here: the real apex.engine_main.Engine in "sim" mode on port 9487 (its own
shared-memory names apex_*_p9487), a private empty data folder, a copy of the live instrument list, a
hand-filled quote table (no tape, no feed, no replay), a few steps at a fixed 10:00 clock, then
live_bridge.Producer.send(engine) after each step, exactly what Link.after_step does."""
import json, os, sys, time
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e11"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import numpy as np
from apex import config
assert config.PORT == 9487 and Path(config.DATA_DIR).resolve() == data.resolve() and config.SHM_TABLE.endswith("_p9487")
from apex.table import Table, StateBlob
reg = json.loads(Path("D:/ApexOptions/data/instruments.json").read_bytes())
for it in reg["items"]:
    it.pop("token", None); it.pop("depth_token", None)
Path(config.INSTRUMENTS_JSON).parent.mkdir(parents=True, exist_ok=True)
Path(config.INSTRUMENTS_JSON).write_text(json.dumps(reg), encoding="utf-8")
t = Table(create=True); blob = StateBlob(create=True)
try:
    clock = int(datetime(2026, 12, 28, 10, 0, 0, tzinfo=config.IST).timestamp() * 1e9)
    t.set("now_ns", clock); t.set("reg_version", int(reg.get("version") or 1))
    rows = t.rows
    for it in reg["items"]:
        i = it["id"]; k = it["kind"]
        px = {"opt": 100.0, "fut": 25005.0, "spot": 25000.0, "vix": 13.5}.get(k, 1000.0)
        if k in ("fut", "spot") and not it["key"].startswith("NIFTY|"): px = 55000.0
        rows["ltp"][i] = px
        for f, v in (("bid", px - 0.5), ("ask", px + 0.5), ("high", px + 5), ("low", px - 5), ("open", px), ("close", px), ("ttq", 1000), ("oi", 5000)):
            if f in rows.dtype.names: rows[f][i] = v
        rows["recv_ns"][i] = clock - 50_000_000
        if "ltt" in rows.dtype.names: rows["ltt"][i] = clock / 1e9 - 0.2
        rows["seq"][i] = 2
    from apex import engine_main
    from apex.engine_main import Engine
    from research.audits.doc210 import live_bridge as B
    t0 = time.perf_counter()
    eng = Engine(t, blob, "sim")
    eng.load_registry()
    print(f"engine built in {time.perf_counter() - t0:.1f} s wall; items {len(eng.items)}, options {len(eng.opts)}", flush=True)
    link = object.__new__(B.Link)
    B.Producer.__init__(link, bytearray(B.HEADER + B.STRIDE * 4))
    from types import SimpleNamespace as NS
    said = []
    link.proc, link.birth, link.check_at, link.log = NS(poll=lambda: None), time.monotonic_ns(), 0., said.append
    eng._shadow24 = link
    sizes = []
    for n in range(25):
        clock += 100_000_000
        t.set("now_ns", clock)
        for it in reg["items"]:
            rows["recv_ns"][it["id"]] = clock - 20_000_000
        w = time.perf_counter()
        ok = eng.tick_nopublish()
        step_ms = 1e3 * (time.perf_counter() - w)
        B.put(link.buf, B.HEART, time.monotonic_ns())
        link.after_step(eng, ok, time.perf_counter())
        if n in (0, 1, 2) or link.paused or not ok:
            print(f"step {n + 1}: ok={ok} step {step_ms:.0f} ms | books {len(eng.books)} day {eng.day} | ctx keys {len(eng.ctx)} risk_only={eng.ctx.get('risk_only')} "
                  f"| link paused={link.paused} frames={link.seq} detail={link.detail!r} log={said}", flush=True)
        if link.paused:
            break
        if link.seq:
            got = B.read_one(link.buf)
            if got: sizes.append(len(B.dumps(got[1])))
    print(f"RESULT: {link.seq} frames from real engine steps accepted, paused={link.paused}, fault={B.ERROR.get(B.get(link.buf, B.FAULT))}, "
          f"detail={link.detail!r}; json sizes first {sizes[:1]} then min {min(sizes[1:] or [0])} max {max(sizes[1:] or [0])}", flush=True)
    print("tracked books:", len(link.capture.tracked or []), "| trades in tracked books:", sum(len(b.trades) for _, b, _ in (link.capture.tracked or [])))
finally:
    try:
        from apex.engine import paper
        getattr(paper, "flush", lambda: None)()
    except Exception:
        pass
    for o in (t, blob):
        try:
            o.shm.close(); o.shm.unlink()
        except Exception as exc:
            print("close:", type(exc).__name__, exc)
