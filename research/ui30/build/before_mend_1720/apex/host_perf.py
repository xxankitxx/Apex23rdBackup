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
_PATHS = {
    "actual_mhz": r"\Processor Information(_Total)\Actual Frequency",
    "perf_pct": r"\Processor Information(_Total)\% Processor Performance",
    "limit_pct": r"\Processor Information(_Total)\% Performance Limit",
    "busy_pct": r"\Processor Information(_Total)\% Processor Time",
    "queue": r"\System\Processor Queue Length",
    "available_mb": r"\Memory\Available MBytes",
    "page_faults_s": r"\Memory\Page Faults/sec",
    "pages_input_s": r"\Memory\Pages Input/sec",
    "disk_ms": r"\PhysicalDisk(_Total)\Avg. Disk sec/Transfer",
    "disk_transfers_s": r"\PhysicalDisk(_Total)\Disk Transfers/sec",
}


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
        xs = [row[key] for row in rows if row[key] is not None]
        stats[key] = dict(n=len(xs), min=min(xs, default=None), median=median(xs) if xs else None,
                          max=max(xs, default=None))
    # Keep the other counters from the exact sample with the lowest measured performance.
    lowest = min((r for r in rows if r["perf_pct"] is not None), key=lambda r: r["perf_pct"], default=None)
    power = [row["power"] for row in rows]
    return dict(monotonic_minute=minute, first_ist=rows[0]["ist"], last_ist=rows[-1]["ist"], n=len(rows),
                power=dict(ac=power.count("ac"), battery=power.count("battery"), unknown=power.count(None)),
                metrics=stats, at_min_perf=lowest)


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
