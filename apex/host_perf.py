"""Optional local Windows host measurements, owned by the live supervisor.

Samples belong to the engine's monotonic minute at collection end. PDH rate
counters cover the preceding interval. Power and queue length are snapshots.
Page faults include soft faults. Disk latency is across all physical disks.
"""
import ctypes as C
from ctypes import wintypes as W
from contextlib import contextmanager
import json
import math
import os
from statistics import median
import time


SAMPLE_S = 5.0


def ensure_live_priority(module, log):
    """Reapply the supervisor's existing policy inside the Windows interpreter.

    A venv redirector may receive ABOVE_NORMAL yet run its child at NORMAL.
    Run once, before entering the live feed or engine loop. Never raise the
    priority of the supervisor, comparison worker or dashboard.
    """
    if (os.name != "nt" or os.environ.get("APEX_LAUNCH_MODE") != "live"
            or module not in ("apex.feed_breeze", "apex.engine_main")):
        return
    try:
        import psutil
        process = psutil.Process()
        before = process.nice()
        if before == psutil.NORMAL_PRIORITY_CLASS:
            process.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
        effective = process.nice()
        if effective != psutil.ABOVE_NORMAL_PRIORITY_CLASS:
            log(f"WARNING: {module} priority {effective.name}, expected ABOVE_NORMAL_PRIORITY_CLASS")
        else:
            log(f"{module} priority verified: {effective.name}")
    except Exception as exc:
        log(f"WARNING: {module} priority unverified ({type(exc).__name__})")


@contextmanager
def live_dispatch(role, log):
    """Protect only the two matching live loops, once per thread lifetime.

    The real venv interpreter has already verified its process class. Use
    base 12 (10 + 2) on the reader and decision thread, never the worker.
    No realtime class, affinity constraint or change to system timer policy.
    """
    if (os.name != "nt" or os.environ.get("APEX_LAUNCH_MODE") != "live"
            or role not in ("engine", "websocket")):
        yield
        return

    def record(message, warning=True):
        try:
            prefix = "WARNING: " if warning else ""
            log(f"{prefix}{role} scheduling {message}")
        except Exception:
            pass  # Diagnostics cannot terminate either live loop.

    # Off unless the owner switches it on for the session with APEX_THREAD_BOOST=1 (docs/214).
    if os.environ.get("APEX_THREAD_BOOST", "").strip() != "1":
        record("unchanged, thread boost is off", warning=False)
        yield
        return

    changed = False
    try:
        k = C.WinDLL("kernel32", use_last_error=True)
        k.GetCurrentThread.restype = k.GetCurrentProcess.restype = W.HANDLE
        thread = W.HANDLE(k.GetCurrentThread())
        proc = W.HANDLE(k.GetCurrentProcess())
        allowed, system = C.c_size_t(), C.c_size_t()
        if k.GetPriorityClass(proc) != 0x8000:  # ABOVE_NORMAL_PRIORITY_CLASS
            record("unchanged, process class is not ABOVE_NORMAL")
        elif k.GetThreadPriority(thread) != 0:
            record("unchanged, thread level is not default")
        elif not k.GetProcessAffinityMask(proc, C.byref(allowed), C.byref(system)):
            record("unchanged, CPU eligibility unavailable")
        elif allowed.value.bit_count() < 4:
            record("unchanged, fewer than four eligible logical CPUs", warning=False)
        else:
            changed = bool(k.SetThreadPriority(thread, 2))  # THREAD_PRIORITY_HIGHEST
            if not changed or k.GetThreadPriority(thread) != 2:
                record("could not verify base 12")
            else:
                record("verified base 12 (ABOVE_NORMAL, thread +2)", warning=False)
    except Exception as exc:
        record(f"unavailable ({type(exc).__name__})")
    try:
        yield
    finally:
        if changed:
            try:
                if not k.SetThreadPriority(thread, 0):
                    record("could not restore original thread level")
            except Exception as exc:
                record(f"restore failed ({type(exc).__name__})")


_PATHS = {
    "actual_mhz": r"\Processor Information(_Total)\Actual Frequency",
    # Windows exposes its requested frequency separately from what the CPU
    # delivered. The counters below are optional even on a Windows system.
    "requested_mhz": r"\Processor Information(_Total)\Processor Frequency",
    "perf_pct": r"\Processor Information(_Total)\% Processor Performance",
    "limit_pct": r"\Processor Information(_Total)\% Performance Limit",
    "limit_flags": r"\Processor Information(_Total)\Performance Limit Flags",
    "busy_pct": r"\Processor Information(_Total)\% Processor Time",
    "utility_pct": r"\Processor Information(_Total)\% Processor Utility",
    "package0_mw": r"\Energy Meter(RAPL_Package0_PKG)\Power",
    "queue": r"\System\Processor Queue Length",
    "available_mb": r"\Memory\Available MBytes",
    "page_faults_s": r"\Memory\Page Faults/sec",
    "pages_input_s": r"\Memory\Pages Input/sec",
    "disk_ms": r"\PhysicalDisk(_Total)\Avg. Disk sec/Transfer",
    "disk_transfers_s": r"\PhysicalDisk(_Total)\Disk Transfers/sec",
}

