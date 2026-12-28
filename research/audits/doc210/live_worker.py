"""Low-priority companion for the current live paper session only."""

from datetime import datetime, timedelta, timezone
from multiprocessing import shared_memory
import os
from pathlib import Path
import shutil
import signal
import sys
import time
import traceback
from uuid import uuid4

from . import live_bridge as ring


def _alive(pid):
    if os.name != "nt":
        return os.getppid() == pid
    from ctypes import windll, c_void_p
    kernel = windll.kernel32
    kernel.OpenProcess.restype = c_void_p
    handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE only
    if not handle:
        return False
    try:
        return kernel.WaitForSingleObject(c_void_p(handle), 0) == 258  # WAIT_TIMEOUT
    finally:
        kernel.CloseHandle(c_void_p(handle))


def _write(path, data, must=False):
    from apex import fsutil  # only ever called after serve() has redirected APEX_DATA
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    # A virus scan, the indexer or a reader of the page can hold the target for a second or
    # more. Wait like every other writer. A refused snapshot is rewritten at the next save.
    return fsutil.replace(str(tmp), str(path), must=must)


def folder(data, port):
    return Path(data) / ("shadow24" if port == 8780 else f"shadow24_{port}")


class FinalSnapshotError(OSError):
    """One or both final reports could not be published within their normal budgets."""


class Archive:
    def __init__(self, root, day, token):
        self.root, self.day = root, day
        self.path = root / day / token
        self.path.mkdir(parents=True, exist_ok=False)
        self.closed = {}
        self.refused = ()
        self.owner = (day + "/" + token).encode("ascii")
        self.current = root / "current.txt"
        _write(self.current, self.owner, must=True)   # written once: it must land

    def store(self, report):
        from .display import render
        failed = []

        def publish(name, data):
            try:
                if not _write(self.path / name, data):
                    failed.append(name)
            except OSError as exc:  # writing the temporary file can also fail
                failed.append(f"{name} ({type(exc).__name__})")

        # Try both once. _write already retries a locked target. A second
        # pass could overrun the engine's shutdown allowance.
        publish("comparison.json", ring.dumps(report))
        if failed:
            report = dict(report, comparable=False, issues=[
                *report.get("issues", ()), "The JSON archive did not update. Its values may be older than this page."])
        publish("comparison.html", render(report).encode("utf-8"))
        if failed and report["status"] not in ("Starting", "Tracking"):
            raise FinalSnapshotError("Final report did not update: " + ", ".join(failed))
        if self.refused != tuple(failed):
            self.refused = tuple(failed)
            print("SHADOW 24 " + ("report did not update: " + ", ".join(failed) +
                  ". Retrying at the next save." if failed else "report updates resumed."), flush=True)

    def append(self, session, events):
        changes = []
        for name, pair in session.money.items():
            for label, ledger in zip(("native", "variant"), pair):
                key = name, label
                start = self.closed.get(key, 0)
                if start < len(ledger.trades):
                    for trade in ledger.trades[start:]:
                        changes.append(dict(book=name, side=label, **trade))
                    self.closed[key] = len(ledger.trades)
        for filename, rows in (("decisions", events), ("trades", changes)):
            if rows:
                with (self.path / f"{filename}.jsonl").open("ab") as stream:
                    stream.write(b"".join(ring.dumps(item) + b"\n" for item in rows))
        return bool(changes)


_IST = timezone(timedelta(hours=5, minutes=30))


def _step_time(stamp):
    # Avoid float rounding into the next minute.
    seconds, ns = divmod(stamp, 1_000_000_000)
    return datetime.fromtimestamp(seconds, _IST).strftime("%H:%M:%S") + f".{ns // 1_000_000:03d}"


