"""Exercise the real observer stdin pipe, 5 Hz, with generated JSON and no market data."""
from datetime import datetime
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex import config
from apex.evidence_recorder import Recorder

DAY = "2026-12-30"
EXP = "2027-01-05"
BASE = int(datetime.fromisoformat(DAY+"T10:00:00+05:30").timestamp())
BOOKS = ("srPaper", "srPaperWeighted", "srLevel", "srAgree", "srTrap",
         "labExpansion", "labContinuation", "labProtection")


def generated(width, i, hz):
    t = BASE + i/hz
    pos = dict(id=2, src="apex_edge", key=f"NIFTY|OPT|{EXP}|25000|CE", rr="CE", expiry=EXP, strike=25000,
               trigger_t=BASE+3, t_in=BASE+3.2, qty=975, entry=100.25)
    heroes, depth = [], {}
    for j in range(width):
        k, rr = j//2, "PE" if j%2 else "CE"
        strike = 25000+(-(k+1)//2 if k%2 else k//2)*50
        bid = 100+(i%10)*.25
        heroes.append(dict(strike=strike, rr=rr, id=2+j, bid=bid, ask=bid+.25, bqty=4000, aqty=4000,
                           age_s=.05, depth_age_s=.05, depth_bid=bid, depth_bqty=4000, iv=15, ttq=10000+i*65,
                           delta=-.55 if j%2 else .55, vega=4, gamma=.001, theta=-.2))
        if j<8:
            depth[f"{strike}|{rr}"] = dict(stamp=t-.05, received=t-.05, volume=10000+i*65,
                bids=[[bid-l*.25, 4000, 20] for l in range(5)], asks=[[bid+.25+l*.25, 4000, 20] for l in range(5)])
    state = dict(mode="live", now=datetime.fromtimestamp(t,config.IST).strftime("%Y-%m-%d %H:%M:%S"),
        published_s=t, atm=25000, w0=EXP, reconnects=0, health=dict(lag_s=.1), feed="LIVE", phase="CTS",
        blackout=dict(on=False,gaps_today=0), conductor=dict(policy="pair",features=[]), champion="conductor",
        pos=pos if BASE+3.2<=t<BASE+8.2 else None, trades=[dict(pos, t_out=BASE+8.2, exit_trigger_t=BASE+8,
            exit=100.25, pnl_rs=0, why="synthetic exit")] if t>=BASE+8.2 else [],
        heroes=heroes, lot_size=65, slice_limit=1755, spot=24980, spot_range=dict(age=.1),
        fut_ltp=25000+i*.4, fut_age=.1, fut_trade_stamp_s=t-.1, fut_trade_age_s=.1,
        greek_age_s=.1, book=dict(capital_exact=100000))
    a = dict(day=DAY, made=t-.02, anchors=dict(day=DAY, expiry=EXP, generation=0,
              made=t-.02, context=dict(depth=depth)))
    return 2*i+2, json.dumps(state).encode(), json.dumps(a).encode() if i%hz==0 else None


def polled(recorder, proc, batch, waits):
    # Model a latest-state-only publisher. Never fill a missed publication
    # from the list. Its sequence number must manifest as a gap or rejection.
    from types import SimpleNamespace
    start = time.perf_counter()+Recorder.POLL_S
    backup = SimpleNamespace(helper=None, pending=None, next_check=math.inf)
    index = -1

    def read():
        nonlocal index
        slot = min(len(batch)-1, int(max(0, time.perf_counter()-start)*4))
        if slot <= index:
            return 0, None
        index = slot
        seq, data, backup.pending = batch[slot]
        if slot == len(batch)-1:
            recorder.done.set()
        return seq, data

    direct = recorder._send

    def send(*args):
        then = time.perf_counter()
        direct(*args)
        waits.append(round((time.perf_counter()-then)*1000,3))

    with patch.object(recorder,"_send",send),patch.object(recorder,"_offer",lambda data: None):
        recorder._poll_while_running(proc,SimpleNamespace(read=read),backup)


def trial(directory, width, poll):
    recorder = Recorder(lambda *args: None)  # Do not start the gateway or any reader.
    node, _ = Recorder.runtime()
    assert node
    folder = Recorder.directory()
    folder.mkdir()
    Recorder.public_dir().mkdir(parents=True)
    hz = 4 if poll else 5
    batch = [generated(width,i,hz) for i in range(12*hz+1)]
    cmd = Recorder.command(node)
    clock = directory / "clock.cjs"
    clock.write_text("const real = Date.now; Date.now=()=>real()+Number(process.env.TEST_SHIFT_MS);", encoding="ascii")
    cmd[1:1] = ["--require", str(clock)]
    env = Recorder.observer_env("235")
    assert "APEX_SR_PAPER" in env
    waits = []
    env["TEST_SHIFT_MS"] = str(BASE*1000-int(time.time()*1000))
    begin = time.perf_counter()
    flags = getattr(subprocess,"CREATE_NO_WINDOW",0) | getattr(subprocess,"BELOW_NORMAL_PRIORITY_CLASS",0)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE,stdout=subprocess.DEVNULL,env=env,
                          creationflags=flags) as proc:
        try:
            if poll:
                polled(recorder,proc,batch,waits)
            else:
                for i, packet in enumerate(batch):
                    time.sleep(max(0,begin+i*.2-time.perf_counter()))
                    started = time.perf_counter()
                    recorder._send(proc,*packet)
                    waits.append(round((time.perf_counter()-started)*1000,3))
            errors = proc.communicate(timeout=10)[1].decode()
            assert proc.returncode==0 and "paper accounts 8/8 verified" in errors,errors
        finally:
            if proc.poll() is None:
                recorder._terminate(proc)
    snap = json.loads((folder/"current.json").read_bytes())
    assert recorder.sent==snap["srObserver"]["publications"]==snap["premium"]["seen"]==snap["opportunity"]["publications"]==len(batch)
    assert snap["at"]==BASE+12 and snap["health"]["sequence"]==len(batch)*2
    for k in ["gaps","ageRejected","reordered","seqResets","inputRejected","failures","detailFailures","snapshotFailures"]:
        assert snap["health"][k]==0, k
    assert all(snap[k]["at"]==snap["at"] and not snap[k].get("disabled") for k in BOOKS)
    assert snap["srObserver"]["publicationGaps"]==snap["srObserver"]["gapCount"]==snap["srObserver"]["rejected"]==0
    assert snap["opportunity"]["interruptions"]==0
    rows = [json.loads(row) for row in (folder/(DAY+".jsonl")).read_bytes().splitlines()]
    stages = [v["stage"] for row in rows for v in row.get("vectors",[]) if not v.get("missing")]
    assert {"before","signal","fill","sale"}.issubset(stages), stages
    assert {math.floor(row["at"]-BASE) for row in rows}==set(range(13))
    peak = re.search(r"slowest publication (.*?)(?: · heap|\n)", errors)
    assert peak
    return dict(width=width,generated_only=True, poll=poll,serial="--single-threaded" in cmd,
                sent=recorder.sent,seen=snap["srObserver"]["publications"],
                books=len(BOOKS),gaps=0,stages=stages,rows=len(rows),worker_peak=peak[1],
                first_send_ms=waits[0],subsequent_send_median_ms=statistics.median(waits[1:]),
                subsequent_send_peak_ms=max(waits[1:]))


if __name__ == "__main__":
    for width in (8,150):
        with tempfile.TemporaryDirectory() as d, patch.object(config,"DATA_DIR",d), \
                patch.object(config,"STATIC_DIR",str(Path(d)/"static")), patch.object(config,"PORT",42006):
            print(json.dumps(trial(Path(d),width,"--poll" in sys.argv)),flush=True)
