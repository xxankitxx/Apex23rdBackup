"""One-way transfer of completed live paper decisions. No broker or trading API.

The engine is the sole producer. It never waits for the consumer. On a full
ring, stop the comparison visibly instead of overwriting unconsumed evidence.
Only the worker performs calculations, disk writes and HTML rendering.
"""

import os
from pathlib import Path
from multiprocessing import shared_memory
import struct
import subprocess
import sys
import time

import orjson

from .rules import PROFILES


SLOTS = 160
STRIDE = 512 * 1024
# Each logical queue entry owns one byte naming its physical payload slot.
# This map is covered by HEAD/TAIL just like the bytes it identifies.
SLOT_MAP = 256
HEADER = 512
assert SLOTS <= min(256, HEADER - SLOT_MAP)
SIZE = HEADER + SLOTS * STRIDE
FRAME = struct.Struct("<QQQ")
# Producer sequence, consumer acknowledgement, stop, error, worker heartbeat,
# maximum producer time (ns), count exceeding remaining cadence budget.
HEAD, TAIL, STOP, FAULT, HEART, MAX_NS, LATE, ALREADY_LATE = range(0, 64, 8)
PEAK_VERSION, PEAK_SEQ, PREP_NS, LEFT_NS, MAX_EXCESS_NS = range(64, 104, 8)
ERROR = {1: "Comparison buffer full", 2: "Live input capture failed",
         3: "Native step failed", 4: "Comparison service exited",
         5: "Native book or signal error", 6: "Worker heartbeat missing"}
ORDER = ("key src rr trigger_t time_in t_in entry entry_bid entry_ask qty lots true_fill "
         "fill_in fill_entry buy_fee fill_in_why unresolved exit_basis exit_trigger_t "
         "t_out time_out exit exit_bid exit_ask exit_quote_age reason fill_out fill_exit "
         "fill_out_why fees_rs net_rs unpriced stale_exit adjustment late_source_exit "
         "gap capital_after pnl_rs ret_pct id dir expiry strike why episode ep_type "
         "best best_prem peak_pts peak_bid delta_in tier spot_in").split()
CONTEXT = ("now_s w0 spot spot_hi spot_lo spot_age fut fut_mid fut_age fut_ltp step_gap "
           "kill blackout regime episode trend30 range5 day expiry risk_only").split()
DOM = ("dir", "r15", "z", "sigma15", "S_up", "S_dn", "S_up_nv", "S_dn_nv")
GEN = ("n01_rev", "ctl_flow", "ctl_breadth")
PRED = ("p02_clock", "p05_adaptive")


