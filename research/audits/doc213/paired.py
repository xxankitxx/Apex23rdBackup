"""Compare Doc 212's frozen producer and the current one in the same process.

No feed, signals, simulated clock advances, tapes or orders. Use --reverse
for BAAB rather than ABBA. Both halves use the same input object each time.
"""
import argparse
import ctypes
import hashlib
import importlib.util
from importlib.machinery import SourceFileLoader
import json
from multiprocessing import shared_memory
from pathlib import Path
import time
from unittest.mock import patch

from research.audits.doc210 import benchmark_handoff as bench


def original():
    path = Path(__file__).with_name("before.py.txt")
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "1650a72c6609c4b667b5f7c62c00cbac4b83783f3beadcd450310da0d4b88a87":
        raise ValueError("Doc 212 reference has changed")
    name = "research.audits.doc210.prior"
    spec = importlib.util.spec_from_loader(name, SourceFileLoader(name, str(path)))
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    return prior


def check(e, ring, np, reverse):
    old = original()
    slabs = []
    try:
        for module in (old, ring):
            slabs.append(shared_memory.SharedMemory(create=True, size=module.SIZE))
        ring.initialize(slabs[1].buf)
        send = [m.Producer(b.buf) for m, b in zip((old, ring), slabs)]
        sample = bench._cycle_reader()
        k = ctypes.WinDLL("kernel32")
        k.GetCurrentThread.restype = ctypes.c_void_p
        thread = ctypes.c_void_p(k.GetCurrentThread())
        assert k.GetThreadPriority(thread) == 0
        result = {}
        count = 3600
        order = (1, 0) if reverse else (0, 1)
        for n, scenario in enumerate(("unchanged", "changing")):
            times = np.zeros((2, count))
            cycles = times.copy()
            for j in range(count):
                if not j % 3:
                    e.last_greeks += .3
                    if n:
                        for key, values in e.greek.items():
                            e.greek[key] = dict(values, iv=10+j+key/100)
                if not j % 10:
                    e.ctx["pred"].cur = e.ctx["pred"].cur.copy()
                for which in (order if j % 4 in (0, 3) else order[::-1]):
                    # Select each condition's actual level outside the timer.
                    level = which * 2
                    assert k.SetThreadPriority(thread, level)
                    assert k.GetThreadPriority(thread) == level
                    writer = send[which]
                    before = sample()
                    start = time.perf_counter_ns()
                    writer.send(e)
                    elapsed = time.perf_counter_ns() - start
                    cc = sample() - before
                    times[which, j] = elapsed / 1e6
                    cycles[which, j] = cc
                    assert not writer.paused
                one = old.read_one(slabs[0].buf)
                two = ring.read_one(slabs[1].buf)
                assert one == two and one[0] == n*count + j + 1
                time.sleep(.001)
            result[scenario] = {}
            for idx, label in enumerate(("before", "after")):
                result[scenario][label] = dict(
                    n=count, ms=np.percentile(times[idx], [50, 95, 99, 99.9, 100]).round(5).tolist(),
                    cycles=np.percentile(cycles[idx], [50, 95, 99]).round().tolist(),
                    over5=int((times[idx] > 5).sum()))
        print(json.dumps(result))
    finally:
        if "thread" in locals():
            k.SetThreadPriority(thread, 0)
        for block in slabs:
            block.close()
            block.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    with patch.object(bench, "_transport", lambda e, r, np: check(e, r, np, args.reverse)):
        bench.measure(transport=True, priority=True, process_only=True)