def _minutes(buf):
    for _ in range(3):
        version = ring.get(buf, ring.MINUTE_VERSION)
        if not version or version & 1:
            continue
        data = ring.MINUTES.unpack_from(buf, ring.MINUTE_DETAIL)
        if version == ring.get(buf, ring.MINUTE_VERSION):
            return [dict(frame=frame, step_ist=_step_time(stamp), us=round(elapsed / 1000, 1),
                         prepare_us=round(prep / 1000, 1), publish_us=round((elapsed - prep) / 1000, 1),
                         check_us=round(check / 1000, 1) if flags & ring.CHECK else None,
                         one_hz=bool(flags & ring.ONE_HZ), greeks=bool(flags & ring.GREEKS),
                         forecast=bool(flags & ring.FORECAST), registry=bool(flags & ring.REGISTRY),
                         updates=updates, json_bytes=size, pending=pending)
                    for frame, stamp, elapsed, prep, check, flags, updates, size, pending
                    in (data[:9], data[9:]) if frame and stamp]
    return []


def _worker_priority():
    if sys.platform == "win32":
        try:
            import psutil
            return psutil.Process().nice().name
        except Exception:
            return "UNVERIFIED"
    return None


def _health(buf):
    late = ring.get(buf, ring.LATE)
    already = ring.get(buf, ring.ALREADY_LATE)
    peak = {}
    for _ in range(3):
        version = ring.get(buf, ring.PEAK_VERSION)
        if version == 0 or version & 1:
            continue
        frame = ring.get(buf, ring.PEAK_SEQ)
        total = ring.get(buf, ring.MAX_NS)
        prepared = ring.get(buf, ring.PREP_NS)
        left = ring.get(buf, ring.LEFT_NS)
        stamp, check, flags, updates, size, pending = ring.DETAIL.unpack_from(buf, ring.PEAK_DETAIL)
        if version == ring.get(buf, ring.PEAK_VERSION):
            if left >= 1 << 63:
                left -= 1 << 64
            peak = dict(peak_frame=frame, max_capture_us=round(total / 1000, 1),
                        peak_prepare_us=round(prepared / 1000, 1),
                        peak_publish_us=round((total - prepared) / 1000, 1),
                        peak_budget_us=None if left == -(1 << 63) else round(left / 1000, 1))
            if size:  # Older senders leave the reserved bytes at zero.
                peak.update(peak_step_ist=_step_time(stamp) if stamp else None,
                            peak_check_us=round(check / 1000, 1) if flags & ring.CHECK else None,
                            peak_check_path=("win32" if flags & ring.FAST_CHECK else "popen")
                                            if flags & ring.CHECK else None,
                            peak_other_prepare_us=round((prepared - check) / 1000, 1),
                            peak_one_hz=bool(flags & ring.ONE_HZ),
                            peak_greeks=bool(flags & ring.GREEKS),
                            peak_forecast=bool(flags & ring.FORECAST),
                            peak_registry=bool(flags & ring.REGISTRY),
                            peak_updates=updates, peak_json_bytes=size, peak_pending=pending)
            break
    if not peak:
        peak["max_capture_us"] = round(ring.get(buf, ring.MAX_NS) / 1000, 1)
    return dict(sent=ring.get(buf, ring.HEAD), consumed=ring.get(buf, ring.TAIL),
                **peak, minute_peaks=_minutes(buf),
                max_excess_us=round(ring.get(buf, ring.MAX_EXCESS_NS) / 1000, 1),
                budget_crossings=max(0, late - already), already_late=already)


