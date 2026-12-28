"""
Shared-memory latest-state table (G5 §5.4, simplified for v1).

One fixed-layout row per instrument, written ONLY by the feed process, read
lock-free by the engine and the gateway. Each row carries a seqlock counter:
the writer makes `seq` odd, writes, makes it even; a reader that sees an odd or
changed `seq` simply re-reads (or takes the next frame).

A small control block in the same segment carries the virtual clock, heartbeats
and feed health. A second segment carries the engine's JSON state for the
gateway (single writer, seq-stamped).
"""
import json
import math
import struct
import time
from multiprocessing import shared_memory

import numpy as np

from . import config

ROW_DTYPE = np.dtype([
    ("seq", "u8"),
    ("recv_ns", "i8"),      # FEED receive time, epoch ns (virtual in replay/sim)
    ("ltt", "f8"),          # exchange last-trade time, epoch seconds (raw, not strftime'd)
    ("ltp", "f8"), ("bid", "f8"), ("ask", "f8"),
    ("bqty", "f8"), ("aqty", "f8"),
    ("ttq", "f8"), ("oi", "f8"),
    ("tbq", "f8"), ("tsq", "f8"),     # total buy / total sell quantity (whole book)
    ("open", "f8"), ("high", "f8"), ("low", "f8"), ("close", "f8"),  # close = previous close
    ("avg", "f8"),
    ("ticks", "f8"),
    ("depth_ns", "i8"),
    ("bpx", "f8", 5), ("bq", "f8", 5), ("bo", "f8", 5),
    ("apx", "f8", 5), ("aq", "f8", 5), ("ao", "f8", 5),
    ("oi_recv_ns", "i8"),    # last valid OI-bearing quote, independent of the last trade
])

CTRL_DTYPE = np.dtype([
    ("magic", "u8"),
    ("gseq", "u8"),            # bumps on every row write
    ("now_ns", "i8"),          # the system clock: wall time live, virtual time in replay/sim
    ("reg_version", "i8"),     # instruments.json version
    ("feed_hb_ns", "i8"),      # feed heartbeat (wall)
    ("engine_hb_ns", "i8"),
    ("gateway_hb_ns", "i8"),
    ("feed_state", "i8"),      # 0 init, 1 connecting, 2 live, 3 reconnecting, 4 dead, 5 sim, 6 replay, 7 done, 8 login refused
    ("msgs", "u8"),
    ("reconnects", "i8"),
    ("hot_p50_us", "f8"), ("hot_p99_us", "f8"), ("hot_max_us", "f8"),
    ("msgs_per_s", "f8"),
    ("vix", "f8"), ("vix_ns", "i8"),
    ("chain_version", "i8"), ("chain_ns", "i8"),
    ("rest_today", "i8"),
    ("speed", "f8"),
    ("stop", "i8"),            # supervisor sets 1 to ask children to exit
    ("lockstep", "i8"),        # D-105: replay runs lock-step (engine steps once per STEP of virtual time)
    ("eng_vt_ns", "i8"),       # D-105: virtual time of the engine's last completed step
    ("feed_sync", "i8"),       # 7 Nov (review 4.1): live feed dispatch: 1 in the read loop (D-106), -1 thread per
                               #   message (the 19 Oct lag), 0 not live / not yet known
    # Appended within the existing 4096-byte control area. No row or legacy field moves.
    ("rec_state", "i8"), ("rec_dropped", "i8"), ("rec_backlog", "i8"), ("packet_errors", "i8"),
    # Published by the engine only. Dashboard subscriptions never feed back into selection.
    ("display_atm", "i8"), ("display_held", "i8"),
])
# 7 Nov (review 1.1): who writes what. One writer per FIELD: the feed (gseq, reg_version, feed_hb_ns, feed_state, msgs,
# reconnects, hot_*, msgs_per_s, vix*, chain_*, rest_today, feed_sync; now_ns in sim / replay), the engine
# (engine_hb_ns, eng_vt_ns), the gateway (gateway_hb_ns), the supervisor / replay driver (speed, stop, lockstep, and
# now_ns in a fast replay). Every field is 8-byte aligned, so each store is a single atomic write on x86-64.

MAGIC = 0xA9E0_0002  # OI timestamp appended to every row. Refuse a mixed-version table.
CTRL_BYTES = 4096
TABLE_BYTES = CTRL_BYTES + config.MAX_ROWS * ROW_DTYPE.itemsize


def copy_rows(rows):
    """Copy the packed, numeric feed rows in one pass. Keep both sequence reads outside this copy."""
    if rows.dtype == ROW_DTYPE and rows.flags.c_contiguous:
        return rows.view(np.uint8).copy().view(ROW_DTYPE)
    return rows.copy()

FEED_STATES = {0: "INIT", 1: "CONNECTING", 2: "LIVE", 3: "RECONNECTING",
               4: "DEAD", 5: "SIM", 6: "REPLAY", 7: "DONE", 8: "LOGIN"}


