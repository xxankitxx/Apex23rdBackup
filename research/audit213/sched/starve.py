"""Audit 213 "sched", question 4 and 5: does thread +2 on the engine loop starve the engine's other threads, can the
+2 thread wait on the GIL behind a default-level thread, and what does a normal-priority neighbour (gateway-like) see.

All stalls are WALL-CLOCK (time.perf_counter). Nothing here imports the engine, opens shared memory or writes data.

  orchestrator (normal class)  : starts competitors, the neighbour and the engine-like process, one run after another
  engine-like process          : ABOVE_NORMAL class, as run_apex.spawn gives the engine. Threads:
       E   the loop thread, inside apex.host_perf.live_dispatch("engine"): ~80 ms of pure-Python work in every 100 ms,
           in ~50 us slices; stall of a slice = its wall time minus the run's median slice
       B1  default level, every 20 ms, ~0.2 ms of pure-Python work            (speaker / publisher like)
       B2  default level, every 50 ms, ONE C call that keeps the GIL ~2 ms    (a json.dumps of a file saver)
           lateness = finish time minus (scheduled start + its own median work time)
  neighbour process G          : NORMAL class, every 20 ms ~1 ms of Python work (gateway like), same lateness measure
  competitors                  : 0 or 4 NORMAL-class processes spinning in Python
"""
import json
import os
import statistics
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RUN_S = 10.0
TAG = os.environ.get("STARVE_TAG", "")


def spin(n):
    x = 0
    for i in range(n):
        x += i * i
    return x


def calibrate(target_s):
    n = 200
    while True:
        t = time.perf_counter(); spin(n); d = time.perf_counter() - t
        if d > 0.002:
            break
        n *= 2
    best = min(_timed(n) for _ in range(30))
    return max(1, int(n * target_s / best))


def _timed(n):
    t = time.perf_counter(); spin(n); return time.perf_counter() - t


def periodic(period, work, stop, out, name):
    """Run work() every `period` s until stop. Records lateness of each finish against its schedule."""
    durs, late = [], []
    nxt = time.perf_counter() + period
    while not stop.is_set():
        d = nxt - time.perf_counter()
        if d > 0:
            time.sleep(d)
        t0 = time.perf_counter()
        work()
        t1 = time.perf_counter()
        durs.append(t1 - t0)
        late.append(t1 - nxt)
        nxt += period
        if t1 > nxt:                         # fell a whole period behind: count it once, do not pile up
            nxt = t1 + period
    med = statistics.median(durs) if durs else 0.0
    xs = sorted(x - med for x in late)
    ds = sorted(durs)
    skip = int(1.0 / period)                      # lateness after the first second, to rule out a start-up effect
    out[name] = dict(n=len(xs), work_ms=round(med * 1e3, 3), work_p99_ms=round(ds[int(len(ds) * .99) - 1] * 1e3, 3),
                     work_max_ms=round(ds[-1] * 1e3, 3),
                     max_after_1s_ms=round(max(x - med for x in late[skip:]) * 1e3, 3) if len(late) > skip else None,
                     max_ms=round(xs[-1] * 1e3, 3) if xs else None,
                     p99_ms=round(xs[int(len(xs) * .99) - 1] * 1e3, 3) if len(xs) > 100 else None,
                     over5=sum(x > .005 for x in xs), over20=sum(x > .020 for x in xs))


def engine_like():
    import ctypes
    import psutil
    sys.path.insert(0, ROOT)
    from apex.host_perf import live_dispatch
    k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = ctypes.c_void_p
    logs, out, stop = [], {}, threading.Event()
    if os.environ.get("STARVE_TIMER") == "1":    # own process only: ask Windows for a 1 ms timer tick for these 10 s
        ctypes.WinDLL("winmm").timeBeginPeriod(1)
    n_slice = calibrate(50e-6)
    n_b1 = calibrate(200e-6)
    blob = {"k%d" % i: [i, str(i) * 8, i * 1.5] for i in range(600)}
    n_dump = 1
    while True:                                  # size the C call to ~2 ms with the GIL held
        t = time.perf_counter()
        for _ in range(n_dump):
            json.dumps(blob)
        d = time.perf_counter() - t
        if d >= 0.002:
            break
        blob.update({"x%d_%d" % (len(blob), i): [i, "v" * 8, i * 1.5] for i in range(len(blob))})
    payload = blob
    slices_per_cycle = 1600                      # 1600 x 50 us = 80 ms
    res = {}

    def loop():
        with live_dispatch("engine", logs.append):
            res["level"] = k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
            walls, cyc_wall, start_late = [], [], []
            nxt = time.perf_counter()
            end = nxt + RUN_S
            pc = time.perf_counter
            while pc() < end:
                c0 = pc()
                start_late.append(c0 - nxt)
                t = c0
                for _ in range(slices_per_cycle):
                    spin(n_slice)
                    u = pc(); walls.append(u - t); t = u
                cyc_wall.append(t - c0)
                nxt += 0.100
                time.sleep(max(0.005, nxt - pc()))          # the engine's loop: 100 ms target, 5 ms minimum sleep
                if pc() > nxt:
                    nxt = pc()
            med = statistics.median(walls)
            xs = sorted(w - med for w in walls)
            res.update(slice_us=round(med * 1e6, 1), cycles=len(cyc_wall),
                       cycle_work_ms_median=round(statistics.median(cyc_wall) * 1e3, 2),
                       cycle_work_ms_max=round(max(cyc_wall) * 1e3, 2),
                       cycles_over_95ms=sum(c > .095 for c in cyc_wall),
                       stall_max_ms=round(xs[-1] * 1e3, 3), stall_top3_ms=[round(x * 1e3, 3) for x in xs[-3:]],
                       stalls_over_1ms=sum(x > .001 for x in xs), stalls_over_5ms=sum(x > .005 for x in xs),
                       start_late_max_ms=round(max(start_late) * 1e3, 3))
        res["level_after"] = k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))

    te = threading.Thread(target=loop, name="E")
    tb1 = threading.Thread(target=periodic, args=(0.020, lambda: spin(n_b1), stop, out, "B1"), name="B1")
    tb2 = threading.Thread(target=periodic, args=(0.050, lambda: json.dumps(payload), stop, out, "B2"), name="B2")
    c0 = psutil.Process().cpu_times()
    tb1.start(); tb2.start(); te.start()
    te.join(); stop.set(); tb1.join(); tb2.join()
    c1 = psutil.Process().cpu_times()
    print(json.dumps(dict(E=res, B1=out["B1"], B2=out["B2"], cls=psutil.Process().nice().name,
                          cpu_s=round((c1.user + c1.system) - (c0.user + c0.system), 2), log=logs)), flush=True)


