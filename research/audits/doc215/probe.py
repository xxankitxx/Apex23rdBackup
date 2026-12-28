"""Isolated same-priority Windows sender test. Generated values, no market clock."""
import argparse
import csv
import gzip
import hashlib
from importlib.machinery import SourceFileLoader
import importlib.util
import json
import os
from pathlib import Path
from contextlib import ExitStack
from multiprocessing import shared_memory
from time import perf_counter_ns as ns, sleep
from unittest.mock import patch
import ctypes
import gc

from research.audits.doc210 import benchmark_handoff as bench
from research.audits.doc210.diagnose_handoff import dispatch, contention


def original():
    path = Path(__file__).with_name("before.py.txt")
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "d1d2f0a4b7629a0179dd76e26eaabb3b17885174605339cd9fabac8207ccc02b":
        raise ValueError("Reference differs from frozen pre-change sender")
    name = "research.audits.doc210.pre215"
    spec = importlib.util.spec_from_loader(name, SourceFileLoader(name, str(path)))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Clock:
    """Use the sender's existing three internal timestamps, never a line tracer."""
    def __init__(self):
        self.stamps = [0, 0, 0]
        self.index = 0
        self.active = self.collected = False

    def perf_counter_ns(self):
        stamp = ns()
        self.stamps[self.index] = stamp
        self.index += 1
        return stamp

    def collection(self, phase, info):
        if self.active and phase == "start":
            self.collected = True


COLS = "frame greek forecast total_ns prep_ns publish_ns other_ns cycles switches bitmap cpu_from cpu_to gc first".split()


def summarize(rows, np):
    def group(arr):
        peak = arr[arr[:, 3].argmax()]
        return dict(n=len(arr), ms=np.percentile(arr[:,3]/1e6,[50,95,99,99.9,100]).round(6).tolist(),
                    prep_us=np.percentile(arr[:,4]/1e3,[50,99,100]).round(2).tolist(),
                    publish_us=np.percentile(arr[:,5]/1e3,[50,99,100]).round(2).tolist(),
                    cycles=np.percentile(arr[:,7],[50,99]).round().tolist(),
                    peak=dict(zip(COLS, peak.tolist())), over1=int((arr[:,3]>1e6).sum()),
                    over3=int((arr[:,3]>3e6).sum()), over3817=int((arr[:,3]>3817100).sum()),
                    gc=int(arr[:,12].sum()))
    report = dict(all=group(rows))
    for g,p,name in [(0,0,'ordinary'),(0,1,'forecast'),(1,0,'greeks'),(1,1,'both')]:
        r = rows[(rows[:,1]==g) & (rows[:,2]==p) & (rows[:,13]==0)]
        if len(r):
            report[name] = group(r)
    return report


