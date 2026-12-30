"""Read-only Nifty 50 candle observer. Only the live broker process launches it.
No trading table writes, primary subscriptions, session creation, REST calls or tape writes.
"""
import csv
import io
import json
import math
import mmap
import os
import struct
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from . import config, fsutil

WEIGHTS = Path(__file__).with_name("rules") / "nifty50_20261125.csv"
# The basket is a dated file, not a live composition check. Resolve()
# validates symbol identities only and cannot verify index weights.
ASOF = datetime.strptime(WEIGHTS.stem.rsplit("_", 1)[1], "%Y%m%d").date().isoformat()
MAX_AGE = 5.0
AHEAD = 5.0      # a slow laptop clock stamps honest candles a little in the future; up to this far ahead counts as now
STREAM = "https://breezeapi.icicidirect.com"


def _log(**fields):
    # Fixed labels and counters only. Socket and OS exceptions can contain secrets.
    try:
        with (Path(config.LOG_DIR) / "observer.log").open("a", encoding="utf-8") as log:
            log.write(json.dumps(dict(at=round(time.time(), 3), port=config.PORT, **fields)) + "\n")
    except OSError:
        pass


class _Stages:
    """Private Windows breadcrumb for the bootstrap to read if the child freezes.
    Neither I/O nor a heartbeat thread is needed to update a stage. This is
    diagnostic only. Only successful file replacements count as publications.
    """
    names = ("handoff", "master", "resolve", "loop", "reader", "anchors", "snapshot",
             "encode", "write", "log", "sleep")
    record = struct.Struct("<IdII")

    def __init__(self, name=None):
        self.memory = None
        self.since = time.monotonic()
        self.stage = "handoff"
        self.writes = self.failures = 0
        self.elapsed_ms = {}
        if name and os.name == "nt":
            try:
                self.memory = mmap.mmap(-1, self.record.size, tagname=name)
            except (OSError, ValueError, MemoryError):
                pass

    def mark(self, stage):
        now = time.monotonic()
        self.elapsed_ms[self.stage] = round(1000 * (now - self.since), 2)
        self.since, self.stage = now, stage
        if self.memory is not None:
            self.memory[:] = self.record.pack(self.names.index(stage), now, self.writes, self.failures)

    def stalled(self):
        if self.memory is None:
            return {}
        stage, since, writes, failures = self.record.unpack(self.memory[:])
        now = time.monotonic()
        if stage >= len(self.names) or not 0 < since <= now:
            return {}
        return dict(stage=self.names[stage], stage_s=round(now-since, 3),
                    writes=writes, writes_failed=failures)

    def close(self):
        if self.memory is not None:
            self.memory.close()


def roster(path=WEIGHTS):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    result = {r["symbol"]: (float(r["weight_pct"]), r["group"]) for r in rows}
    if (len(rows) != 50 or len(result) != 50 or len({r["isin"] for r in rows}) != 50
            or any(not k or not 0 < v[0] < 100 for k, v in result.items())
            or abs(sum(v[0] for v in result.values()) - 100) > .001):
        raise ValueError("Invalid dated index basket")
    return result


def resolve(basket, master):
    """Same NSE file as SDK get_names. Avoid its 50 repeated dataframe parses.
    Reject ambiguous symbols, tokens or broker short names instead of guessing.
    """
    rows = csv.DictReader(io.StringIO(master.decode("utf-8-sig", errors="replace")), skipinitialspace=True)
    rows.fieldnames = [s.strip(' "\t').lower() for s in (rows.fieldnames or [])]
    with open(WEIGHTS, encoding="utf-8-sig", newline="") as f:
        expected = {r["symbol"]: r["isin"] for r in csv.DictReader(f)}
    options = {}
    for row in rows:
        sym = (row.get("exchangecode") or "").strip().upper()
        if sym not in basket or (row.get("series") or "EQ").strip().upper() != "EQ":
            continue
        if "isincode" in row and (row["isincode"] or "").strip() != expected.get(sym):
            continue
        code = (row.get("shortname") or "").strip().upper()
        token = (row.get("token") or "").strip()
        if code and token.isdigit() and int(token) > 0:
            options.setdefault(sym, set()).add((code, token))
    unique = {s: next(iter(v)) for s, v in options.items() if len(v) == 1}
    aliases, rooms = {}, {}
    for sym, (code, token) in unique.items():
        for key in {sym, code, token, "4.1!" + token}:
            aliases.setdefault(key, set()).add(sym)
        rooms[sym] = "4.1!" + token
    usable = {s for s, (code, token) in unique.items()
              if len(aliases[code]) == len(aliases[token]) == len(aliases[s]) == 1}
    return ({s: v for s, v in rooms.items() if s in usable},
            {key: next(iter(v)) for key, v in aliases.items() if len(v) == 1 and v <= usable})