def serve(shm, parent, data, port):
    buf = shm.buf
    token = uuid4().hex
    root = folder(data, port)
    # Import the engine library only after redirecting every account output.
    private = root / "state" / token
    os.environ.update(APEX_DATA=str(private), APEX_RESEARCH=str(private / "research"), APEX_FAST="1")
    from apex import config
    if (Path(config.DATA_DIR).resolve() != private.resolve() or not config.PAPER_ONLY
            or not config.FILL_NEXT_PRINT):
        raise RuntimeError("Private paper settings required")
    day = config.now_ist().date().isoformat()
    archive = Archive(root, day, token)
    session = None
    status = "Starting"

    def save(problem=None):
        if session and session.seq:
            report = session.report(status, _health(buf))
        else:
            report = dict(day=day, status=status, asof=config.now_ist().strftime("%H:%M:%S"),
                          steps=0, gaps=0, comparable=False, issues=[], books={}, written_at=time.time(),
                          **_health(buf))
        if problem:
            report["issues"].append(problem)
            report["comparable"] = False
        report["session"] = token
        report["worker_priority"] = _worker_priority()
        archive.store(report)

    try:
        save("Waiting for the first native paper decision frame.")
        # Copy data-dir-relative policy inputs. Council strategies also read
        # their existing project-level day_levels.json directly, read-only.
        for file in ("bench.json", "expiry_switch.json"):
            src = data / "learning" / file
            if src.is_file():
                (private / "learning").mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, private / "learning" / file)
        from .live_session import Comparison
        next_save = check = 0.
        while True:
            clock = time.monotonic()
            if clock >= check:
                if not _alive(parent):
                    raise RuntimeError("Live engine stopped without a final marker")
                try:
                    owner = archive.current.read_bytes()
                except OSError:                        # one locked read is not a new session
                    owner = archive.owner
                if owner != archive.owner:
                    raise RuntimeError("Superseded by a new engine session")
                ring.put(buf, ring.HEART, time.monotonic_ns())
                check = clock + 1.
            stopping = ring.get(buf, ring.STOP)
            failure = ring.get(buf, ring.FAULT)
            packet = ring.read_one(buf)
            if packet is None:
                if failure:
                    raise RuntimeError(ring.ERROR[failure])
                if stopping:
                    break
                time.sleep(.012)
                continue
            seq, row, raw = packet
            if session is None:
                if day != row["day"]:
                    raise ValueError("First engine date differs from the current session")
                session = Comparison(row)
                status = "Tracking"
            events = session.update(seq, row, raw)
            changed = archive.append(session, events)
            if changed or clock >= next_save:
                save()
                if seq == 1:
                    print(f"SHADOW 24 tracking {len(session.money)} paper pairs. "
                          f"Session {token[:8]}. http://127.0.0.1:{port}/shadow-24", flush=True)
                next_save = clock + 5
        if session is None:
            status = "No observations"
            save("No engine frames arrived.")
        else:
            if session.seq != ring.get(buf, ring.HEAD):
                raise RuntimeError("Final frame count differs from original")
            status = session.finish()
            save()
    except Exception as exc:
        status = "Interrupted"
        diagnostic = traceback.format_exc()
        # A failed final write has already used both file budgets. Do not
        # attempt to publish an Interrupted report over a completed ledger.
        if not isinstance(exc, FinalSnapshotError):
            try:
                save(f"{type(exc).__name__} · {exc}")
            except Exception as save_error:
                diagnostic += f"\nError reporting interruption: {save_error}\n"
                print(f"SHADOW 24 interruption report unavailable: {save_error}", flush=True)
        log = archive.path / "worker_error.txt"
        try:
            log.write_text(diagnostic, encoding="utf-8")
            note = f"Details in {log}"
        except OSError:
            note = "Could not write worker_error.txt"
        # The engine shares this console: one plain line, the full trace is in the file.
        print(f"SHADOW 24 worker stopped: {type(exc).__name__}: {exc}. {note}", flush=True)
        raise SystemExit(1)
    finally:
        shutil.rmtree(private, ignore_errors=True)  # private settings folder, not a record


def main():
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    name, parent, root, port = sys.argv[1:]
    if not _alive(int(parent)):
        raise RuntimeError("Missing live engine")
    if sys.platform != "win32":
        os.nice(8)
    shm = shared_memory.SharedMemory(name=name, create=False, track=False)
    try:
        if shm.size < ring.SIZE:
            raise RuntimeError("Wrong shadow buffer size")
        serve(shm, int(parent), Path(root), int(port))
    finally:
        shm.close()


if __name__ == "__main__":
    main()
