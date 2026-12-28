"""Audit 213 "sched": the feed's read-loop wrap against the REAL installed engineio / socketio / SDK classes.

Offline. Only websocket.create_connection is replaced (by a stub socket); socket.socket.connect raises, so
nothing can reach the network. Run through driver.py, which starts this file the way run_apex.spawn starts
the feed (same interpreter, ABOVE_NORMAL creation flag, APEX_LAUNCH_MODE=live, own APEX_DATA and APEX_PORT).
"""
import collections
import ctypes
import json
import os
import queue
import socket
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
assert os.environ.get("APEX_PORT") == "9489" and os.environ.get("APEX_DATA", "").startswith(HERE), "own port / data only"
assert os.environ.get("APEX_LAUNCH_MODE") == "live"

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" | " + str(detail) if detail else ""), flush=True)


def no_network(*a, **k):
    raise AssertionError("network use attempted")


socket.socket.connect = no_network
socket.create_connection = no_network

k32 = ctypes.WinDLL("kernel32")
k32.GetCurrentThread.restype = ctypes.c_void_p


def prio():
    return k32.GetThreadPriority(ctypes.c_void_p(k32.GetCurrentThread()))


import io
import urllib.request
import zipfile


def _empty_zip(*a, **k):                    # the SDK downloads its security master at import; give it an empty zip instead
    buf = io.BytesIO()
    zipfile.ZipFile(buf, "w").close()
    buf.seek(0)
    return buf


urllib.request.urlopen = _empty_zip

import psutil
import engineio
import websocket
from engineio import packet as eio_packet
from breeze_connect import breeze_connect as bc
from apex import feed_breeze, host_perf

LOGS = []
feed_breeze.log = LOGS.append
before_class = psutil.Process().nice().name
host_perf.ensure_live_priority("apex.feed_breeze", LOGS.append)       # what feed_breeze.main() does first
after_class = psutil.Process().nice().name
ok("process class after ensure_live_priority", after_class == "ABOVE_NORMAL_PRIORITY_CLASS",
   f"{before_class} -> {after_class}; log={LOGS[-1:]}")

orig_read = engineio.Client._read_loop_websocket
orig_recv = engineio.Client._receive_packet
ok("install_sync_dispatch returns True", feed_breeze.install_sync_dispatch() is True)
w_read, w_recv = engineio.Client._read_loop_websocket, engineio.Client._receive_packet
ok("both methods replaced on the class the SDK uses", w_read is not orig_read and w_recv is not orig_recv,
   f"read={w_read.__qualname__} recv={w_recv.__qualname__}")
for _ in range(3):
    feed_breeze.install_sync_dispatch()
ok("wrap not stacked by repeated installs", engineio.Client._read_loop_websocket is w_read
   and engineio.Client._receive_packet is w_recv)


class Stub:
    """Stands in for websocket-client's WebSocket. recv() blocks on a queue; an exception object is raised."""
    made = []

    def __init__(self):
        self.q = queue.Queue()
        self.sent = []
        self.connected = True
        self.q.put('0{"sid":"eio%d","upgrades":[],"pingInterval":25000,"pingTimeout":20000}' % len(Stub.made))
        Stub.made.append(self)

    def recv(self):
        item = self.q.get()
        if isinstance(item, BaseException):
            self.connected = False
            raise item
        return item

    def send(self, data):
        self.sent.append(data)
        if isinstance(data, str) and data.startswith("40"):           # Socket.IO CONNECT -> server accepts it
            self.q.put('40{"sid":"sio"}')

    send_binary = send

    def settimeout(self, t):
        self.timeout = t

    def close(self):
        self.connected = False
        self.q.put(websocket.WebSocketConnectionClosedException("closed by client"))


websocket.create_connection = lambda *a, **k: Stub()

SEEN = []


def on_message(sock_self, data):                                       # the feed's hook() replaces this same attribute
    SEEN.append((data, threading.get_ident(), prio()))


bc.SocketEventBreeze.on_message = on_message


class FakeBreeze:
    user_id = "audit-user"
    session_key = "audit-not-a-real-key"
    sio_rate_refresh_handler = None


def pump(stub, n, tag):
    for i in range(n):
        if i % 500 == 250:
            stub.q.put("2")                                            # Engine.IO PING from the server
        stub.q.put('42["stock",' + json.dumps([f"{tag}", i]) + "]")


def wait(cond, s=8.0):
    end = time.monotonic() + s
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(0.01)
    return False


