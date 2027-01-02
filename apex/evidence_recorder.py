"""Read-only consumer of the engine's public state, owned by the live gateway.
No broker, shared-memory writer, API polling, event-loop I/O or order interface.
"""
import json
import math
from datetime import date
import os
import time
import shutil
import subprocess
import threading
from pathlib import Path

from . import config
from .table import StateBlob


class BackupAnchors:
    """Read one nonblocking table snapshot only when the cash file stalls."""
    def __init__(self):
        self.path = Path(config.STATIC_DIR) / "live" / "nifty_breadth.json"
        self.table = self.helper = None
        self.next_check = 0.
        self.pending = None

    def close(self):
        if self.table is not None:
            self.table.close()
        self.table = self.helper = None

    def read(self):
        now = time.time()
        if now < self.next_check:
            return None
        # A fixed extra delay can skip alternate slots when publications
        # consistently arrive early. At most one sample per wall second.
        self.next_check = int(now) + 1
        day = config.now_ist().date().isoformat()
        try:
            # File replacement is not proof of a usable anchor. The independent
            # cash stream can be current while the underlying sampler is down.
            metadata = self.path.stat()
            if metadata.st_size <= 1_500_000 and 0 <= now-metadata.st_mtime <= 2.5:
                data = json.loads(self.path.read_bytes())
                if self.usable(data, day, now):
                    self.close()
                    return None
        except (OSError, ValueError, RecursionError, OverflowError):
            pass
        from .dashboard_anchors import Anchors
        from .table import Table
        if self.table is None:
            self.table = Table()
        if self.helper is None or self.helper.day != day:
            self.helper = Anchors(day, persist=False)
        a = self.helper.sample(self.table)
        if a:
            return json.dumps(dict(day=day, made=time.time(), anchors=a, status="Cash file unavailable",
                                   stream="backup", stocks=[]),allow_nan=False,separators=(",",":")).encode()
        return None


    @staticmethod
    def usable(data, day, now):
        if not isinstance(data, dict) or data.get("day") != day:
            return False
        a = data.get("anchors")
        if not isinstance(a, dict) or a.get("day") != day:
            return False
        expiry = a.get("expiry")
        try:
            if not isinstance(expiry, str) or expiry < day or date.fromisoformat(expiry).isoformat() != expiry:
                return False
        except ValueError:
            return False
        stamps = (a.get("made"), data.get("made"))
        return (all(type(v) in (int, float) and 0 <= now-v <= 2.5 for v in stamps)
                and stamps[0] <= stamps[1]
                and isinstance(a.get("future"), dict) and isinstance(a.get("options"), dict)
                and isinstance(a.get("context"), dict) and isinstance(a.get("marks"), dict)
                and type(a.get("generation")) is int and a["generation"] >= 0
                and any(isinstance(mark, list) and len(mark) == 2
                        and type(mark[0]) in (float, int) and math.isfinite(mark[0]) and mark[0] > 0
                        and type(mark[1]) in (float, int) and 0 < mark[1] <= stamps[0]
                        and now - mark[1] <= 5 for mark in a["marks"].values()))


