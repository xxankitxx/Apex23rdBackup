"""Verify process priorities through the actual Python redirector. No app launch."""
import json
import os
import subprocess
import sys
import tempfile
import psutil

import run_apex


_PROBE = """
import ctypes, json, os, psutil, sys, threading
from unittest.mock import patch
from apex.host_perf import ensure_live_priority, live_dispatch
proc = psutil.Process()
before = proc.nice()
log = []
ensure_live_priority(sys.argv[1], log.append)
k = ctypes.WinDLL("kernel32")
k.GetCurrentThread.restype = ctypes.c_void_p
def priority():
    return k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
role = {"apex.engine_main":"engine", "apex.feed_breeze":"websocket"}.get(sys.argv[1], "other")
original = priority()
with live_dispatch(role, log.append):
    during = priority()
assert priority() == original
with patch.dict(os.environ, APEX_THREAD_BOOST="0"), live_dispatch(role, log.append):
    assert priority() == original
count = 0
if role == "websocket":
    import engineio
    from engineio import packet
    from apex import feed_breeze
    from concurrent.futures import ThreadPoolExecutor
    assert hasattr(engineio.Client, "_read_loop_websocket")
    seen = []
    def stub(client, connection):
        assert priority() == during
        owner = threading.get_ident()
        for i in range(5000):
            client._receive_packet(packet.Packet(packet.MESSAGE, str(i)))
        assert seen == [(str(i), owner) for i in range(5000)]
        seen.clear()
        if connection == 0:
            raise ConnectionResetError("test disconnect")
        return connection
    engineio.Client._read_loop_websocket = stub
    feed_breeze.log = lambda *_: None
    assert feed_breeze.install_sync_dispatch()
    client = engineio.Client()
    client.on("message", lambda msg: seen.append((msg,threading.get_ident())))
    def read(connection):
        assert priority() == original
        try:
            assert client._read_loop_websocket(connection) == connection == 1
        except ConnectionResetError:
            assert connection == 0
        finally:
            assert priority() == original
    for connection in (0,1):
        with ThreadPoolExecutor(1) as pool:
            pool.submit(read,connection).result(timeout=8)
            count += 5000
print(json.dumps([before.name, proc.nice().name, log, original, during, priority(), count]))
"""


def check():
    if os.name != "nt":
        raise SystemExit("Windows only")
    with tempfile.TemporaryDirectory() as folder:
        for role, mode in (("apex.engine_main", "live"), ("apex.feed_breeze", "live"),
                           ("apex.gateway", "live"), ("apex.engine_main", "check"),
                           ("research.audits.doc210.live_worker", "live")):
            companion = role.endswith("live_worker")
            flags = (subprocess.BELOW_NORMAL_PRIORITY_CLASS if companion
                     else run_apex.spawn_flags(role, mode))
            result = subprocess.run([sys.executable, "-B", "-c", _PROBE, role],
                                    # The thread boost is off unless asked for (28 Dec): ask for it here.
                                    env=dict(run_apex.child_env(mode, folder), APEX_THREAD_BOOST="1"),
                                    cwd=run_apex.ROOT, stdin=subprocess.DEVNULL, timeout=12,
                                    capture_output=True, text=True, check=True,
                                    creationflags=flags | subprocess.CREATE_NO_WINDOW)
            before, after, log, original, during, restored, count = json.loads(result.stdout)
            live = role in run_apex.LIVE_FIRST and mode == "live"
            expected = "ABOVE_NORMAL_PRIORITY_CLASS" if live else before
            if companion:
                expected = "BELOW_NORMAL_PRIORITY_CLASS"
            print(role, mode, before, "->", after, "thread", (original, during, restored), "messages", count)
            assert after == expected and bool(log) == live, (role, after, log)
            assert original == restored == 0
            assert during == (2 if live and len(psutil.Process().cpu_affinity()) >= 4 else 0)
            assert count == (10000 if role == "apex.feed_breeze" else 0)


if __name__ == "__main__":
    check()