def experiment(e, ring, np, opts):
    from apex.host_perf import live_dispatch
    import tempfile
    clock = Clock()
    if opts.populated:
        # Additional constructed workload. Exercise controls, holdings,
        # cancellations and forecast updates without executing the books.
        e.ctx["pred"].cur = dict(list(e.ctx["pred"].cur.items())[:8])
        for b in e.books.values():
            b.ctl["ep_type"] = "fixture"
        for name in tuple(ring.PROFILES)[:8]:
            e.books[name].pos = dict(t_in=e.now_s, key=e.opts[0]["key"], qty=65)
        pending = e.books[tuple(ring.PROFILES)[-1]].ctl
    edge_count = len(e.ctx["pred"].cur)
    records = {}
    modules = {"before": original()}
    if not opts.baseline:
        modules["after"] = ring
    if opts.candidate:
        del modules["before"]
    if opts.reverse:
        modules = dict(reversed(modules.items()))
    total = opts.copies
    with ExitStack() as handles:
        folder = handles.enter_context(tempfile.TemporaryDirectory())
        if opts.load:
            handles.enter_context(contention(folder, opts.load))
        writers = {}
        for name, module in modules.items():
            block = shared_memory.SharedMemory(create=True, size=module.SIZE)
            handles.callback(block.unlink)
            handles.callback(block.close)
            module.initialize(block.buf)
            writers[name] = module.Producer(block.buf)
            handles.enter_context(patch.object(module, "time", clock))
            records[name] = np.zeros((total, len(COLS)), dtype=np.int64)
        handles.enter_context(patch.dict(os.environ, APEX_LAUNCH_MODE="live",
                                         APEX_THREAD_BOOST="1" if opts.boost else "0"))
        handles.enter_context(live_dispatch("engine", print))
        k = ctypes.WinDLL("kernel32")
        k.GetCurrentThread.restype = ctypes.c_void_p
        thread = ctypes.c_void_p(k.GetCurrentThread())
        if opts.test_sets:
            ids = tuple(map(int, opts.test_sets.split(",")))
            selected = (ctypes.c_ulong * len(ids))(*ids)
            if not k.SetThreadSelectedCpuSets(thread,selected,len(ids)):
                raise RuntimeError("CPU set test not available")
            handles.callback(k.SetThreadSelectedCpuSets, thread, None, 0)
        if k.GetThreadPriority(thread) != (2 if opts.boost else 0):
            raise RuntimeError("Test sender level could not be verified")
        sample = handles.enter_context(dispatch())
        gc.callbacks.append(clock.collection)
        handles.callback(gc.callbacks.remove, clock.collection)
        order = tuple(modules)
        reverse = order[::-1]
        raw = memoryview(e.ctx["entry_snap"]).cast("B").cast("Q")
        for i in range(total):
            greek, forecast = i % 3 == 0, i % 10 == 0
            raw[-1] = i + 1
            if opts.populated:
                if i % 4 < 2:
                    pending["pending_entry"] = dict(t=e.now_s,key=e.opts[0]["key"])
                else:
                    pending.pop("pending_entry", None)
            if greek:
                e.last_greeks += .3
                if not opts.fixed:
                    for key, values in e.greek.items():
                        e.greek[key] = dict(values, iv=10+i+key/100)
            if forecast:
                e.ctx["pred"].cur = e.ctx["pred"].cur.copy()
                if opts.populated:
                    for v in e.ctx["pred"].cur.values():
                        v["edge_cal"] = 1+i/100
            for name in (order if i % 4 in (0, 3) else reverse):
                writer = writers[name]
                clock.index = 0
                clock.collected = False
                sc, _, cc, c1 = sample()
                clock.active = True
                start = ns()
                writer.send(e)
                end = ns()
                clock.active = False
                sc2, reasons, cc2, c2 = sample()
                if writer.paused or clock.index != 3:
                    raise RuntimeError(writer.detail or "Sender clock contract changed")
                a,b,c = clock.stamps
                records[name][i] = (i+1,greek,forecast,end-start,b-a,c-b,end-start-(c-a),
                                    cc2-cc,sc2-sc,reasons,c1,c2,clock.collected,i==0)
            reference = None
            for name in order:
                number, row, snap = modules[name].read_one(writers[name].buf)
                assert number == i+1 and len(snap)==204800 and memoryview(snap).cast("Q")[-1] == i+1
                assert ("greek" in row)==greek and len(row["pred"][-1])==edge_count
                if greek and not opts.fixed:
                    assert all(row["greek"][str(key)]["iv"]==values["iv"] for key,values in e.greek.items())
                pair = (ring.dumps(row),snap)
                if reference is None:
                    reference = pair
                elif pair != reference:
                    raise AssertionError(f"Payload mismatch on pair {i+1}")
            sleep(opts.pause/1000)
    stats = {name:summarize(rows,np) for name,rows in records.items()}
    for name,r in stats.items():
        print(name,r["all"]["ms"],"over 1 ms",r["all"]["over1"],"peak",r["all"]["peak"])
    with gzip.open(opts.out.with_suffix(".csv.gz"),"xt", newline="",encoding="ascii") as stream:
        w=csv.writer(stream)
        w.writerow(["condition",*COLS])
        for name,rows in records.items():
            w.writerows([name,*r] for r in rows.tolist())
    with opts.out.open("x",encoding="utf8") as f:
        json.dump(dict(settings={k:v for k,v in vars(opts).items() if k!="out"},results=stats),f,indent=2)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--boost",action="store_true")
    p.add_argument("--fixed",action="store_true")
    p.add_argument("--populated",action="store_true")
    p.add_argument("--reverse",action="store_true")
    p.add_argument("--baseline",action="store_true")
    p.add_argument("--candidate",action="store_true")
    p.add_argument("--test-sets")
    p.add_argument("--copies",type=int,default=3600)
    p.add_argument("--pause",type=float,default=1.)
    p.add_argument("--load",type=int,choices=range(5),default=0)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.candidate and args.baseline:
        p.error("Select at most one single-condition mode")
    if not 1 <= args.copies <= 25000 or args.pause<0 or args.out.exists() or args.out.with_suffix(".csv.gz").exists():
        p.error("Use bounded samples, nonnegative pause and fresh output paths")
    with patch.object(bench,"_transport",lambda *a:experiment(*a,args)):
        bench.measure(transport=True,priority=True,process_only=True)


if __name__=="__main__":
    main()