# Keep simultaneous values, including the end of each rate-counter interval.
# A minute's minimum may be nearly a minute away from a slow publication.
# This is one bounded array on the existing supervisor write, no new sampler.
_TRACE = ("ist", "interval_s", "power", "actual_mhz", "requested_mhz", "perf_pct",
          "limit_pct", "limit_flags", "busy_pct", "utility_pct", "package0_mw",
          "queue", "available_mb", "pages_input_s", "disk_ms")


class _Value(C.Structure):
    _fields_ = [("status", W.DWORD), ("value", C.c_double)]


class _Power(C.Structure):
    _fields_ = [("ac", W.BYTE), ("battery", W.BYTE), ("percent", W.BYTE), ("flags", W.BYTE),
                ("life", W.DWORD), ("full", W.DWORD)]


def _power():
    status = _Power()
    try:
        if C.windll.kernel32.GetSystemPowerStatus(C.byref(status)):
            return {0: "battery", 1: "ac"}.get(status.ac)
    except (AttributeError, OSError):
        pass


def on_battery():
    """24 Dec: the percent left while the laptop runs on battery (-1 = not known), None on mains or when unknown.
    The laptop shut itself down at 12:33 that day after 77 minutes on battery with no warning on the page."""
    status = _Power()
    try:
        if C.windll.kernel32.GetSystemPowerStatus(C.byref(status)) and status.ac == 0:
            return int(status.percent) if status.percent <= 100 else -1
    except (AttributeError, OSError):
        pass
    return None


@contextmanager
def _counters(stop):
    """One local PDH query. A missing counter or invalid interval stays null."""
    lib = C.WinDLL("pdh.dll")
    H, P = W.HANDLE, C.POINTER

    def api(name, *types):
        f = getattr(lib, name)
        f.restype, f.argtypes = W.DWORD, types
        return f

    op = api("PdhOpenQueryW", W.LPCWSTR, C.c_size_t, P(H))
    add = api("PdhAddEnglishCounterW", H, W.LPCWSTR, C.c_size_t, P(H))
    collect = api("PdhCollectQueryData", H)
    read = api("PdhGetFormattedCounterValue", H, W.DWORD, P(W.DWORD), P(_Value))
    close = api("PdhCloseQuery", H)
    query, handles = H(), {}

    def sample():
        result = dict.fromkeys(_PATHS)
        if not handles or collect(query):
            return result
        for key, handle in handles.items():
            if stop.is_set():
                break
            val = _Value()
            # PDH_FMT_DOUBLE | PDH_FMT_NOCAP100. Performance may exceed nominal.
            rc = read(handle, 0x200 | 0x8000, None, C.byref(val))
            if not rc and val.status in (0, 1):
                value = val.value * 1000 if key == "disk_ms" else val.value
                if math.isfinite(value) and value >= 0:
                    result[key] = value
        return result

    if op(None, 0, C.byref(query)):
        raise OSError("Cannot open performance query")
    try:
        for key, path in _PATHS.items():
            if stop.is_set():
                break
            handle = H()
            if not add(query, path, 0, C.byref(handle)):
                handles[key] = handle
        if handles and not stop.is_set():
            collect(query)  # Prime interval counters. Never report this reading.
        yield sample
    finally:
        close(query)


def _summary(minute, rows):
    stats = {}
    for key in (*_PATHS, "interval_s"):
        if key == "limit_flags":
            # Categorical bit field. An interpolated median would invent flags.
            continue
        xs = [row[key] for row in rows if row[key] is not None]
        stats[key] = dict(n=len(xs), min=min(xs, default=None), median=median(xs) if xs else None,
                          max=max(xs, default=None))
    # Keep the other counters from the exact sample with the lowest measured performance.
    lowest = min((r for r in rows if r["perf_pct"] is not None), key=lambda r: r["perf_pct"], default=None)
    power = [row["power"] for row in rows]
    trace = []
    for row in rows:
        trace.append([round(v, 3) if isinstance(v, float) else v for v in (row[k] for k in _TRACE)])
    return dict(monotonic_minute=minute, first_ist=rows[0]["ist"], last_ist=rows[-1]["ist"], n=len(rows),
                power=dict(ac=power.count("ac"), battery=power.count("battery"), unknown=power.count(None)),
                metrics=stats, at_min_perf=lowest, trace=dict(fields=_TRACE, rows=trace))


def _append(log_dir, minute, rows):
    try:
        path = os.path.join(log_dir, "host_perf_" + rows[0]["ist"][:10] + ".jsonl")
        line = json.dumps(_summary(minute, rows), allow_nan=False, separators=(",", ":"))
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except (OSError, ValueError):
        pass  # Drop this minute, keep the next one independent.


def record(stop, log_dir, now_ist):
    if stop.is_set():
        return
    minute, rows = None, []
    with _counters(stop) as sample:
        previous = time.perf_counter()
        while not stop.wait(SAMPLE_S):
            row = sample()
            if stop.is_set():
                return  # A delayed provider must not start more work after shutdown.
            end = time.perf_counter()
            row.update(ist=now_ist().isoformat(timespec="milliseconds"), interval_s=end - previous, power=_power())
            if stop.is_set():
                return
            previous = end
            key = int(end // 60)
            if rows and key != minute:
                _append(log_dir, minute, rows)
                if stop.is_set():
                    return
                rows = []
            minute = key
            rows.append(row)
        if rows:  # Best effort for the last partial minute, on this thread only.
            _append(log_dir, minute, rows)
