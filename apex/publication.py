"""Optional local signal after committing live public state.

No data, sockets, waits or acknowledgments on the publishing side. Both
processes may start first. Missed/coalesced wakes are allowed, just as with
the dashboard hint. StateBlob.read remains the only source of publications.
"""
import math
import os
import threading

from . import config
from .table import StateBlob


def _open(name):
    if os.name != "nt":
        return None
    try:
        import _winapi
        return _winapi.CreateEventW(0, False, False, "Local\\apex-commit-" + name)
    except Exception:
        return None


def _close(handle):
    if handle is not None:
        try:
            import _winapi
            _winapi.CloseHandle(handle)
        except Exception:
            pass


def _signal_function():
    """Resolve once. Never release the engine GIL to send a nonwaiting hint.

    _winapi.SetEvent releases the GIL and can leave the engine waiting to
    reacquire it behind a different Python thread. Only use the single ABI
    on 64-bit Windows. Unsupported interpreters keep the dashboard fallback.
    """
    if os.name == "nt":
        try:
            import ctypes as c
            if c.sizeof(c.c_void_p) == 8:
                send = c.PyDLL("kernel32.dll").SetEvent
                send.argtypes = (c.c_void_p,)
                send.restype = c.c_int
                return send
        except Exception:
            pass
    return None


class LiveStateBlob(StateBlob):
    """Used only by the single production writer. One handle per process."""
    def __init__(self, name=config.SHM_STATE, *, create=False):
        super().__init__(name=name, create=create)
        self._signal = _signal_function()
        self._wake = _open(name) if self._signal is not None else None

    def write_state(self, obj, raw=None):
        super().write_state(obj, raw)
        if self._wake is not None and not self.last_state_oversize:
            try:
                if not self._signal(self._wake):
                    self.close_signal()
            except Exception:
                self.close_signal()  # polling still works

    def close_signal(self):
        handle, self._wake = self._wake, None
        _close(handle)

    def close(self):
        self.close_signal()
        super().close()


class CommitWait:
    """Single waiter, also wakeable by the existing dashboard and shutdown."""
    def __init__(self, name=config.SHM_STATE):
        self._fallback = threading.Event()
        self._lock = threading.Lock()
        self._handle = _open(name)

    def is_set(self):
        return self._fallback.is_set()

    def set(self):
        self._fallback.set()
        # Only serialize the gateway's own setters against its own teardown.
        # The engine has a separate handle and never acquires this lock.
        with self._lock:
            if self._handle is not None:
                try:
                    import _winapi
                    _winapi.SetEvent(self._handle)
                except Exception:
                    # The waiter may still be in WaitForSingleObject. It
                    # will check the state at the ordinary polling deadline.
                    pass

    def clear(self):
        self._fallback.clear()

    def wait(self, delay):
        if self._handle is not None:
            try:
                import _winapi
                rc = _winapi.WaitForSingleObject(self._handle, math.ceil(delay * 1000))
                if rc == _winapi.WAIT_TIMEOUT:
                    return self._fallback.is_set()
                if rc == _winapi.WAIT_OBJECT_0:
                    # An existing event with the same name could be manual.
                    # Coalesce here, before the authoritative state read.
                    _winapi.ResetEvent(self._handle)
                    return True
            except Exception:
                pass
            self.close()
            return True  # read once now, then use the previous timed wait
        return self._fallback.wait(delay)

    def close(self):
        # Only after the polling thread has returned from wait().
        with self._lock:
            handle, self._handle = self._handle, None
            _close(handle)