class Basket:
    def __init__(self, day, weights, rooms, aliases):
        self.day, self.weights, self.rooms, self.aliases = day, weights, rooms, aliases
        self.lock = threading.Lock()
        self.generation = 0
        self.latest = {}
        self.second = {}                # the exchange second of each stock's last candle, as stamped
        self.status = "Starting candle feed"
        self.serial = time.time_ns()
        self.last_seen = {}
        self.stats = dict(accepted=0, stale=0, bad=0, duplicate=0, gaps=0)
        self.sums = {}
        self.health = {}
        self.attempts = 0
        self.client = None
        self.reader_deadline = 0.
        self.reader_stage = ("idle", None)
        self.last_receipt = None
        self.last_disconnect = None

    def progress(self, stage, delay=0, now=None):
        """Only the reader (or its guard while stopped) may renew this lease."""
        now = time.monotonic() if now is None else now
        self.reader_deadline = now + delay + 60
        self.reader_stage = (stage, now)

    def reader_health(self):
        stage, since = self.reader_stage
        now = time.monotonic()
        return dict(stage=stage, progress_age_s=None if since is None else round(now-since, 3),
                    remaining_s=round(self.reader_deadline-now, 3) if self.reader_deadline else None,
                    last_disconnect=self.last_disconnect)

    def reset(self, message):
        with self.lock:
            self.latest.clear()
            self.second.clear()
            self.last_receipt = None
            if message.startswith("Connecting"):
                self.attempts += 1
            # Historical marks are diagnostics only after a disconnect.
            self.sums.clear()
            self.health.clear()
            self.status = message
            self.generation += 1
            return self.generation

    def reject(self, reason, generation, sym=None):
        # Diagnostics contain fixed labels only. Old connection callbacks must
        # never change per-symbol state on the current connection.
        with self.lock:
            if generation != self.generation:
                reason = "retired"
            elif sym:
                self.health.setdefault(sym, [0, 0, 0, None])[3] = reason
            self.stats[reason] = self.stats.get(reason, 0) + 1
        return False

    def receive(self, data, generation, now):
        # NSE,ShortName,low,high,open,close,volume,YYYY-MM-DD HH:MM:SS,1SEC
        sym = None
        try:
            ex, code, lo, hi, op, close, vol, stamp, interval = data.split(",")
            sym = self.aliases.get(code.strip().upper())
            if ex != "NSE" or interval.strip() != "1SEC":
                return self.reject("wrong_channel", generation, sym)
            if not sym:
                return self.reject("unmapped", generation)
            dt = datetime.fromisoformat(stamp)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=config.IST)
            dt = dt.astimezone(config.IST)
            t = dt.timestamp()
            price, volume = float(close), float(vol)
            if not -AHEAD <= now-t <= MAX_AGE:
                return self.reject("future" if now < t else "stale", generation, sym)
            if (dt.date().isoformat() != self.day
                    or not (9 * 60 + 15 <= dt.hour * 60 + dt.minute < 15 * 60 + 30)
                    or not math.isfinite(price) or price <= 0 or not math.isfinite(volume) or volume <= 0):
                return self.reject("bad", generation, sym)
        except (ValueError, TypeError, AttributeError, OverflowError, OSError):
            return self.reject("malformed", generation, sym)
        seen = min(t, now)              # a slow laptop clock: stored as this moment, so that no age is ever negative
        with self.lock:
            if generation != self.generation:
                self.stats["retired"] = self.stats.get("retired", 0) + 1
                return False
            stats = self.health.setdefault(sym, [0, 0, 0, None])
            last = self.second.get(sym)
            if last is not None and last >= int(t):
                self.stats["duplicate"] += 1
                stats[3] = "duplicate"
                return False
            start, cash, size = self.sums.get(sym,(seen,0.,0.))
            cash, size = cash + volume*price, size + volume
            if not math.isfinite(cash) or not math.isfinite(size):
                self.stats["bad"] += 1
                stats[3] = "bad"
                return False
            if last is not None:
                gap = int(t)-last
                stats[1] = max(stats[1], gap)
                if gap > 1:
                    # An absent second can also mean no trades. Keep the observed
                    # average but disallow a claim of uninterrupted delivery.
                    stats[2] += 1
                    self.stats["gaps"] += 1
            self.sums[sym] = (start, cash, size)
            stats[0] += 1
            self.stats["accepted"] += 1
            self.second[sym] = int(t)
            self.latest[sym] = self.last_seen[sym] = (seen, price)
            self.last_receipt = time.monotonic()
            self.status = "Streaming"
        return True

    def snapshot(self, now):
        with self.lock:
            rows, generation, status = self.latest.copy(), self.generation, self.status
            summary, attempts, sums = self.stats.copy(), self.attempts, self.sums.copy()
            history = {sym:v[0] for sym,v in self.last_seen.items()}
            health = {sym:row.copy() for sym,row in self.health.items()}
        av = {sym:[start,round(cash/size,4),size] for sym,(start,cash,size) in sums.items() if size>0}
        fresh = [sym for sym,row in rows.items() if 0 <= now-row[0] <= MAX_AGE]
        if status == "Streaming" and len(fresh) < len(self.weights):
            status = "Partial cash coverage" if fresh else "No fresh cash candles"
        return dict(day=self.day, made=now, asof=ASOF, weights_source='dated_csv', status=status,
                    stream=f"{self.serial}-{generation}", resolved=len(self.rooms),
                    stats=summary, attempts=attempts, last_seen=history, av=av, cash_health=health,
                    reader=self.reader_health(),
                    receiving=len(rows), fresh=len(fresh),
                    fresh_weight=round(sum(self.weights[s][0] for s in fresh), 6),
                    stocks=[[sym, w, g, *rows.get(sym, (None, None))] for sym, (w, g) in self.weights.items()])