def neighbour():
    out, stop = {}, threading.Event()
    n = calibrate(1e-3)
    t = threading.Thread(target=periodic, args=(0.020, lambda: spin(n), stop, out, "G"))
    t.start()
    sys.stdin.readline()                          # the orchestrator closes or writes stdin to end the run
    stop.set(); t.join()
    print(json.dumps(out["G"]), flush=True)


def competitor():
    while True:
        spin(100000)


def orchestrate(n_comp, reps):
    import psutil
    kids = []
    rows = []
    try:
        for rep in range(reps):
            for boost in ("1", "0"):
                env = dict(os.environ, APEX_LAUNCH_MODE="live", APEX_THREAD_BOOST=boost, APEX_PORT="9489",
                           APEX_DATA=os.path.join(HERE, "data_9489"), PYTHONUNBUFFERED="1")
                comps = [subprocess.Popen([sys.executable, "-B", __file__, "competitor"], cwd=HERE, env=env,
                                          stdin=subprocess.DEVNULL) for _ in range(n_comp)]
                g = subprocess.Popen([sys.executable, "-B", __file__, "neighbour"], cwd=HERE, env=env, text=True,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
                kids[:] = comps + [g]
                time.sleep(1.0)
                psutil.cpu_percent(None)
                e = subprocess.run([sys.executable, "-B", __file__, "engine"], cwd=HERE, env=env, text=True,
                                   capture_output=True, stdin=subprocess.DEVNULL, timeout=60,
                                   creationflags=subprocess.ABOVE_NORMAL_PRIORITY_CLASS)
                machine = psutil.cpu_percent(None)
                gout, _ = g.communicate("\n", timeout=20)
                for c in comps:
                    c.kill(); c.wait(10)
                kids[:] = []
                if e.returncode != 0:
                    print("engine-like failed:", e.stderr[-600:], flush=True)
                    continue
                r = json.loads(e.stdout.strip().splitlines()[-1])
                r.update(G=json.loads(gout.strip().splitlines()[-1]), competitors=n_comp, boost=boost, rep=rep + 1,
                         machine_cpu_pct=machine)
                rows.append(r)
                E = r["E"]
                print(f"comp={n_comp} boost={boost} rep={rep + 1} level={E['level']}->{E['level_after']} cls={r['cls'][:12]} "
                      f"machine={machine:.0f}% | E stall max {E['stall_max_ms']} ms top3 {E['stall_top3_ms']} >1ms {E['stalls_over_1ms']} "
                      f">5ms {E['stalls_over_5ms']} cycle med/max {E['cycle_work_ms_median']}/{E['cycle_work_ms_max']} ms "
                      f"over95 {E['cycles_over_95ms']}/{E['cycles']} | B1 late max {r['B1']['max_ms']} p99 {r['B1']['p99_ms']} "
                      f">5ms {r['B1']['over5']}/{r['B1']['n']} | B2 late max {r['B2']['max_ms']} >5ms {r['B2']['over5']}/{r['B2']['n']} "
                      f"work med/p99/max {r['B2']['work_ms']}/{r['B2']['work_p99_ms']}/{r['B2']['work_max_ms']} ms | B1 late max after 1 s {r['B1']['max_after_1s_ms']} | G late max {r['G']['max_ms']} p99 {r['G']['p99_ms']} >5ms {r['G']['over5']}/{r['G']['n']}",
                      flush=True)
    finally:
        for c in kids:
            try:
                c.kill(); c.wait(10)
            except Exception:
                pass
    with open(os.path.join(HERE, f"starve_{TAG}comp{n_comp}.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    print("children left:", [c.pid for c in kids if c.poll() is None], flush=True)


if __name__ == "__main__":
    role = sys.argv[1]
    if role == "engine":
        engine_like()
    elif role == "neighbour":
        neighbour()
    elif role == "competitor":
        competitor()
    else:
        orchestrate(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3)