def session(label, expect_prio, breeze=None, n=3000):
    """One connection through the feed's own connect_stream(), n ticks, checks order / thread / level / pong."""
    breeze = breeze or FakeBreeze()
    SEEN.clear()
    made = len(Stub.made)
    h = feed_breeze.connect_stream(breeze, wait_timeout=5)
    stub = Stub.made[made]
    eio = h.sio.eio
    ok(f"{label}: connect_stream connected, client is engineio.Client", h.sio.connected and type(eio) is engineio.Client)
    h.watch(["4.1!1"])                                                 # SDK subscribe path: registers 'stock', emits join
    pump(stub, n, label)
    got = wait(lambda: len(SEEN) >= n)
    data = [d for d, _, _ in SEEN]
    threads = {t for _, t, _ in SEEN}
    levels = collections.Counter(p for _, _, p in SEEN)
    ok(f"{label}: {n} ticks delivered in order on one thread", got and data == [[label, i] for i in range(n)]
       and len(threads) == 1, f"got={len(SEEN)} threads={len(threads)}")
    ok(f"{label}: read thread level inside the tick handler == {expect_prio}", set(levels) == {expect_prio}, dict(levels))
    ok(f"{label}: read thread is engineio's own read_loop_task", threads == {eio.read_loop_task.ident})
    ok(f"{label}: every PING answered with PONG", wait(lambda: stub.sent.count("3") == n // 500 + (1 if n % 500 > 250 else 0)),
       f"pongs={stub.sent.count('3')} join_sent={any('join' in str(s) for s in stub.sent)}")
    return h, stub, breeze


# 1. first connection, boost on
h1, s1, br = session("c1", 2)
ok("log has the verified line", any("websocket scheduling verified base 12" in m for m in LOGS), LOGS[-2:])

# 2. the server drops the socket; python-socketio reconnects by itself on the SAME client object
SEEN.clear()
made = len(Stub.made)
s1.q.put(websocket.WebSocketConnectionClosedException("server went away"))
ok("c1 drop: socketio reconnected by itself (same client, new read thread)", wait(lambda: len(Stub.made) > made and h1.sio.connected, 12),
   f"stubs={len(Stub.made)}")
s2 = Stub.made[-1]
pump(s2, 2000, "c2")
wait(lambda: len(SEEN) >= 2000)
ok("c2 (library reconnect): 2000 ticks in order, one thread, level 2",
   [d for d, _, _ in SEEN] == [["c2", i] for i in range(2000)] and {p for _, _, p in SEEN} == {2}
   and len({t for _, t, _ in SEEN}) == 1, f"got={len(SEEN)} levels={collections.Counter(p for _, _, p in SEEN)}")
ok("wrap still the same function after reconnect", engineio.Client._read_loop_websocket is w_read)

# 3. the feed's own reconnect: drop_stream, then connect_stream builds a NEW SDK client
old_thread = h1.sio.eio.read_loop_task
ok("drop_stream returns True and the old read thread ends", feed_breeze.drop_stream(br) is True
   and wait(lambda: old_thread is None or not old_thread.is_alive()))
h3, s3, _ = session("c3", 2, br)
feed_breeze.drop_stream(br)

# 4. log() raising inside live_dispatch must not stop the read loop
def bad_log(msg):
    raise RuntimeError("log is broken")


feed_breeze.log = bad_log
h4, s4, br4 = session("c4 log raises", 2)
feed_breeze.drop_stream(br4)
feed_breeze.log = LOGS.append

# 5. the kernel32 setup failing must not stop the read loop
real_windll = host_perf.C.WinDLL


def no_dll(*a, **k):
    raise OSError("kernel32 unavailable")


host_perf.C.WinDLL = no_dll
h5, s5, br5 = session("c5 WinDLL raises", 0)
feed_breeze.drop_stream(br5)
host_perf.C.WinDLL = real_windll
ok("c5 logged the unavailable warning", any("websocket scheduling unavailable (OSError)" in m for m in LOGS), LOGS[-1:])

# 6. the switch
os.environ["APEX_THREAD_BOOST"] = "0"
h6, s6, br6 = session("c6 APEX_THREAD_BOOST=0", 0)
feed_breeze.drop_stream(br6)
ok("c6 logged 'unchanged by request'", any("websocket scheduling unchanged by request" in m for m in LOGS))
del os.environ["APEX_THREAD_BOOST"]

# 7. level restored on normal return and on an exception out of the wrapped loop (called on a thread of mine)
class Boom(Exception):
    pass


def direct(raise_it):
    out = {}

    def body():
        c = engineio.Client()
        c.state = "connected"
        c.write_loop_task = None                                       # loop body is skipped, tail runs
        if raise_it:
            c._trigger_event = lambda *a, **k: (_ for _ in ()).throw(Boom("from the loop"))
        out["before"] = prio()
        try:
            w_read(c)
            out["raised"] = None
        except BaseException as e:
            out["raised"] = type(e).__name__
        out["after"] = prio()
    t = threading.Thread(target=body)
    t.start(); t.join(10)
    return out


r = direct(False)
ok("direct call: level 0 before and after a normal return", r == {"before": 0, "raised": None, "after": 0}, r)
r = direct(True)
ok("direct call: exception passes through unchanged, level restored", r == {"before": 0, "raised": "Boom", "after": 0}, r)

alive = [t.name for t in threading.enumerate() if t is not threading.main_thread() and t.is_alive() and not t.daemon]
bad = [n for n, c, _ in RESULTS if not c]
print(f"SUMMARY python={sys.version.split()[0]} exe={sys.executable} engineio={engineio.__version__ if hasattr(engineio, '__version__') else '?'} "
      f"checks={len(RESULTS)} failed={len(bad)} {bad} non-daemon threads left={alive}", flush=True)
os._exit(1 if bad else 0)