def ordered(client):
    # Like the primary feed's D-106 fix, but only on this observer's connection.
    # The default engineio dispatch would create a separate thread per candle.
    from engineio import packet
    eio = client.eio
    original = eio._receive_packet

    def receive(pkt):
        if pkt.packet_type == packet.MESSAGE:
            return eio._trigger_event("message", pkt.data, run_async=False)
        return original(pkt)

    eio._receive_packet = receive


def listen(basket, auth, stop):
    from socketio import Client
    try:
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    delay = 2
    while not stop.is_set():
        basket.progress("client")
        generation = basket.reset("Connecting to 1-second candles")
        client = Client(reconnection=False, logger=False, engineio_logger=False, handle_sigint=False)
        basket.client = client
        failure = "Candle feed disconnected"
        try:
            ordered(client)
            client.on("1SEC", lambda data, *, g=generation: basket.receive(data, g, time.time()))
            basket.progress("connect")
            client.connect(STREAM, socketio_path="ohlcvstream", auth=auth, transports=["websocket"],
                           headers={"User-Agent": "python-socketio[client]/socket"}, wait_timeout=12)
            basket.progress("join")
            client.emit("join", list(basket.rooms.values()))
            started = time.time()
            joined = time.monotonic()
            basket.progress("receive")
            while client.connected and not stop.wait(2):
                basket.progress("receive")
                now = time.time()
                with basket.lock:
                    last = max((r[0] for r in basket.latest.values()), default=started)
                    receipt = basket.last_receipt
                    if not basket.latest:
                        basket.status = "Waiting for cash candles"
                dt = datetime.fromtimestamp(now, config.IST)
                if last > started:
                    delay = 2
                silence = time.monotonic() - (joined if receipt is None else max(joined, receipt))
                # 23 Dec: no candle counts before 09:15, so silence is measured from the open. It was measured from
                # the morning's join, which dropped a healthy connection at 09:15:01 and lost the first 3 seconds.
                if (9 * 3600 + 15 * 60 + 35 < dt.hour * 3600 + dt.minute * 60 + dt.second < 930 * 60
                        and (now - max(last, started) > 35 or silence > 35)):
                    failure = "Candle feed silent"
                    break
        except Exception as exc:
            # Fixed categories only. Socket exceptions can contain credentials.
            failure = "Candle subscription interrupted" if getattr(client, "connected", False) else "Candle connection failed"
            if isinstance(exc, TimeoutError):
                failure = "Candle connection timed out"
        finally:
            basket.progress("disconnect")
            basket.last_disconnect = dict(at=round(time.time(), 3), reason=failure)
            basket.reset(failure)
            try:
                client.disconnect()
            except Exception:
                pass
            engine = getattr(client, "eio", None)
            if not getattr(client, "connected", False) and getattr(engine, "state", "disconnected") == "disconnected":
                basket.client = None
        if basket.client is not None:
            # Never overlap two sessions when disconnect could not be confirmed.
            basket.reset("Candle disconnect unconfirmed")
            return
        basket.progress("backoff", delay)
        stop.wait(delay)
        delay = min(60, delay * 2)


