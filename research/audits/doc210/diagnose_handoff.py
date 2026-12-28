"""Windows x64 dispatch probe. Static bytes only, no engine ticks or recordings."""
from contextlib import contextmanager, ExitStack
import ctypes as C
import gc
import json
from multiprocessing import shared_memory
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from time import perf_counter_ns as now, sleep
from unittest.mock import patch


@contextmanager
def dispatch():
    # Windows SDK PERFORMANCE_DATA v1, 32-byte prefix and 16 16-byte counters.
    # No system tracing, hardware counters or changes to Windows policy.
    k = C.WinDLL("kernel32")
    k.GetCurrentThread.restype = C.c_void_p
    k.EnableThreadProfiling.argtypes = [C.c_void_p, C.c_ulong, C.c_ulonglong, C.POINTER(C.c_void_p)]
    handle = C.c_void_p()
    data = C.create_string_buffer(288)
    struct.pack_into("<HB", data, 0, 288, 1)
    rc = k.EnableThreadProfiling(k.GetCurrentThread(), 1, 0, C.byref(handle))
    if rc:
        raise C.WinError(rc)
    try:
        def sample():
            rc = k.ReadThreadProfilingData(handle, 1, data)
            if rc:
                raise C.WinError(rc)
            switches, reason, cycles = struct.unpack_from("<IQQ", data, 4)
            return switches, reason, cycles, k.GetCurrentProcessorNumber()
        yield sample
    finally:
        rc = k.DisableThreadProfiling(handle)
        if rc:
            raise C.WinError(rc)


def receive(name, copies, path, changing, poll):
    from . import live_bridge as ring
    shm = shared_memory.SharedMemory(name=name, create=False, track=False)
    try:
        buf = shm.buf
        gaps = []
        first = None
        last = now()
        deadline = last + 90_000_000_000
        ring.put(buf, ring.HEART, last)
        beat = last
        seen = 0
        while seen < copies:
            t = now()
            if t - beat >= 1_000_000_000:
                ring.put(buf, ring.HEART, t)
                beat = t
            if t - last > max(3_000_000, poll*1e9 + 2_000_000):
                gaps.append((last, t))
            last = t
            if t > deadline or ring.get(buf, ring.FAULT):
                raise RuntimeError("No more packets")
            packet = ring.read_one(buf)
            if packet is None:
                sleep(poll)
                continue
            seq, row, raw = packet
            if first is None:
                first = raw
            assert seq == seen + 1
            if changing:
                assert raw[:-8] == first[:-8] and struct.unpack_from("<Q", raw, -8)[0] == seq
                if "greek" in row:
                    assert len(row["greek"]) == 150
                    assert all(v["iv"] == 10 + seen + int(k)/100 for k,v in row["greek"].items())
            else:
                assert raw == first
            assert len(row["pred"][-1]) == 150 and len(raw) == 204800
            assert ("greek" in row) == (seen % 3 == 0)
            seen += 1
        Path(path).write_text(json.dumps([seen, gaps]))
    finally:
        shm.close()