def get(buf, offset):
    return memoryview(buf).cast("Q")[offset // 8]


def put(buf, offset, value):
    # Aligned, native 64-bit stores on the supported Windows x64 host.
    # struct.pack_into zeroes the destination first. A concurrent reader
    # could otherwise see a transient zero for TAIL, HEART, or HEAD.
    memoryview(buf).cast("Q")[offset // 8] = value


def initialize(buf):
    """New private mapping only, before either loop starts. Commit one slot."""
    buf[:HEADER] = bytes(HEADER)
    for start in range(HEADER, HEADER + STRIDE, 4096):
        buf[start] = 0
    buf[HEADER + STRIDE - 1] = 0


class NativeFault(Exception):
    """The affected source contributes to a comparison."""


def dumps(data):
    return orjson.dumps(data, option=orjson.OPT_SERIALIZE_NUMPY | orjson.OPT_NON_STR_KEYS)


def _fields(row, keys):
    return {k: row[k] for k in keys if k in row}


class Capture:
    """Compact deltas for the orders the native engine actually issued."""

    def __init__(self):
        self.refs = None
        self.tracked = None
        self.version = None
        self.greeks_time = None
        self.edge_source = None
        self.edge_time = None
        self.edge_bytes = None

    def encode(self, eng):
        ctx = eng.ctx
        if ctx.get("now_s") != eng.now_s:
            raise ValueError("no matching native context")
        snap = ctx.get("entry_snap")
        if snap is None and ctx.get("risk_only"):
            snap = eng.m.snap
        if snap is None:
            raise ValueError("missing quote snapshot")
        row = dict(ctx=_fields(ctx, CONTEXT), updates={}, day=eng.day,
                   fwd=getattr(eng, "fwd", None), fwd_time=getattr(eng, "_fwd_t", None),
                   guess=getattr(eng, "_fwd_guess", False), version=eng.reg_version,
                   torn=getattr(eng.t, "last_torn", 0),
                   dropped=int(eng.t.c("rec_dropped")), errors=int(eng.t.c("packet_errors")))
        row["ctx"]["now_ns"] = getattr(eng, "_shadow24_time", None)
        row["ctx"]["domino"] = _fields(ctx.get("domino") or {}, DOM)
        row["quote_ns"] = eng._shadow24_quote_time if "options" in ctx else row["ctx"]["now_ns"]
        if self.refs is None:
            from apex.engine.conductor import SIDE_TAPE_BOOKS
            pools = {n: eng.shadow_conductors[n] for n in PROFILES if eng.books[n].p.get("conductor")}
            self.members = {m["book"] for a in pools.values() for m in a.members}
            tracked = set(PROFILES).union(self.members, SIDE_TAPE_BOOKS)
            self.refs = {n: b for n, b in eng.books.items() if n in tracked}
            # Book objects live for this comparison. Read their current ctl,
            # position and trade count every time, including when flat.
            self.tracked = [[n, b, None] for n, b in self.refs.items()]
            if not self.members.issubset(self.refs):
                raise ValueError("missing original pool source")
            row["initial"] = dict(order=list(eng.books), gates=eng.gates,
                                  pools={n: [m["book"] for m in a.members] for n, a in pools.items()})
        if getattr(eng, "_shadow24_faults", None):
            for fault in eng._shadow24_faults:
                if (fault in ("pred", "pred start", "gen2", "risk step", "conductor", "risk conductor")
                        or fault.rsplit(" ", 1)[-1] in self.refs):
                    raise NativeFault(fault)
            eng._shadow24_faults.clear()
        if eng.reg_version != self.version:
            self.version = eng.reg_version
            row["registry"] = dict(keys=eng.key, fid=eng.fut_id, spot=eng.spot_id, w0=eng.w0,
                                   opts=[_fields(o, ("key", "id", "strike", "expiry", "rr", "week"))
                                         for o in eng.opts],
                                   eq=eng.domino.eq_ids, weights=eng.domino.eq_w)
        if self.greeks_time != eng.last_greeks or "registry" in row:
            row["greek"] = eng.greek
            self.greeks_time = eng.last_greeks
        for item in self.tracked:
            n, b, before = item
            controls = b.ctl
            pe = controls.get("pending_entry")
            pos = b.pos
            owner = controls.get("owner")
            wait = bool(controls.get("takeover_wait"))
            # Short state is distinct from *any* pending, open, owned or
            # takeover state. A close or cancellation always emits an update.
            if pe is None and pos is None and owner is None and not wait:
                count_now = len(b.trades)
                if before is not None and len(before) == 1 and before[0] == count_now:
                    continue
                state = (count_now,)
            else:
                state = (len(b.trades), pe and pe["t"], pos and pos["t_in"],
                         bool(pos and pos.get("pending")), owner and (owner.get("book"), owner.get("t"), owner.get("key")),
                         wait)
            if state == before:
                continue
            count = before[0] if before else 0
            if state[0] < count:
                raise ValueError("native trades reset")
            if before is None and (b.trades or pos or (pe and pe["t"] != eng.now_s)
                                   or (owner and owner.get("t") != eng.now_s)):
                row["restored"] = True
            ctl = {}
            if pe:
                ctl["pending_entry"] = _fields(pe, ("t", "time", "key", "id", "why", "d", "signal_trig",
                                                     "weather_trig", "spot_in", "delta_in", "rr")
                                                 if n in self.members else ("t", "key"))
            if owner:
                ctl["owner"] = _fields(owner, ("key", "t", "book"))
            if wait:
                ctl["takeover_wait"] = True
            if b.ctl.get("ep_type"):
                ctl["ep_type"] = b.ctl["ep_type"]
            p = _fields(pos, ORDER) if pos else None
            if p and state[3]:
                p["pending"] = pos["pending"]
            row["updates"][n] = (ctl, p, [_fields(t, ORDER) for t in b.trades[count:]], b.capital)
            item[2] = state
        gen, pred = ctx.get("gen2"), ctx.get("pred")
        if gen is not None:
            row["gen"] = _fields(gen.sig, GEN)
        if pred is not None:
            # Pred.update replaces cur for each forecast. Reuse only that
            # immutable projection, never cached signals, prices or orders.
            if self.edge_source is not pred.cur or self.edge_time != pred.now:
                edges = [[k, r, v["edge"], v["edge_cal"]] for (k, r), v in pred.cur.items()]
                self.edge_bytes = orjson.Fragment(dumps(edges))
                self.edge_source = pred.cur
                self.edge_time = pred.now
            row["pred"] = [_fields(pred.sig, PRED), pred.now, pred.line_out, self.edge_bytes]
        return dumps(row), memoryview(snap).cast("B")


class Producer:
    def __init__(self, buf):
        self.buf = buf
        self.capture = Capture()
        self.seq = 0
        self.slot = 0
        self.paused = False
        self.detail = ""
        self.max_ns = self.late = self.already_late = 0
        self.max_excess = 0

    def fail(self, code):
        if not self.paused:
            self.paused = True
            put(self.buf, FAULT, code)

    def send(self, eng, deadline=None, *, started=None):
        if self.paused:
            return
        if started is None:
            started = time.perf_counter_ns()
        try:
            buf = self.buf
            pending = self.seq - get(buf, TAIL)
            if not 0 <= pending < SLOTS:
                self.fail(1)
                return
            data, snap = self.capture.encode(eng)
            prepared = time.perf_counter_ns()
            # Acknowledgement comes only after the receiver has made both
            # private copies. When empty, restart at the first warm slot.
            # Otherwise the unread suffix is contiguous modulo SLOTS, so the
            # next slot is free. A concurrent reader can only free more slots.
            slot = (self.slot + 1) % SLOTS if pending else 0
            loc = HEADER + slot * STRIDE
            a = loc + FRAME.size
            b = a + len(data)
            end = b + len(snap)
            if end > loc + STRIDE:
                raise ValueError("oversize shadow frame")
            buf[a:b] = data
            buf[b:end] = snap
            FRAME.pack_into(buf, loc, self.seq + 1, len(data), len(snap))
            buf[SLOT_MAP + self.seq % SLOTS] = slot
            self.slot = slot
            self.seq += 1
            # On the supported x64 platform the aligned single-writer sequence
            # publishes the frame only after all bytes are in place.
            put(buf, HEAD, self.seq)
            ended = time.perf_counter_ns()
            if ended - started > self.max_ns:
                self.max_ns = ended - started
                # One writer, no lock or wait. Publish one coherent peak,
                # including the poll and all preparation before copying.
                put(buf, PEAK_VERSION, 2 * self.seq - 1)
                put(buf, PEAK_SEQ, self.seq)
                put(buf, PREP_NS, prepared - started)
                # Signed budget at start; INT64_MIN denotes no deadline.
                left = deadline - started if deadline is not None else -(1 << 63)
                put(buf, LEFT_NS, left & ((1 << 64) - 1))
                put(buf, MAX_NS, self.max_ns)
                put(buf, PEAK_VERSION, 2 * self.seq)
            if deadline is not None and ended > deadline:
                # Do not charge the comparison for pre-existing lateness.
                excess = ended - max(deadline, started)
                if excess > self.max_excess:
                    self.max_excess = excess
                    put(buf, MAX_EXCESS_NS, excess)
                self.late += 1
                put(buf, LATE, self.late)
                if started > deadline:
                    self.already_late += 1
                    put(buf, ALREADY_LATE, self.already_late)
        except NativeFault as exc:
            self.detail = str(exc)
            self.fail(5)
        except Exception as exc:
            # Keep the exception site, never stringify a market payload.
            trace = exc.__traceback__
            while trace.tb_next is not None:
                trace = trace.tb_next
            self.detail = f"{type(exc).__name__} in {trace.tb_frame.f_code.co_name}:{trace.tb_lineno}"
            self.fail(2)


def read_one(buf):
    seq = get(buf, TAIL)
    if get(buf, HEAD) <= seq:
        return None
    slot = buf[SLOT_MAP + seq % SLOTS]
    if slot >= SLOTS:
        raise ValueError("invalid live frame slot")
    loc = HEADER + slot * STRIDE
    actual, n, size = FRAME.unpack_from(buf, loc)
    if actual != seq + 1 or not n or not size or FRAME.size + n + size > STRIDE:
        raise ValueError("invalid live frame sequence or length")
    a = loc + FRAME.size
    encoded, snap = bytes(buf[a:a+n]), bytes(buf[a+n:a+n+size])
    put(buf, TAIL, actual)
    return actual, orjson.loads(encoded), snap


class Link(Producer):
    def __init__(self, config, log):
        self.log = log
        self.shm = shared_memory.SharedMemory(create=True, size=SIZE)
        try:
            super().__init__(self.shm.buf)
            initialize(self.buf)
            env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
            flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
            self.proc = subprocess.Popen(
                [sys.executable, "-B", "-m", "research.audits.doc210.live_worker",
                 self.shm.name, str(os.getpid()), str(Path(config.DATA_DIR).resolve()), str(config.PORT)],
                env=env, cwd=config.ROOT, creationflags=flags, stdin=subprocess.DEVNULL)
            self.birth = time.monotonic_ns()
            self.check_at = 0.
        except BaseException:
            self._release()
            raise

    def _release(self):
        try:
            self.shm.close()
        finally:
            self.shm.unlink()

    def after_step(self, eng, ok, started):
        if self.paused:
            return
        handoff = time.perf_counter_ns()
        beat = get(self.buf, HEART)
        if started >= self.check_at:
            self.check_at = started + 1.
            if self.proc.poll() is not None:
                self.fail(4)
            # Until its first heartbeat the worker is still loading the engine library
            # (5 to 150 s measured on a busy laptop); after it, 12 s of silence is a fault.
            elif time.monotonic_ns() - (beat or self.birth) > (12_000_000_000 if beat else 300_000_000_000):
                self.fail(6)
        if not self.paused and not self.seq and not beat:
            # Nothing has been sent yet, so nothing is lost: the first frame carries the whole state.
            eng.__dict__.pop("_shadow24_faults", None)
            return
        if not self.paused and not ok:
            # Native start_day explicitly discards its partial map and retries.
            # No completed decision has been omitted in this one case.
            if not self.seq and getattr(eng, "_start_fail", None) and eng.day is None and not eng.books:
                eng.__dict__.pop("_shadow24_faults", None)
                return
            self.fail(3)
        elif not self.paused:
            # Live loop retains a minimum 5 ms sleep on its 100 ms cadence.
            self.send(eng, int((started + .095) * 1e9), started=handoff)
        if self.paused:
            suffix = f" ({self.detail})" if self.detail else ""
            self.log("SHADOW 24 stopped comparing: " + ERROR[get(self.buf, FAULT)] + suffix)

    def close(self):
        try:
            put(self.buf, STOP, 1)
            try:
                self.proc.wait(timeout=7)
            except subprocess.TimeoutExpired:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.log("SHADOW 24 worker was slow to stop and was terminated; its last report may say Tracking")
        finally:
            self._release()