class ReaderGuard:
    """Poll once per publication. A dead reader may restart only after its
    client has disconnected. No additional watcher thread or broker session."""
    def __init__(self, basket, auth, stop):
        self.basket, self.auth, self.stop = basket, auth, stop
        self.reader = None
        self.due = self.started = 0.
        self.delay = 2.
        self.disconnect_deadline = None

    def maintain(self, now):
        b = self.basket
        if self.stop.is_set() or not b.rooms or now < self.due:
            return
        if self.reader is not None:
            if self.reader.is_alive():
                if now > (b.reader_deadline or self.started + 60):
                    # Leave the entire child. Never start a second reader next
                    # to an unresponsive socket or a blocked disconnect().
                    raise TimeoutError("Candle reader stopped advancing")
                return
            self.reader = None
            if now-self.started >= 60:
                self.delay = 2.
            b.reset("Candle reader stopped")
            b.progress("retry", self.delay, now)
            self.due = now + self.delay
            self.delay = min(60., self.delay*2)
            return
        client = b.client
        if client is not None:
            engine = getattr(client, "eio", None)
            if getattr(client, "connected", False) or getattr(engine, "state", "disconnected") != "disconnected":
                if self.disconnect_deadline is not None and now >= self.disconnect_deadline:
                    raise TimeoutError("Candle disconnect unconfirmed")
                b.reset("Candle disconnect unconfirmed")
                b.progress("unconfirmed", now=now)
                self.due = self.disconnect_deadline = now + 60
                return
            b.client = None
        self.disconnect_deadline = None
        self.started = now
        b.progress("start", now=now)
        self.reader = threading.Thread(target=listen, args=(b, self.auth, self.stop), daemon=True)
        try:
            self.reader.start()
        except RuntimeError:
            self.reader = None
            b.reset("Candle reader unavailable")
            b.progress("retry", self.delay, now)
            self.due = now + self.delay
            self.delay = min(60., self.delay*2)


def launch(breeze, day, stop):
    """One private handoff of existing login and security master, before the tick socket.
    Never put credentials in files, arguments, logs or the environment.
    """
    if os.environ.get("APEX_NIFTY50", "1").lower() in {"0", "off", "false"}:
        return None
    import subprocess
    from . import breeze_sdk
    breeze_sdk.ready()
    from breeze_connect import breeze_connect as bc, config as bcfg
    master = bc.zip.read(bcfg.ISEC_NSE_CODE_MAP_FILE["nse"])
    auth = dict(user=breeze.user_id, token=breeze.session_key)
    if not master or not all(auth.values()):
        return None
    marker = "apex_cash_" + os.urandom(16).hex()
    header = json.dumps(dict(day=day, auth=auth, bytes=len(master), marker=marker)).encode() + b"\n"
    # Keep cash work below trading services. Priority alone cannot prove progress.
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    stages = _Stages(marker)
    try:
        proc = subprocess.Popen([sys.executable, "-B", "-m", "apex.breadth_live"],
                                stdin=subprocess.PIPE, creationflags=flags, cwd=config.ROOT)
        handoff = [header, master]
        del header, master, auth
        _supervise(proc, handoff, stop, publication_path(), stages=stages)
    finally:
        stages.close()


def publication_path():
    suffix = "" if config.PORT == 8780 else f"_{config.PORT}"
    return Path(config.STATIC_DIR) / "live" / ("nifty_breadth" + suffix + ".json")


