"""Generated expiry-day quotes only. No app launcher, login, recording input or orders."""
from datetime import datetime
import gzip
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time


def packets(config, table, registry, count):
    from apex.feed_core import Recorder, apply_packet
    # TICKS_DIR normally ignores APEX_DATA. Refuse to use the project directory.
    assert Path(config.TICKS_DIR).parent == Path(config.DATA_DIR)
    recorder = Recorder("synthetic")
    before = int(table.c("msgs"))
    started = time.perf_counter()
    try:
        for j in range(count):
            ns = 1797914400000000000 + j * 100000
            raw = ["4.1!1", 25200, 25201, 25210, 25190, 0, 25200, 650, 25202, 650,
                   1, 25200, 100000, 0, j+1, 1000, 1000, 0, 0, 0, 0, ns//10**9, 25100]
            if j % 5 == 4:
                raw = ["4.2!1", 0, [[25200-k,650,10,0,25202+k,650,10,0] for k in range(5)]]
            assert apply_packet(table, registry.by_token, raw, ns) == 0
            recorder.put("p", ns, raw)
        elapsed = time.perf_counter() - started
    finally:
        recorder.stop()
    assert not recorder.th.is_alive() and recorder.dropped == 0
    assert int(table.c("msgs")) - before == count
    # Audit the generated file for loss, reordering, missing trailer or duplication.
    with gzip.open(recorder.path, "rt", encoding="utf8") as f:
        assert json.loads(next(f))["k"] == "meta"
        for j in range(count):
            row = json.loads(next(f))
            assert row["k"] == "p" and row["t"] == 1797914400000000000 + j * 100000
        trailer = json.loads(next(f))["d"]
        assert trailer["end"] and trailer["dropped"] == 0 and trailer["lines"] == count+2
        assert not f.read()
    return dict(ordered=count, dropped=recorder.dropped, generated_per_s=round(count/elapsed))


def engine(steps, burst):
    from apex import config, engine_main, audio, universe
    from apex.engine import learning, paper
    from apex.feed_core import Registry
    from apex.table import StateBlob, Table
    import numpy as np
    day = "2026-12-22"
    assert config.SUMMIT_LIVE_PARALLEL and config.PAPER_ONLY and config.FILL_NEXT_PRINT
    assert Path(config.DATA_DIR) == work
    config.TICKS_DIR = str(work/"ticks")
    Path(config.TICKS_DIR).mkdir()
    Path(learning.STATE).write_text('{"champion":"conductor"}', encoding="utf8")
    audio.play = lambda *a, **kw: None
    reg = Registry()
    reg.add("NIFTY|FUT", "fut", "NIFTY", "4.1!1", depth=True, depth_token="4.2!1")
    reg.add("NIFTY|SPOT", "spot", "NIFTY", "4.1!2", seg="eq")
    for idx, name in enumerate(("BANKNIFTY","FINNIFTY")):
        reg.add(name+"|SPOT", "spot", name, f"4.1!{3+idx}", seg="eq")
        reg.add(name+"|FUT", "fut", name, f"4.1!{5+idx}")
    prices = [25240.,25230.,52000.,52020.,24500.,24520.]
    for week, band in enumerate((config.WEEKLY_BAND,config.NEXTWEEK_BAND)):
        expiry = ("2026-12-22","2026-12-29")[week]
        for x in range(-band,band+1):
            k = 25250+x*50
            for right,rr,sign in (("call","CE",1),("put","PE",-1)):
                reg.add(f"NIFTY|OPT|{expiry}|{k}|{rr}", "opt", "NIFTY", f"4.1!{len(prices)+1}",
                        k,right,expiry,week=week,rr=rr,depth=abs(x)<=2)
                prices.append(max(0,(25240-k)*sign) + (70+week*80)*math.exp(-.24*abs(x)))
    for name,(wn,wb,wf,tag,group) in universe.STOCKS.items():
        reg.add(name+"|EQ","eq",name,f"4.1!{len(prices)+1}",seg="eq",wn=wn,wb=wb,wf=wf,tag=tag,grp=group)
        prices.append(1000.+len(prices))
    table = Table(create=True,name=f"apex166_{os.getpid()}")
    blob = StateBlob(create=True,name=f"apex166_b_{os.getpid()}")
    try:
        reg.save(table)
        table.set("feed_state",5)
        eng = engine_main.Engine(table,blob,"sim")
        eng.load_registry()
        now = datetime.fromisoformat(day+"T10:00:00").replace(tzinfo=config.IST).timestamp()
        r = table.rows[:len(prices)]
        r["ltp"] = prices
        r["close"] = np.array(prices)*.997
        r["bqty"] = r["aqty"] = 5000
        r["bq"] = r["aq"] = 5000
        r["oi"] = 100000
        times = []
        for j in range(230+steps):
            stamp = now+j/10
            ns = int(stamp*1e9)
            table.set("now_ns",ns)
            r["recv_ns"] = r["depth_ns"] = ns
            r["ttq"] = 65*(j+100)
            r["ltt"] = stamp
            r["ltp"][:2] = np.array(prices[:2])+math.sin(j/17.)
            r["bid"],r["ask"] = r["ltp"]-.05,r["ltp"]+.05
            r["apx"][:] = r["ask"][:,None]+np.arange(5)*.05
            r["bpx"][:] = r["bid"][:,None]-np.arange(5)*.05
            t0 = time.perf_counter_ns()
            eng.step()
            if j%5 == 0:
                eng.publish()
            if j==0:
                cold = round((time.perf_counter_ns()-t0)/1e6,3)
            if j>=230:
                times.append((time.perf_counter_ns()-t0)/1e6)
        assert not eng.guard.on and not eng._err_t, eng._err_t
        assert sum(x["active"] for x in eng._conductor_view()["parallel"]) == 4
        assert paper.save_flush()
        result = dict(steps=steps,rows=len(prices),startup_ms=cold,over_100ms=sum(x>=100 for x in times),
                      ms=dict(zip(("p50","p95","p99","max"),np.percentile(times,[50,95,99,100]).round(3))))
        if burst:
            result.update(packets(config, table, reg, burst))
        print("RESULT",json.dumps(result))
    finally:
        for obj in (blob,table):
            obj.close()
            obj.unlink()


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[3]).resolve()
    sys.path.insert(0,str(root))
    for key in list(os.environ):
        if key.startswith("APEX_"):
            del os.environ[key]
    work = Path(tempfile.mkdtemp(prefix="apex166-private-"))
    os.environ.update(APEX_SUMMIT_LIVE="entry_plan_pressure",APEX_DATA=str(work),
                      APEX_RESEARCH=str(work/"research"), APEX_PORT="32763", PYTEST_CURRENT_TEST="synthetic",
                      OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    engine(int(sys.argv[2]) if len(sys.argv)>2 else 800, int(sys.argv[3]) if len(sys.argv)>3 else 20000)
