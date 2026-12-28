"""Audit 213 / books: does the engine-side "Shadow 24" handoff (research/audits/doc210/live_bridge.py, Producer.send,
called from apex/engine_main.py _run_loop after every live step) change anything the live books or accounts own?
A fake engine with the real 171 paper books and the 16 real pool accounts (ChatGPT's own fixture) is given flat,
pending, owned, holding and closed states; every book, account and the step's context are fingerprinted before and
after each send. Also times the send. No feed, no engine loop, no tape, private data folder, nothing written."""
import os, sys, time
from collections import deque
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__))
priv = os.path.join(HERE, "tmp", "doc210", "hook")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT)
import numpy as np
from apex import config as C
from research.audits.doc210.test_live_session import observation
from research.audits.doc210.test_isolated import proposal, CALL, PUT, NOW
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.rules import PROFILES

def fp(o, seen=None, depth=0):
    seen = set() if seen is None else seen
    if o is None or isinstance(o, (bool, int, str, bytes)): return o
    if isinstance(o, float): return repr(o)
    if isinstance(o, np.generic): return repr(o.item())
    if isinstance(o, np.ndarray): return ("nd", o.dtype.str, o.shape, o.tobytes())
    if id(o) in seen or depth > 12: return ("seen", type(o).__name__)
    seen.add(id(o))
    if isinstance(o, dict): return ("d", tuple((repr(k), fp(v, seen, depth + 1)) for k, v in o.items()))
    if isinstance(o, (list, tuple, deque)): return (type(o).__name__, tuple(fp(v, seen, depth + 1) for v in o))
    if isinstance(o, (set, frozenset)): return ("s", tuple(sorted(repr(v) for v in o)))
    if callable(o) and not hasattr(o, "__dict__"): return ("fn", getattr(o, "__name__", "?"))
    if hasattr(o, "__dict__"): return ("o", type(o).__name__, fp(vars(o), seen, depth + 1))
    return ("r", type(o).__name__)

def state(e):
    return {"books": {n: fp(vars(b)) for n, b in e.books.items()},
            "accounts": {n: fp(vars(a)) for n, a in e.shadow_conductors.items()},
            "ctx": fp({k: v for k, v in e.ctx.items()}), "greek": fp(e.greek), "opts": fp(e.opts), "key": fp(e.key),
            "gates": fp(e.gates)}

def changed(a, b):
    out = []
    for part in a:
        if isinstance(a[part], dict):
            out += [f"{part}.{n}" for n in a[part] if a[part][n] != b[part].get(n)]
        elif a[part] != b[part]: out.append(part)
    return out

e = observation()
print("books in the fake engine:", len(e.books), "| pool accounts watched:", len(e.shadow_conductors),
      "| live_books(day):", C.live_books(e.day))
buf = bytearray(B.HEADER + B.STRIDE * 8); w = B.Producer(buf); bad = []
def send(label):
    s0 = state(e); w.send(e)
    if w.paused: raise SystemExit(f"{label}: capture stopped: {B.ERROR[B.get(buf, B.FAULT)]} {w.detail}")
    got = B.read_one(buf); d = changed(s0, state(e)); bad.extend(d)
    print(f"  {label}: frame {got[0]}, {len(B.dumps(got[1]))} bytes of book news + {len(got[2])} bytes of quotes, "
          f"books in the frame {len(got[1]['updates'])}, engine things changed by the send: {d or 'none'}")
send("1 all flat (first frame)")
pe = proposal(CALL)
for n in ("apex_edge", "spot_orb45", "fade60"): e.books[n].ctl["pending_entry"] = dict(pe)
live = e.books["conductor"]; live.ctl["owner"] = dict(book="apex_edge", t=NOW, key=CALL)
p4 = e.books["conductor_p4"]; p4.pos = dict(key=PUT, src="spot_orb45", t_in=NOW - 60, qty=975, entry=101.0, rr="PE", time_in="10:59:00")
p4.trades.append(dict(key=CALL, src="apex_edge", t_in=NOW - 900, t_out=NOW - 600, qty=975, entry=100.0, exit=104.0,
                      net_rs=3500.0, fees_rs=120.0, reason="target", capital_after=103500.0)); p4.capital = 103500.0
send("2 pending on the pair's two sources and fade60, live account owned, conductor_p4 holding + 1 closed trade")
e._shadow24_faults = {"pred note"}                      # a report-only fault: must not stop anything
send("3 a report-only fault is waiting")
for n in ("apex_edge", "spot_orb45", "fade60"): e.books[n].ctl.clear()
live.ctl.clear(); p4.pos = None
send("4 back to flat")
print("READ-ONLY: yes" if not bad else f"NOT READ-ONLY: {sorted(set(bad))}")
# cost of one send on the engine's thread, this machine, now (other audit jobs are running, so read the middle value)
ts = []
for j in range(3000):
    if j % 3 == 0: e.last_greeks += .3                 # Greeks refreshed every third step, as in ChatGPT's own benchmark
    t = time.perf_counter_ns(); w.send(e); ts.append((time.perf_counter_ns() - t) / 1e6); B.put(buf, B.TAIL, w.seq)
if w.paused: raise SystemExit("timing run stopped")
print("3000 sends, ms: middle %.4f, 99th %.4f, worst %.4f" % tuple(np.percentile(ts, [50, 99, 100])))