class Recorder:
    # Keep gateway I/O off the engine, socket and browser loops. There is
    # one pending writer, plus bounded bytes in the OS pipe.
    POLL_S = 0.20
    WRITE_LIMIT_S = 8.0
    # 25 Dec: the first write waits until Node itself has started and reads. Beside heavy jobs that took over 8 s:
    # the observer was stopped and started again and again and never took a publication (K6, 15:19 to 15:41).
    START_LIMIT_S = 45.0
    # Windows input pipe. A write that fits in it says nothing about whether the worker has started to read.
    PIPE_BYTES = 256 * 1024
    MIN_NODE = 20
    # 25 Dec: one answer of `node --version` that came after 3 s at a busy start ended the observer for the whole
    # day. Node gets longer to answer, and a check that failed is asked again; a Node that is not there is not.
    NODE_CHECK_S = 15.0
    CHECK_FAILED = "Node.js runtime check failed"
    # 23 Dec: a stall cost 31 s of the day's record because every restart waited 30 s. The first restart
    # after a run that lasted at least a minute now waits 5 s; a worker that keeps dying still waits 30 s.
    RETRY_S = 30.0
    QUICK_RETRY_S = 5.0
    QUICK_AFTER_S = 60.0
    # Seconds between whole snapshots while no trade is held (the day's row is written every second
    # whatever this is). 1 = every second. The dashboard marks a snapshot over 2.2 s old as stale
    # (static/dashboard-health.js), so raise this only together with that limit.
    SNAPSHOT_EVERY_S = 1
    SCRIPT = Path(__file__).with_name("session_evidence.cjs")
    _single_cpu_node = None

    class NotYet(Exception):
        """Node gave no answer to its check in time: it is asked again."""

    @staticmethod
    def directory():
        port = int(config.PORT)
        return Path(config.DATA_DIR) / ("evidence" if port == 8780 else f"evidence_{port}")

    @staticmethod
    def public_dir():
        return Path(config.STATIC_DIR) / "live"

    @staticmethod
    def suffix():
        """Match breadth_live and indpanel. Never borrow an unsuffixed file."""
        port = int(config.PORT)
        return "" if port == 8780 else f"_{port}"

    @classmethod
    def breadth_path(cls):
        return cls.public_dir() / f"nifty_breadth{cls.suffix()}.json"

    @classmethod
    def command(cls, node):
        # Bound short-lived snapshot allocations in this child only. The old
        # space limit alone does not bound the size of a young generation GC.
        options = ["--max-old-space-size=96", "--max-semi-space-size=16"]
        if node and node == cls._single_cpu_node:
            options.append("--single-threaded")
        return [node, *options, str(cls.SCRIPT), str(cls.directory()),
                str(cls.public_dir()), cls.suffix()]

    @staticmethod
    def _windows_pipe():
        """One private bounded byte stream. Neither end is inheritable by default."""
        import _winapi
        import msvcrt
        from contextlib import ExitStack

        # Popen's Windows anonymous pipe uses the system default capacity.
        # A wide second publication can otherwise wait for Node's cold first
        # calculation. StateBlob only retains the latest commit during a wait.
        # Never change the reader clock, FIFO order or the age gate in Node.
        def take(handle, flags, mode):
            try:
                fd = msvcrt.open_osfhandle(handle, flags | os.O_BINARY | os.O_NOINHERIT)
            except BaseException:
                _winapi.CloseHandle(handle)
                raise
            try:
                return os.fdopen(fd, mode)
            except BaseException:
                os.close(fd)
                raise

        read, write = _winapi.CreatePipe(None, Recorder.PIPE_BYTES)
        with ExitStack() as stack:
            try:
                reader = stack.enter_context(take(read, os.O_RDONLY, "rb"))
            except BaseException:
                _winapi.CloseHandle(write)
                raise
            writer = stack.enter_context(take(write, os.O_WRONLY, "wb"))
            stack.pop_all()
            return reader, writer

    @classmethod
    def _launch(cls, command, **kwargs):
        pair = None
        initial = kwargs.pop("initial_worker", True)
        hold = kwargs.pop("hold", None)
        if os.name == "nt":
            if kwargs.get("env") and str(cls.SCRIPT) in command:
                # A missing optional accelerator must not disable observation.
                try:
                    from .observer_prepare import launch
                    command, kwargs["env"] = launch(cls.SCRIPT, command, kwargs["env"], first=initial, hold=hold)
                except (ImportError, OSError, ValueError):
                    pass
            try:
                pair = cls._windows_pipe()
            except (ImportError, AttributeError, OSError, ValueError):
                pass  # Still start with the standard pipe if unavailable.
        if pair is None:
            return subprocess.Popen(command, stdin=subprocess.PIPE, **kwargs)
        reader, writer = pair
        try:
            with reader:
                # Popen duplicates only the read end into the child. Closing
                # our copy lets a child exit interrupt a blocked writer.
                proc = subprocess.Popen(command, stdin=reader, **kwargs)
            proc.stdin = writer
            return proc
        except BaseException:
            writer.close()
            raise

    @staticmethod
    def child_env():
        return {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TEMP", "TMP", "PATH") if k in os.environ}

    @staticmethod
    def observer_env(worker_tag):
        """Tag the observer with the gateway's cached source ID, separate from protocol 171.1."""
        env = {**Recorder.child_env(), "APEX_OBSERVER_NS": worker_tag}
        # Derived from the same paper rules. The detached observer owns the
        # experiment and cannot put orders into a trading book.
        # APEX_SR_PAPER_ON=0 leaves the experiment out for a session. A bad setting here must never stop the
        # observer itself, which also feeds the evidence panel and the S/R tables.
        if os.environ.get("APEX_SR_PAPER_ON", "1").strip() != "0":
            try:
                env["APEX_SR_PAPER"] = json.dumps(dict(
                    start=config.START_CAPITAL, stop=config.EDGE_STOP_PCT, target=config.EDGE_TGT_PCT,
                    hold=config.EDGE_MAX_HOLD_S, entry="%02d:%02d" % config.SUPPRESS_UNTIL,
                    zeroEnd="%02d:%02d" % config.ZERO_DTE_NO_ENTRY,
                    zeroFlat="%02d:%02d" % config.ZERO_DTE_FLATTEN, flat="%02d:%02d" % config.FLATTEN_AT))
            except Exception:
                pass
        if Recorder.SNAPSHOT_EVERY_S != 1:
            env["APEX_OBSERVER_SNAPSHOT_S"] = str(int(Recorder.SNAPSHOT_EVERY_S))
        try:
            from . import buildstamp
            env["APEX_GATEWAY_BUILD_ID"] = buildstamp.stamp()["id"]
        except Exception:  # a missing version must not take down evidence collection
            pass
        return env

    @classmethod
    def runtime(cls):
        """Same binary, minimum version and environment at preflight and startup."""
        cls._single_cpu_node = None
        node = shutil.which("node")
        if not node:
            return None, "Node.js unavailable"
        if not cls.SCRIPT.is_file():
            return None, "Session observer script missing"
        try:
            def probe(*options):
                return subprocess.check_output(
                    [node, *options], timeout=cls.NODE_CHECK_S, text=True, env=cls.child_env(),
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).strip()

            # Ask the child about its actual CPU allowance once, before any
            # publications. Test the optional V8 switch in the same probe.
            # With a single logical CPU, parallel GC waits for helpers that
            # must compete with the handler. Keep normal V8 on wider hosts.
            try:
                answer = probe("--single-threaded", "-p", "process.version+' '+require('node:os').availableParallelism()")
                version, _, cpus = answer.partition(" ")
            except subprocess.CalledProcessError:
                version, cpus = probe("--version"), ""
            if int(version.removeprefix("v").split(".")[0]) < cls.MIN_NODE:
                return None, f"Node.js {cls.MIN_NODE} or later required"
            if cpus == "1":
                cls._single_cpu_node = node
        except (ValueError, OSError, subprocess.SubprocessError):
            return None, cls.CHECK_FAILED
        return node, f"Node.js {version}"

    def __init__(self, log):
        self.log = log
        self.done = threading.Event()
        self._ready = None
        self._read_sequence = None
        self.worker = None
        self.status = "starting"
        self.started_ns = 0
        self.worker_tag = None
        self._pending = None
        self._unconfirmed_hold = None
        # For the log only: what was sent to this worker, and when it last took a publication.
        self.sent = 0
        self.sent_bytes = 0
        self.accepted_bytes = 0
        self.last_sent = None
        self.spawned = None
        self.ended = None
        # One line a minute of the screen's readings (readings_log.py). Kept here, not with a worker,
        # so an observer restart cannot write a minute twice.
        self.readings = None
        self.thread = threading.Thread(target=self.run, name="evidence-publications", daemon=True)
        self.guard = threading.Thread(target=self._watch, name="evidence-pipe-guard", daemon=True)

    def start(self):
        try:
            from .publication import CommitWait
            self._ready = CommitWait()
            self.guard.start()
            self.thread.start()
        except Exception:
            self.status = "unavailable"
            self.done.set()
            self._close_wait()
            raise

    def _close_wait(self):
        close = getattr(self._ready, "close", None)
        if close is not None and not self.thread.is_alive():
            close()

    def _terminate(self, proc):
        try:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
                proc.wait(timeout=2)
            except (OSError, subprocess.TimeoutExpired):
                self.log("evidence-stop", "Could not confirm observer shutdown")
        except OSError:
            self.log("evidence-stop", "Observer exit could not be checked")

    def _check_pipe(self, now):
        pending = self._pending
        if pending is None:
            return
        proc, since = pending
        if now - since < self._write_limit() or self.worker is not proc or proc.poll() is not None:
            return
        if self._pending is pending and not self.done.is_set():
            self.status = "stalled"
            # Capture counters before a stopped worker unblocks its writer and resets them.
            account = self._account(now, since)
            self._terminate(proc)
            # A blocked log sink must not hold up release of the input pipe.
            self.log("evidence-stall", "Session observer stopped accepting input. Restarting it. " + account)

    def _write_limit(self):
        """Seconds one write may wait. Until more has gone in than the pipe can hold, the worker may not have
        read anything and is still starting (START_LIMIT_S). 2 Jan: counting publications ended that allowance
        as soon as the first one fitted in the pipe."""
        return self.WRITE_LIMIT_S if self.accepted_bytes > self.PIPE_BYTES else self.START_LIMIT_S

    def _retry_wait(self, ran):
        """Seconds before the next worker: short after a long healthy run, long when it keeps dying."""
        return self.QUICK_RETRY_S if ran >= self.QUICK_AFTER_S else self.RETRY_S

    def _account(self, now, since=None):
        """One line for the log: how long the write has waited, when the worker last took one, how much it took."""
        try:
            parts = []
            if since is not None:
                parts.append(f"one write of {self.sent_bytes} bytes waited {now - since:.1f} s (limit {self._write_limit():.0f} s)")
            if self.last_sent is not None:
                parts.append(f"last publication accepted {now - self.last_sent:.1f} s ago")
            else:
                parts.append("no publication accepted yet")
            if self.spawned is not None:
                parts.append(f"{self.sent} accepted in {now - self.spawned:.0f} s since it started")
            return "; ".join(parts)
        except Exception:  # the account is for the log only
            return ""

    def _watch(self):
        while not self.done.wait(1):
            self._check_pipe(time.monotonic())

    def notify_state(self, sequence):
        """The gateway has seen a committed publication. This carries no payload.

        The independent reader remains authoritative. There is no queue to
        grow if a worker is blocked and the periodic read is always available.
        """
        ready = self._ready
        if ready is not None and sequence != self._read_sequence and not ready.is_set():
            ready.set()

    def stop(self):
        self.done.set()
        if self._ready is not None:
            self._ready.set()
        if self.thread.ident is not None:
            self.thread.join(2)
        proc = self.worker
        if proc is not None and proc.poll() is None:
            self._terminate(proc)
        for thread in (self.thread, self.guard):
            if thread.ident is not None:
                thread.join(2)
                if thread.is_alive():
                    self.log("evidence-stop", "Observer shutdown is incomplete")
                    return
        if self._unconfirmed_hold is not None:
            if self.worker is not None and self.worker.poll() is None:
                self.log("evidence-stop", "Observer child exit is still unconfirmed")
                return
            self._unconfirmed_hold.close()
            self._unconfirmed_hold = self.worker = None
        self._close_wait()
        self.status = "stopped"

    def _send(self, proc, sequence, data, extra):
        self.sent_bytes = len(data) + (len(extra) if extra else 0)
        self._pending = (proc, time.monotonic())
        try:
            # Assemble each exact line once, without an intermediate copy of
            # the entire payload. Keep the anchor before its state and flush both.
            if extra:
                proc.stdin.write(b"".join((b"anchors\t", extra, b"\n")))
            proc.stdin.write(b"".join((str(sequence).encode("ascii"), b"\t", data, b"\n")))
            proc.stdin.flush()
            self.sent += 1
            self.accepted_bytes += self.sent_bytes
            self.last_sent = time.monotonic()
        except OSError:
            # A failed buffered write can wedge close() if the child is alive.
            self._terminate(proc)
            raise
        finally:
            self._pending = None

    def _poll(self, proc, reader, backup):
        sequence, data = reader.read()
        if data:
            self._read_sequence = sequence
        # Preserve the backup's sampling clock once it is active. An
        # unchanged state is not a reason to lose a one-second swing sample.
        # Store only the newest result and deliver it with a real publication.
        if (data or backup.helper is not None) and time.time() >= backup.next_check:
            try:
                backup.pending = backup.read()
            except Exception as error:
                self.log("evidence-backup", type(error).__name__)
                backup.next_check = time.time()+30
                backup.pending = None
        if data:
            self._send(proc, sequence, data, backup.pending)
            backup.pending = None
            self._offer(data)

    def _poll_while_running(self, proc, reader, backup):
        # StateBlob exposes only the newest publication. Time already spent
        # sending one counts toward the interval before the next read. After
        # a slow write, check once immediately and start a fresh interval.
        self._read_sequence = None
        ready = self._ready
        # A publication may already exist when a new native wake handle
        # opens (or when a child restarts). Check the slot before the first
        # timeout. Clear-before-read still retains a wake during the send.
        delay = 0.0 if ready is not None else self.POLL_S
        while True:
            if ready is None:
                if self.done.wait(delay):
                    break
            else:
                # Windows live writers signal a completed commit directly.
                # The dashboard hint and the poll timeout remain independent.
                # Clear BEFORE reading so a wake during the write is retained.
                ready.wait(delay)
                ready.clear()
            if self.done.is_set() or proc.poll() is not None:
                break
            started = time.monotonic()
            self._poll(proc, reader, backup)
            delay = max(0.0, self.POLL_S - (time.monotonic() - started))

    def _offer(self, data):
        """After the observer has its publication. A fault here is logged once and reaches nothing else."""
        if self.readings is False:
            return
        try:
            if self.readings is None:
                from .readings_log import ReadingsLog
                self.readings = ReadingsLog(folder=self.public_dir(), suffix=self.suffix(), log=self.log)
            self.readings.offer(data)
        except Exception as error:
            self.readings = False
            self.log("readings", f"minute lines stopped: {type(error).__name__}")

    @classmethod
    def _startup_runtime(cls):
        # Only the first worker can use the exact executable checked at
        # preparation. Preflight and every recovery still start a fresh probe.
        if os.name == "nt":
            try:
                from .observer_prepare import prepared_version
                node = shutil.which("node")
                if node and os.path.isabs(node) and cls.SCRIPT.is_file():
                    version = prepared_version(cls.SCRIPT, node, cls.observer_env("check"), cls.MIN_NODE)
                    if version:
                        cls._single_cpu_node = None
                        return node, f"Node.js {version}"
            except (ImportError, OSError, AttributeError, TypeError, ValueError):
                pass
        return cls.runtime()

    def run(self):
        from contextlib import ExitStack
        directory = self.directory()
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
        first = True
        while not self.done.is_set():
            reader = proc = None
            hold = ExitStack()
            backup = BackupAnchors()
            backup.path = self.breadth_path()
            try:
                self.status = "starting"
                initial = first
                check = self._startup_runtime if initial else self.runtime
                first = False
                node, reason = check()
                if not node:
                    self.status = "unavailable"
                    if reason == self.CHECK_FAILED:
                        raise self.NotYet(reason)
                    self.log("evidence", reason + ". No session journal")
                    self.done.set()
                    return
                directory.mkdir(parents=True, exist_ok=True)
                if self.done.is_set():
                    return
                # A separate reader sequence keeps browser notifications untouched.
                reader = StateBlob()
                with (directory / "worker.log").open("ab") as log:
                    self.started_ns = time.time_ns()
                    self.worker_tag = str(self.started_ns)
                    proc = self._launch(
                        self.command(node),
                        initial_worker=initial, hold=hold,
                        stdout=subprocess.DEVNULL, stderr=log, creationflags=flags,
                        env=self.observer_env(self.worker_tag))
                    self.worker = proc
                    self.sent = self.sent_bytes = self.accepted_bytes = 0
                    self.last_sent = None
                    self.spawned = time.monotonic()
                    self.status = "running"
                    self.log("evidence", f"Session observer started (process {getattr(proc, 'pid', '?')})")
                    self._poll_while_running(proc, reader, backup)
                    if not self.done.is_set():
                        self.log("evidence-exit", f"Session observer ended by itself, exit code {proc.poll()}; "
                                 + self._account(time.monotonic()))
            except self.NotYet as late:
                self.log("evidence-check", f"{late}. Trying again")
            except Exception as exc:
                code = proc.poll() if proc is not None else None
                why = ("the gateway stopped it after a blocked write" if self.status == "stalled"
                       else f"the write failed; observer exit code {code}, where 1 can be the gateway's own stop"
                       if code is not None else "the observer was still running")
                self.log("evidence-error", f"{type(exc).__name__} ({why}); " + self._account(time.monotonic()))
            finally:
                self.ended = time.monotonic()
                if self.status != "stalled":
                    self.status = "unavailable"
                if proc is not None:
                    try:
                        proc.stdin.close()
                    except OSError:
                        pass
                    try:
                        proc.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        self._terminate(proc)
                if proc is not None and proc.poll() is None:
                    self.log("evidence-stop", "No replacement until previous observer exits")
                    # Retain the deny-write handle with the still-owned child.
                    # Its launch may still be opening the prepared image.
                    self._unconfirmed_hold = hold
                    self.done.set()
                else:
                    self.worker = None
                    # This also covers a stop or exception before the first poll.
                    # Do not release the image while closing the input pipe.
                    hold.close()
                backup.close()
                if reader is not None:
                    reader.close()
            if not self.done.is_set():
                ran = self.ended - self.spawned if self.spawned is not None and self.ended is not None else 0.
                self.spawned = None
                # At most one immediate fallback, only after a failed image
                # launch and after the old child has definitely exited.
                args = getattr(proc, "args", None)
                failed_image = (initial and ran < self.START_LIMIT_S and isinstance(args, (list, tuple))
                                and any(str(a).startswith("--snapshot-blob=") for a in args))
                wait = 0.0 if failed_image else self._retry_wait(ran)
                self.log("evidence-retry", f"Session observer interrupted after {ran:.0f} s. Retrying in {wait:.0f}s")
                self.done.wait(wait)