def _open(name: str, size: int, create: bool):
    if create:
        try:
            old = shared_memory.SharedMemory(name=name)
            old.close()
            try:
                old.unlink()
            except Exception:
                pass
        except FileNotFoundError:
            pass
        try:
            return shared_memory.SharedMemory(name=name, create=True, size=size, track=False)
        except TypeError:   # Python < 3.13
            return shared_memory.SharedMemory(name=name, create=True, size=size)
    try:
        return shared_memory.SharedMemory(name=name, track=False)
    except TypeError:
        return shared_memory.SharedMemory(name=name)


class Table:
    SNAP_RETRY_S = 0.002       # longest a snapshot keeps re-reading torn rows (a feed write is µs)

    def __init__(self, create: bool = False, name: str = config.SHM_TABLE):
        self.last_torn = 0
        self.shm = _open(name, TABLE_BYTES, create)
        buf = self.shm.buf
        if len(buf) < TABLE_BYTES or (not create and int.from_bytes(buf[:8], "little") != MAGIC):
            self.shm.close()
            raise RuntimeError("Shared table version mismatch. Check all components before starting.")
        self.ctrl = np.ndarray((1,), dtype=CTRL_DTYPE, buffer=buf[:CTRL_DTYPE.itemsize])[0:1]
        self.rows = np.ndarray((config.MAX_ROWS,), dtype=ROW_DTYPE, buffer=buf[CTRL_BYTES:TABLE_BYTES])
        # T02: one view per column, made once (rows[name] builds a new view on every access: ~0.5 us,
        # and apply_packet touches ~18 columns per quote). Views stay valid: rows is never reassigned.
        self.col = {name: self.rows[name] for name in ROW_DTYPE.names}
        if create:
            self.rows[:] = np.zeros(config.MAX_ROWS, dtype=ROW_DTYPE)
            self.ctrl[:] = np.zeros(1, dtype=CTRL_DTYPE)
            self.ctrl["magic"] = MAGIC
            self.ctrl["speed"] = 1.0
        elif int(self.ctrl["magic"][0]) != MAGIC:
            raise RuntimeError("shared table not initialised (start via run_apex.py)")

    # ── control helpers ────────────────────────────────────────────────────
    def c(self, field):
        return self.ctrl[field][0]

    def set(self, field, value):
        self.ctrl[field] = value

    def now_ns(self) -> int:
        v = int(self.ctrl["now_ns"][0])
        return v if v > 0 else time.time_ns()

    # ── writer side (feed only) ────────────────────────────────────────────
    def begin(self, i: int):
        # 7 Nov (review 1.1): the row seqlock is correct only because (a) exactly ONE process writes rows (the feed)
        # and (b) x86-64 keeps stores in order: numpy writes carry no memory fences, so on ARM the data could become
        # visible after the even seq. A second row writer or a port to another CPU needs real fences / a lock.
        self.col["seq"][i] += 1           # odd: write in progress

    def end(self, i: int, recv_ns: int):
        c = self.col
        c["recv_ns"][i] = recv_ns
        c["ticks"][i] += 1
        c["seq"][i] += 1                  # even: stable
        # Both uint64 fields have a single writer. Advance the sole cell
        # directly, avoiding a NumPy array operation and field copy-back
        # per counter. Keep the order after the row becomes stable.
        gseq = self.ctrl["gseq"]
        gseq[0] = (int(gseq[0]) + 1) & 0xffffffffffffffff
        msgs = self.ctrl["msgs"]
        msgs[0] = (int(msgs[0]) + 1) & 0xffffffffffffffff

    # ── reader side ────────────────────────────────────────────────────────
    def snapshot(self) -> np.ndarray:
        # 7 Nov (review 1.4): one snapshot copies MAX_ROWS x ROW_DTYPE (~200 KB: 19 scalars + 6x5 depth per row);
        # the engine takes one per 100-ms step. Negligible, but it is the unit any gateway redesign should count in.
        """Copy of all rows; rows caught mid-write are re-read, yielding between tries (C-40).
        Unstable rows after the bounded retry are unavailable for this snapshot.
        Never expose partial prices, depth or timestamps to a decision."""
        s0 = self.rows["seq"].copy()
        snap = copy_rows(self.rows)
        s1 = self.rows["seq"].copy()
        bad = np.nonzero((s0 != s1) | ((s0 & 1) == 1) | ((s1 & 1) == 1))[0]
        tries = 0
        t_end = time.perf_counter() + self.SNAP_RETRY_S
        if bad.size:
            # A structured fancy-index assignment loops over every field.
            # Copy the numeric row as one block inside the same sequence checks.
            seq = self.rows["seq"]
            source, target = self.rows, snap
            if source.dtype == ROW_DTYPE:
                packed = np.dtype(("V", ROW_DTYPE.itemsize))
                source, target = source.view(packed), target.view(packed)
        while bad.size and (tries < 3 or time.perf_counter() < t_end):
            time.sleep(0)                       # let the writer finish its row
            tries += 1
            if bad.size == 1:
                i = bad[0]
                stamp = int(seq[i])
                if not stamp & 1:
                    target[i] = source[i]
                    if int(seq[i]) == stamp:
                        bad = bad[:0]
                continue
            before = seq[bad]
            target[bad] = source[bad]
            after = seq[bad]
            bad = bad[(before != after) | ((before & 1) == 1) | ((after & 1) == 1)]
        self.last_torn = int(bad.size)
        if bad.size:
            snap[bad] = np.zeros((), dtype=snap.dtype)
            snap["ttq"][bad] = np.nan  # do not count all prior session volume on recovery
        return snap

    def close(self):
        try:
            self.shm.close()
        except Exception:
            pass

    def unlink(self):
        try:
            self.shm.unlink()
        except Exception:
            pass