def _supervise(proc, handoff, stop, path, limit=45., interval=2., stages=None):
    """Runs only on the independent bootstrap thread. Bound a blocked initial
    pipe transfer and detect a live child that no longer publishes. A market
    pause alone is not a failure. Healthy empty snapshots advance the file."""
    import subprocess
    sent = threading.Event()
    def transfer():
        try:
            for part in handoff:
                proc.stdin.write(part)
            proc.stdin.flush()
            sent.set()
        except (OSError, ValueError):
            pass
        finally:
            handoff.clear()

    writer = threading.Thread(target=transfer, daemon=True, name="BreadthHandoff")
    started = time.monotonic()
    last, previous = started, None
    incident = None
    try:
        writer.start()
        while not stop.wait(interval):
            if proc.poll() is not None:
                raise RuntimeError("Breadth child exited")
            now = time.monotonic()
            if sent.is_set():
                try:
                    stat = path.stat()
                    if (0 < stat.st_size <= 1_500_000 and stat.st_mtime_ns != previous
                            and 0 <= time.time() - stat.st_mtime <= 5):
                        last, previous = now, stat.st_mtime_ns
                except OSError:
                    pass
            elif not writer.is_alive():
                raise BrokenPipeError("Breadth handoff failed")
            if now - last >= limit:
                reason = "Breadth publication stalled" if sent.is_set() else "Breadth handoff stalled"
                incident = dict(status=reason, stalled_s=round(now-last, 3),
                                **(stages.stalled() if stages else {}))
                raise TimeoutError(reason)
    finally:
        # Do not take the buffered stdin lock while the handoff is blocked.
        # The parent retries only after this exact child has really exited.
        if sent.is_set():
            try:
                proc.stdin.close()
            except OSError:
                pass
        try:
            proc.wait(timeout=3 if sent.is_set() else 0)
        except subprocess.TimeoutExpired:
            while proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=2)
                except (OSError, subprocess.TimeoutExpired):
                    time.sleep(1)
        if writer.ident is not None:
            writer.join(timeout=2)
        if not writer.is_alive() and not proc.stdin.closed:
            try:
                proc.stdin.close()
            except OSError:
                pass
        if incident:
            _log(**incident)


def parent_open(pipe):
    # Avoid holding the Windows CRT stdin lock across imports (NumPy and some
    # TLS libraries need it at startup). EOF is the only shutdown signal.
    if os.name == "nt":
        import ctypes
        import msvcrt
        handle = ctypes.c_void_p(msvcrt.get_osfhandle(pipe.fileno()))
        return bool(ctypes.windll.kernel32.PeekNamedPipe(handle, None, 0, None, None, None))
    import select
    return not select.select([pipe], [], [], 0)[0]


def main(pipe):
    # One thread is sufficient for copying the fixed-size quote table.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    header = json.loads(pipe.readline(8192))
    stages = _Stages(header.get("marker"))
    try:
        _publish(pipe, header, stages)
    finally:
        stages.close()


def _keep_sampler(helper, failed_before):
    """After an exception inside one sampler read. Return the sampler to keep,
    or None to rebuild it. A first failure keeps the sampler, so the session's
    completed option minutes survive; its own interrupt() drops every open
    minute and marks the hole, exactly as a feed interruption does. A second
    failure with no good read between, a sampler without that method, or a
    failing interrupt() rebuilds from nothing, as every failure did before."""
    if helper is None or failed_before:
        return None
    try:
        helper.swings.interrupt("sampler exception")
    except Exception:
        return None
    return helper