def run(e, ring, np, path, copies, control, pause, warm, options):
    block = shared_memory.SharedMemory(create=True, size=ring.SIZE)
    child = None
    gcs = []
    i = -1
    def on_gc(phase, info):
        if phase == "start":
            gcs.append(i)
    try:
        buf = block.buf
        if not control:
            ring.initialize(buf)
        if options.with_poll:
            writer = object.__new__(ring.Link)
            ring.Producer.__init__(writer, buf)
            writer.check_at, writer.birth, writer.log = 0., now(), print
        else:
            writer = ring.Producer(buf)
        encode = writer.capture.encode
        encoded = 0
        def split(eng):
            nonlocal encoded
            out = encode(eng)
            encoded = now()
            return out
        writer.capture.encode = split
        if warm:
            for offset in range(ring.HEADER, ring.SIZE, 4096):
                buf[offset] = 0
        if not control:
            child = subprocess.Popen([sys.executable, "-B", "-m", __spec__.name, "--receive",
                                      block.name, str(copies), str(path), str(int(options.changing)),
                                      str(options.poll_ms/1000)],
                                     stdin=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                     creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
            deadline = now() + 12_000_000_000
            while not ring.get(buf, ring.HEART):
                if child.poll() is not None or now() >= deadline:
                    raise RuntimeError("Consumer startup failed")
                sleep(.005)
            if options.with_poll:
                writer.proc = child

        rows = []
        backlog = 0
        with ExitStack() as stack:
            k = C.WinDLL("kernel32")
            k.GetCurrentThread.restype = C.c_void_p
            thread = C.c_void_p(k.GetCurrentThread())
            if options.deployed:
                from apex.host_perf import live_dispatch
                # The live setting is opt-in since Doc 214. Exercise it only
                # on this disposable sender when --deployed was requested.
                stack.enter_context(patch.dict(os.environ, APEX_LAUNCH_MODE="live", APEX_THREAD_BOOST="1"))
                stack.enter_context(live_dispatch("engine", print))
                assert k.GetThreadPriority(thread) == 2
            if options.boost:
                prev = k.GetThreadPriority(thread)
                assert k.SetThreadPriority(thread, options.boost)
                stack.callback(k.SetThreadPriority, thread, prev)
            if options.qos:
                state = (C.c_ulong*3)(1,1,0)
                assert k.SetThreadInformation(thread, 3, state, C.sizeof(state))
            if options.timer:
                win = C.WinDLL("winmm")
                assert win.timeBeginPeriod(1) == 0
                stack.callback(win.timeEndPeriod, 1)
            if options.ideal is not None:
                prev = k.SetThreadIdealProcessor(thread, options.ideal)
                assert prev >= 0
                stack.callback(k.SetThreadIdealProcessor, thread, prev)
            if options.prefer:
                ids = list(map(int, options.prefer.split(",")))
                assert k.SetThreadSelectedCpuSets(thread, (C.c_ulong*len(ids))(*ids), len(ids))
                stack.callback(k.SetThreadSelectedCpuSets, thread, None, 0)
            sample = stack.enter_context(dispatch())
            raw = memoryview(e.ctx["entry_snap"]).cast("B")
            gc.callbacks.append(on_gc)
            for i in range(copies):
                if options.changing:
                    struct.pack_into("<Q", raw, -8, i+1)
                    if i % 3 == 0:
                        for key, values in e.greek.items():
                            e.greek[key] = dict(values, iv=10+i+key/100)
                if i % 3 == 0:
                    e.last_greeks += .3
                if i % 10 == 0:
                    e.ctx["pred"].cur = e.ctx["pred"].cur.copy()
                s, _, c, cpu = sample()
                a = now()
                if control:
                    # Matched Python compute without any serialization, copy or IPC.
                    sum(range(5300))
                    encoded = now()
                    sum(range(4300))
                elif options.with_poll:
                    writer.after_step(e, True, a/1e9)
                else:
                    writer.send(e)
                b = now()
                t, reasons, cycles, cpu2 = sample()
                if writer.paused:
                    error = ring.ERROR[ring.get(buf, ring.FAULT)]
                    detail = f"sent={writer.seq}, received={ring.get(buf, ring.TAIL)}"
                    if child and child.poll() is not None:
                        detail += " " + child.stderr.read().decode("utf8", "replace")
                    raise RuntimeError(f"{error}: {detail}")
                backlog = max(backlog, writer.seq - ring.get(buf, ring.TAIL))
                rows.append((a, b, encoded, t-s, reasons, cycles-c, cpu, cpu2))
                sleep(pause)
        if options.deployed:
            assert k.GetThreadPriority(thread) == 0
        gc.callbacks.remove(on_gc)
        gaps = []
        if child:
            if child.wait(timeout=6) != 0:
                raise RuntimeError("Consumer failed")
            count, gaps = json.loads(path.read_text())
            assert ring.get(buf, ring.HEAD) == ring.get(buf, ring.TAIL) == count == copies
        elapsed = np.array([(b-a)/1e6 for a,b,*_ in rows])
        from collections import Counter
        stats = dict(copies=copies, control=control, warm=warm, sleep_ms=pause*1000,
                     ideal=options.ideal, prefer=options.prefer, timer=options.timer,
                     boost=options.boost, qos=options.qos, changing=options.changing,
                     deployed=options.deployed, first_slot_prepared=not control,
                     verified_frames=0 if control else count,
                     prepare_us=np.percentile([(r[2]-r[0])/1000 for r in rows], [50,99]).round(2).tolist(),
                     publish_us=np.percentile([(r[1]-r[2])/1000 for r in rows], [50,99]).round(2).tolist(),
                     start_cpu=dict(Counter(r[6] for r in rows)),
                     max_wake_ms=round(max(((r[0]-old[1])/1e6 for old,r in zip(rows,rows[1:])),default=0),3),
                     peak_backlog=backlog, gc=len(gcs), switches=sum(r[3] for r in rows),
                     cpu_moves=sum(r[6]!=r[7] for r in rows), peer_long_pauses=len(gaps),
                     poll_ms=options.poll_ms, with_poll=options.with_poll, load=options.load,
                     max_internal_us=ring.get(buf, ring.MAX_NS)/1000,
                     late_from_zero_work=ring.get(buf, ring.LATE),
                     milliseconds=np.percentile(elapsed, [50,95,99,99.9,100]).round(5).tolist(),
                     cycles=np.percentile([r[5] for r in rows], [50,99,100]).round(0).tolist())
        slow = []
        for j,(a,b,mid,sw,mask,cc,c1,c2) in enumerate(rows):
            if elapsed[j] < 1.:
                continue
            peer = max((min(b,y)-max(a,x) for x,y in gaps if x < b and y > a), default=0)
            slow.append(dict(index=j+1, ms=round((b-a)/1e6,4), preparation=round((mid-a)/1e6,4),
                             publication=round((b-mid)/1e6,4), cycles=cc, switches=sw,
                             reason=hex(mask), cpu=[c1,c2], gc=j in gcs, peer_gap_ms=round(peer/1e6,4)))
        stats.update(over_1ms=len(slow), over_5ms=sum(x["ms"]>5 for x in slow))
        print(json.dumps(stats))
        for row in sorted(slow, key=lambda x: -x["ms"])[:5]:
            print(json.dumps(row))
        return dict(stats=stats, slow=slow)
    finally:
        if on_gc in gc.callbacks:
            gc.callbacks.remove(on_gc)
        if child and child.poll() is None:
            child.terminate()
            child.wait(timeout=5)
        if child:
            child.stderr.close()
        block.close()
        block.unlink()


@contextmanager
def contention(folder, workers):
    # Bound normal-priority contention to this probe. Windows venv shims can
    # inherit different launch classes, so the worker checks its own class.
    stop = Path(folder)/"stop"
    children = []
    try:
        for j in range(workers):
            children.append(subprocess.Popen([sys.executable, "-B", "-m", __spec__.name,
                                              "--busy", str(stop), str(j)], stdin=subprocess.DEVNULL,
                                             creationflags=subprocess.CREATE_NO_WINDOW | subprocess.NORMAL_PRIORITY_CLASS))
        deadline = now() + 10_000_000_000
        while not all(stop.with_suffix(f".{j}").exists() for j in range(workers)):
            if now() > deadline or any(p.poll() is not None for p in children):
                raise RuntimeError("Failed to start isolated load")
            sleep(.01)
        yield
        if any(p.poll() is not None for p in children):
            raise RuntimeError("Load exited early")
    finally:
        stop.touch()
        for p in children:
            p.wait(timeout=10)


def busy(stop, index):
    import psutil
    assert psutil.Process().nice() == psutil.NORMAL_PRIORITY_CLASS
    stop.with_suffix("." + index).touch()
    deadline = now() + 75_000_000_000
    while now() < deadline and not stop.exists():
        sum(range(250000))


def main():
    import argparse
    from . import benchmark_handoff as bench
    parser = argparse.ArgumentParser()
    parser.add_argument("--copies", type=int, default=4800)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--warm", action="store_true")
    parser.add_argument("--ideal", type=int)
    parser.add_argument("--prefer")
    parser.add_argument("--timer", action="store_true")
    parser.add_argument("--boost", type=int, choices=[1,2])
    parser.add_argument("--qos", action="store_true")
    parser.add_argument("--changing", action="store_true", help="Sequence sentinels, no tick or clock")
    parser.add_argument("--deployed", action="store_true", help="Use actual live_dispatch on the test sender")
    parser.add_argument("--with-poll", action="store_true", help="Include Link health checks, full 95 ms available")
    parser.add_argument("--poll-ms", type=float, default=.5)
    parser.add_argument("--load", type=int, default=0, choices=range(5))
    parser.add_argument("--pause-ms", type=float, default=1.)
    parser.add_argument("--out", type=Path)
    options = parser.parse_args()
    if options.deployed and options.boost:
        raise ValueError("Use either the deployed helper or a manual scheduling control")
    if options.poll_ms <= 0 or (options.with_poll and options.control):
        raise ValueError("Poll interval must be positive. Control has no receiver.")
    if os.name != "nt" or sys.maxsize <= 2**32 or not 1 <= options.copies <= 50000 or options.pause_ms < 0:
        raise ValueError("Requires Windows x64 and a bounded positive copy count")
    result = None
    with tempfile.TemporaryDirectory() as folder:
        def diagnostic(e, ring, np):
            nonlocal result
            with contention(folder, options.load):
                result = run(e, ring, np, Path(folder)/"peer.json", options.copies, options.control,
                             options.pause_ms/1000, options.warm, options)
        with patch.object(bench, "_transport", diagnostic):
            bench.measure(transport=True, priority=True, process_only=True)
    if options.out:
        with options.out.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--receive"]:
        receive(sys.argv[2], int(sys.argv[3]), sys.argv[4], bool(int(sys.argv[5])), float(sys.argv[6]))
    elif sys.argv[1:2] == ["--busy"]:
        busy(Path(sys.argv[2]), sys.argv[3])
    else:
        main()