class StateBlob:
    """Single-writer JSON blob (engine → gateway)."""
    HDR = struct.Struct("<QI")

    def __init__(self, create: bool = False, name: str = config.SHM_STATE):
        self.shm = _open(name, config.STATE_BYTES, create)
        if create:
            self.shm.buf[:self.HDR.size] = self.HDR.pack(0, 0)
        self._seq = 0

    def write(self, obj) -> None:
        data = json.dumps(obj, separators=(",", ":"), allow_nan=False, default=_default).encode()
        if len(data) > config.STATE_BYTES - self.HDR.size - 16:
            return
        seq, _ = self.HDR.unpack_from(self.shm.buf, 0)
        seq &= ~1  # Retry an interrupted odd write from the last committed sequence.
        self.HDR.pack_into(self.shm.buf, 0, seq + 1, 0)            # odd = writing
        self.shm.buf[self.HDR.size:self.HDR.size + len(data)] = data
        self.HDR.pack_into(self.shm.buf, 0, seq + 2, len(data))

    def write_state(self, obj, raw=None) -> None:
        """Same bytes as write(clean(obj)), without walking the whole object first: dump it as it is, and only if
        a NaN / Infinity token could be in the output (a non-finite float, or such text inside a string) dump the
        cleaned copy instead. clean() was the engine's single biggest cost (~40 % of every publish).
        11 Nov: `raw` = {key: JSON text made by dumps_part()} spliced in as the LAST keys of the top-level object,
        so a large part that changes slowly is encoded once a second instead of at every publish."""
        data = dumps_part(obj)
        if raw:
            # Keep the cached strings intact until the final join. Building
            # key/value strings and then concatenating copies each large part
            # several times. Finish encoding before touching the seqlock.
            parts = [data[:-1], "," if len(data) > 2 else ""]
            for key, value in raw.items():
                if len(parts) > 2:
                    parts.append(",")
                parts.extend((json.dumps(key), ":", f"{value}"))
            parts.append("}")
            data = "".join(parts)
            del parts
        data = data.encode()
        self.last_state_oversize = len(data) > config.STATE_BYTES - self.HDR.size - 16
        if self.last_state_oversize:
            return
        seq, _ = self.HDR.unpack_from(self.shm.buf, 0)
        seq &= ~1  # Retry an interrupted odd write from the last committed sequence.
        self.HDR.pack_into(self.shm.buf, 0, seq + 1, 0)            # odd = writing
        self.shm.buf[self.HDR.size:self.HDR.size + len(data)] = data
        self.HDR.pack_into(self.shm.buf, 0, seq + 2, len(data))

    def read(self):
        """Returns (seq, bytes) or (seq, None) if unchanged / mid-write."""
        seq, n = self.HDR.unpack_from(self.shm.buf, 0)
        if seq & 1 or n == 0 or seq == self._seq:
            return seq, None
        data = bytes(self.shm.buf[self.HDR.size:self.HDR.size + n])
        seq2, _ = self.HDR.unpack_from(self.shm.buf, 0)
        if seq2 != seq:
            return seq, None
        self._seq = seq
        return seq, data

    def close(self):
        try:
            self.shm.close()
        except Exception:
            pass

    def unlink(self):
        try:
            self.shm.unlink()
        except Exception:
            pass


def dumps_part(obj) -> str:
    """The JSON text write_state writes for obj (NaN / Infinity become null), as a string."""
    data = json.dumps(obj, separators=(",", ":"), allow_nan=True, default=_default)
    if "NaN" in data or "Infinity" in data:
        data = json.dumps(clean(obj), separators=(",", ":"), allow_nan=False, default=_default)
    return data


def _default(o):
    if isinstance(o, (np.floating,)):
        f = float(o)
        return f if np.isfinite(f) else None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.ndarray):                   # tolist() gives plain floats: map NaN / inf to None here
        return clean(o.tolist())
    raise TypeError(type(o))


def clean(obj):
    """Replace NaN/inf with None recursively so json(allow_nan=False) never fails."""
    # These exact builtins dominate large states. Preserve custom and NumPy
    # scalar behavior in the original isinstance paths below.
    kind = type(obj)
    if kind is float:
        return obj if math.isfinite(obj) else None
    if obj is None or kind is int or kind is str or kind is bool:
        return obj
    if isinstance(obj, float):
        return obj if obj == obj and obj not in (float("inf"), float("-inf")) else None
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, np.floating):
        return clean(float(obj))
    if isinstance(obj, np.integer):
        return int(obj)
    return obj
