"""Time only the handoff of one repeated static snapshot. No feed, ticks or tape."""
import os
import gc
from pathlib import Path
from multiprocessing import shared_memory
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch


def _consumer(name, copies):
    """Check the bytes in a private ring. No strategies or market clocks run."""
    from . import live_bridge as ring
    block = shared_memory.SharedMemory(name=name, create=False, track=False)
    try:
        buf = block.buf
        ring.put(buf, ring.HEART, time.monotonic_ns())
        deadline = time.monotonic() + 30.
        first = None
        seen = 0
        while seen < copies:
            if time.monotonic() > deadline or ring.get(buf, ring.FAULT):
                raise RuntimeError("Incomplete transport check")
            packet = ring.read_one(buf)
            if not packet:
                time.sleep(.0005)
                continue
            seq, row, raw = packet
            if not seen:
                first = raw
                assert len(row["registry"]["opts"]) == 150 and len(row["registry"]["eq"]) == 50
            assert raw == first and seq == seen + 1 and len(row["pred"][-1]) == 150
            assert ("greek" in row) == (seen % 3 == 0)
            seen += 1
        print(f"Validated {seen} messages, {seen // ring.SLOTS} logical queue wraps.")
    finally:
        block.close()


def _cycle_reader():
    """Windows' cumulative thread cycle count. Timing diagnostics only."""
    if os.name != "nt":
        return lambda: 0
    import ctypes
    api = ctypes.WinDLL("kernel32")
    current = api.GetCurrentThread
    current.restype = ctypes.c_void_p
    thread = current()
    cycles = ctypes.c_ulonglong()
    read = api.QueryThreadCycleTime
    read.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong))
    ptr = ctypes.byref(cycles)

    def sample():
        return cycles.value if read(thread, ptr) else 0
    return sample


def _transport(e, ring, np):
    copies = 15 * ring.SLOTS
    block = shared_memory.SharedMemory(create=True, size=ring.SIZE)
    child = None
    sample = _cycle_reader()
    garbage = []
    def note_gc(phase, info):
        if phase == "start":
            garbage.append(i)
    try:
        buf = block.buf
        ring.initialize(buf)
        writer = ring.Producer(buf)
        flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        child = subprocess.Popen([sys.executable, "-B", "-m", __spec__.name, "--receive", block.name, str(copies)],
                                 stdin=subprocess.DEVNULL, creationflags=flags)
        deadline = time.monotonic() + 12
        while not ring.get(buf, ring.HEART):
            if child.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError("Private consumer failed to start")
            time.sleep(.005)
        times, cycles = [], []
        backlog = 0
        i = -1
        gc.callbacks.append(note_gc)
        for i in range(copies):
            if i % 3 == 0:
                e.last_greeks += .3
            if i % 10 == 0:
                e.ctx["pred"].cur = e.ctx["pred"].cur.copy()
            before = sample()
            t = time.perf_counter_ns()
            writer.send(e)
            elapsed = time.perf_counter_ns() - t
            cycles.append(sample() - before)
            times.append(elapsed/1e6)
            if writer.paused:
                raise RuntimeError(ring.ERROR[ring.get(buf, ring.FAULT)])
            backlog = max(backlog, writer.seq - ring.get(buf, ring.TAIL))
            # Wall-clock pacing only. No market timestamps advance.
            time.sleep(.001)
        assert child.wait(timeout=10) == 0
        assert ring.get(buf, ring.HEAD) == ring.get(buf, ring.TAIL) == copies
        print("Peak items pending", backlog, "sender ms p50/p95/p99/max", np.percentile(times, [50,95,99,100]))
        print("Median / p99 sender CPU cycles", np.percentile(cycles, [50, 99]), "GC events", len(garbage))
        print("Top 4 (copy, wall ms, cycles, GC, first logical wrap, Greeks, forecasts):",
              [(int(j)+1, round(times[j],4), cycles[j], bool(j in garbage), bool(j<ring.SLOTS),
                bool(j%3==0), bool(j%10==0)) for j in np.argsort(times)[-4:][::-1]])
    finally:
        if note_gc in gc.callbacks:
            gc.callbacks.remove(note_gc)
        if child and child.poll() is None:
            child.terminate()
            child.wait(timeout=5)
        block.close()
        block.unlink()


def measure(transport=False, priority=False, *, process_only=False):
    if "apex.config" in sys.modules:
        raise RuntimeError("Use a fresh interpreter")
    with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ):
        for name in list(os.environ):
            if name.startswith("APEX_"):
                del os.environ[name]
        data = Path(directory) / "doc210" / "measurement"
        os.environ.update(APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                          APEX_PORT="18781", APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
        import numpy as np
        from . import live_bridge as ring
        from .test_live_session import observation

        e = observation()
        e.key = {"NIFTY|FUT": 0, "NIFTY|SPOT": 151}
        e.spot_id = 151
        e.domino.eq_ids = np.arange(152, 202)
        e.domino.eq_w = np.full(50, .02)
        e.opts, e.greek = [], {}
        for j in range(150):
            i = j + 1
            strike, side = 23200 + (j // 2) * 50, ("CE", "PE")[j % 2]
            key = f"NIFTY|OPT|{e.w0}|{strike}|{side}"
            e.key[key] = i
            e.opts.append(dict(key=key, id=i, expiry=e.w0, strike=strike, rr=side, week=0))
            e.greek[i] = dict(vega=10., gamma=.02, delta=.62 if side == "CE" else -.38,
                              iv=12.7, theta_min=-.21)
        snap = e.ctx["entry_snap"]
        snap[3:151] = snap[2]
        e.ctx["pred"].cur = {(o["strike"], j % 2): dict(edge=1., edge_cal=2.)
                              for j, o in enumerate(e.opts)}
        if transport:
            if priority:
                if os.name != "nt":
                    raise RuntimeError("Windows only")
                import psutil
                from apex.host_perf import ensure_live_priority, live_dispatch
                # Only this disposable sender process, never another PID.
                with patch.dict(os.environ, APEX_LAUNCH_MODE="live"):
                    ensure_live_priority("apex.engine_main", lambda msg: print("Sender probe:", msg))
                    assert psutil.Process().nice() == psutil.ABOVE_NORMAL_PRIORITY_CLASS
                    if process_only:  # diagnostic controls the thread independently
                        return _transport(e, ring, np)
                    with live_dispatch("engine", print):
                        return _transport(e, ring, np)
            return _transport(e, ring, np)
        buf = bytearray(ring.SIZE)
        writer = ring.Producer(buf)
        samples = []
        for j in range(1200):
            if j % 3 == 0:
                e.last_greeks += .3
            start = time.perf_counter_ns()
            writer.send(e)
            samples.append((time.perf_counter_ns() - start) / 1e6)
            # Deliberately exclude consumer cost from this microbenchmark.
            ring.put(buf, ring.TAIL, writer.seq)
        if writer.seq != len(samples) or writer.paused:
            raise RuntimeError("Static handoff failed")
        print("1200 sends in ms, p50 / p95 / p99 / max:", np.percentile(samples, [50, 95, 99, 100]))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--receive":
        _consumer(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1:] in ([], ["--transport"], ["--transport", "--priority"]):
        measure("--transport" in sys.argv, "--priority" in sys.argv)
    else:
        raise SystemExit("Optional flags --transport [--priority]")