def _publish(pipe, header, stages):
    stages.mark("master")
    n = header["bytes"]
    if not 0 < n <= 32 * 1024 * 1024:
        return
    master = pipe.read(n)
    if len(master) != n:
        return
    stages.mark("resolve")
    weights = roster()
    rooms, aliases = resolve(weights, master)
    del master
    basket = Basket(header["day"], weights, rooms, aliases)
    stop = threading.Event()

    guard = ReaderGuard(basket, header["auth"], stop)
    if not rooms:
        basket.reset("No unambiguous NSE symbols")
    out = publication_path()
    out.parent.mkdir(exist_ok=True)
    table = helper = current = None
    anchor_status = "Starting"
    # Sampler exceptions this session, how many kept the completed history,
    # and whether the latest read itself failed.
    sampler_errors = sampler_kept = 0
    sampler_failed = False
    due = 0.
    last_status, sampled_at, last_logged, peak_gap = None, None, 0., 0.
    last_write = last_failure = None
    last_success = None
    peak_write_gap = 0.
    previous_cycle = {}
    consecutive = 0
    stages.mark("loop")
    try:
        while parent_open(pipe) and config.now_ist().date().isoformat() == basket.day:
            stages.mark("reader")
            try:
                guard.maintain(time.monotonic())
            except TimeoutError:
                _log(status="Candle reader stalled", reader=basket.reader_health(),
                     writes=stages.writes, writes_failed=stages.failures, last_write=last_write)
                raise
            # One read per observer publication. Target a fixed phase of the
            # wall clock so file writes cannot accumulate into skipped seconds.
            tick = time.time()
            stages.mark("anchors")
            if sampled_at is not None:
                peak_gap = max(peak_gap, stages.since - sampled_at)
            sampled_at = stages.since
            if time.monotonic() >= due:
                reading = False
                try:
                    if helper is None:
                        from .dashboard_anchors import Anchors
                        helper = Anchors(basket.day)
                    if table is None:
                        from .table import Table
                        table = Table()
                    reading = True
                    current = helper.sample(table)
                    sampler_failed = False
                    anchor_status = ("Waiting for a consistent feed" if current is None
                                     else "Ready" if current.get("marks") else "No current marks")
                    due = 0.
                except Exception:
                    current = None
                    sampler_errors += 1
                    if reading:
                        # The read itself failed. Keep the sampler once.
                        helper = _keep_sampler(helper, sampler_failed)
                        sampler_failed = True
                    # Otherwise the sampler was never entered (its table or
                    # its own construction failed) and holds what it held.
                    if helper is not None:
                        sampler_kept += 1
                    anchor_status = "Sampler retry pending"
                    if table is not None:
                        try:
                            table.close()
                        except Exception:
                            pass
                        table = None
                    due = time.monotonic()+10
            stages.mark("snapshot")
            payload = None
            failed = False
            try:
                payload = basket.snapshot(time.time())
                stages.mark("encode")
                # This file cannot time its own swap. Keep the last completed
                # cycle separate from the current sample and its market clock.
                payload.update(anchors=current, anchor_status=anchor_status, write_failures=stages.failures,
                               max_gap=round(peak_gap, 2), previous_cycle_ms=previous_cycle,
                               max_write_gap_s=round(peak_write_gap, 3),
                               previous_write_age_s=(None if last_success is None else
                                                     round(time.monotonic()-last_success, 3)),
                               previous_write=last_write, last_failure=last_failure,
                               sampler_errors=sampler_errors, sampler_kept=sampler_kept)
                data = json.dumps(payload, separators=(",", ":"), allow_nan=False)
                stages.mark("write")
                failed = fsutil.write_text(str(out), data, budget_s=.05, must=False,
                                           tmp=f"{out}.{os.getpid()}.tmp") is False
            except (ValueError, TypeError, OSError):
                failed = True
            if failed:
                stages.failures += 1
                consecutive += 1
                last_failure = dict(at=round(time.time(), 3), stage=stages.stage)
            else:
                stages.writes += 1
                last_write = round(time.time(), 3)
                completed = time.monotonic()
                if last_success is not None:
                    peak_write_gap = max(peak_write_gap, completed-last_success)
                last_success = completed
                consecutive = 0
            stages.mark("log")
            status = (basket.status if payload is None else payload["status"], failed)
            if last_status != status or stages.since-last_logged >= 60:
                _log(status=status[0], attempts=basket.attempts, stats=basket.stats.copy(),
                     populated=len(basket.sums), writes=stages.writes, writes_failed=stages.failures,
                     consecutive_failures=consecutive, last_failure=last_failure, last_write=last_write,
                     fresh=payload["fresh"] if payload else None,
                     fresh_weight=payload["fresh_weight"] if payload else None,
                     anchor_status=anchor_status, reader=basket.reader_health(),
                     max_gap=round(peak_gap, 2), max_write_gap_s=round(peak_write_gap, 3),
                     stage_ms=stages.elapsed_ms)
                last_status, last_logged = status, stages.since
            stages.mark("sleep")
            wake = int(tick) + 1.30
            stop.wait(max(.02, min(1.30, wake-time.time())))
            stages.mark("loop")
            previous_cycle = stages.elapsed_ms.copy()
            stages.elapsed_ms.clear()
    finally:
        stop.set()
        if table is not None:
            table.close()


if __name__ == "__main__":
    try:
        main(sys.stdin.buffer)
    except Exception:
        print("Nifty candle observer unavailable", flush=True)
